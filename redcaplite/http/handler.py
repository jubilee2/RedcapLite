from __future__ import annotations

from email.message import Message
import io
import json
import os
from pathlib import Path
from typing import Any, List, Mapping, Optional, Sequence, Union

import pandas as pd
import requests

from redcaplite.api.utils import ResponseType
from .error import APIException

_STATUS_DEFAULT_MESSAGES = {
    401: "Unauthorized: API token was missing or incorrect.",
    403: "Forbidden: You do not have permissions to use the API.",
    404: "Not Found: The URI requested is invalid or the resource does not exist.",
    406: "Not Acceptable: The data being imported was formatted incorrectly.",
    500: "Internal Server Error: The server encountered an error processing your request.",
    501: "Not Implemented: The requested method is not implemented.",
}


def extract_error_detail(response: requests.Response) -> Optional[str]:
    """Safely extract an error message from JSON, XML, or plain-text REDCap responses."""
    try:
        body = response.json()
        if isinstance(body, dict) and body.get("error"):
            return str(body["error"]).strip()
    except (ValueError, TypeError):
        pass

    text = (getattr(response, "text", None) or "").strip()
    if not text or "<html" in text.lower():
        return None

    if text.startswith("<") and "<error>" in text and "</error>" in text:
        start = text.find("<error>") + len("<error>")
        end = text.find("</error>", start)
        if end > start:
            return text[start:end].strip()

    return text


def check_response(response: requests.Response) -> requests.Response:
    """Validate HTTP status code and raise APIException on non-200 responses."""
    status = response.status_code
    if status == 200:
        return response

    detail = extract_error_detail(response)
    if status == 400:
        raise APIException(
            f"Bad Request: {detail or 'No message provided'}",
            status_code=status,
            response=response,
        )

    if status in _STATUS_DEFAULT_MESSAGES:
        raise APIException(
            _STATUS_DEFAULT_MESSAGES[status],
            status_code=status,
            response=response,
        )

    raise APIException(
        f"HTTP {status}: {detail or 'Unexpected response from REDCap API.'}",
        status_code=status,
        response=response,
    )


def _parse_header_param(raw_header: str, header_name: str, param_name: str) -> Optional[str]:
    msg = Message()
    msg[header_name] = raw_header
    param = msg.get_param(param_name, header=header_name)
    if isinstance(param, tuple):
        param = param[-1]
    if not isinstance(param, str):
        return None
    clean_name = Path(param.strip().strip('"')).name
    if clean_name and clean_name not in {".", ".."}:
        return clean_name
    return None


def extract_download_filename(headers: Optional[Mapping[str, str]]) -> str:
    """Extract a sanitized filename from Content-Type or Content-Disposition headers."""
    if not headers:
        return "download.raw"

    normalized = {str(k).lower(): str(v) for k, v in headers.items()}
    for header_name, param_name in (
        ("content-type", "name"),
        ("content-disposition", "filename"),
    ):
        raw_header = normalized.get(header_name)
        if raw_header:
            parsed = _parse_header_param(raw_header, header_name, param_name)
            if parsed:
                return parsed

    return "download.raw"


def write_output_file(
    response: requests.Response,
    output_file: Union[str, os.PathLike[str]],
    *,
    binary: bool = False,
) -> Path:
    """Persist raw HTTP response content to disk (similar to R httr::write_disk)."""
    raw_str = os.fspath(output_file)
    target_path = Path(raw_str)

    if binary:
        is_directory = (
            target_path.is_dir()
            or raw_str.endswith(("/", os.sep))
            or raw_str in {".", ".."}
        )
        if is_directory:
            target_path.mkdir(parents=True, exist_ok=True)
            final_path = target_path / extract_download_filename(
                getattr(response, "headers", None)
            )
        else:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            final_path = target_path
        final_path.write_bytes(response.content)
        return final_path

    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(response.text, encoding="utf-8")
    return target_path


def _parse_count_text(text: str) -> int:
    stripped = text.strip()
    if not stripped:
        return 0
    try:
        parsed = json.loads(stripped)
    except json.JSONDecodeError:
        return int(stripped)
    if isinstance(parsed, dict) and "count" in parsed:
        return int(parsed["count"])
    return int(parsed)


def _parse_ids_text(text: str) -> List[str]:
    stripped = text.strip()
    if not stripped:
        return []
    if stripped.startswith("["):
        return [str(item) for item in json.loads(stripped)]
    lines = [line.strip() for line in stripped.splitlines() if line.strip()]
    if lines and lines[0].lower() in {"id", "record_id"}:
        return lines[1:]
    return lines


def _parse_csv_text(
    text: str,
    pd_read_csv_kwargs: Optional[Mapping[str, Any]],
    empty_columns: Sequence[str],
) -> pd.DataFrame:
    if text.strip() == "":
        columns = list(empty_columns) if empty_columns else None
        return pd.DataFrame(columns=columns)
    csv_kwargs = dict(pd_read_csv_kwargs) if pd_read_csv_kwargs else {}
    with io.StringIO(text) as buffer:
        return pd.read_csv(buffer, **csv_kwargs)


def _parse_background_text(text: str) -> dict[str, bool]:
    stripped = text.strip()
    if stripped.startswith("{"):
        parsed = json.loads(stripped)
        return {"success": bool(parsed.get("success"))}
    lowered = stripped.lower()
    return {"success": "true" in lowered or lowered == "1"}


_SIMPLE_PARSERS = {
    "bytes": lambda response: response.content,
    "empty": lambda response: None,
    "text": lambda response: response.text,
    "json": lambda response: response.json(),
    "count": lambda response: _parse_count_text(response.text),
    "ids": lambda response: _parse_ids_text(response.text),
    "background": lambda response: _parse_background_text(response.text),
}


def parse_response(
    response: requests.Response,
    response_type: ResponseType,
    *,
    pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
    empty_columns: Sequence[str] = (),
) -> Any:
    """Parse a validated 200 OK REDCap HTTP response according to its explicit response_type."""
    if response_type == "csv":
        return _parse_csv_text(response.text, pd_read_csv_kwargs, empty_columns)
    parser = _SIMPLE_PARSERS.get(response_type)
    if parser is not None:
        return parser(response)
    raise ValueError(f"Unsupported response_type: {response_type!r}")
