from __future__ import annotations

import logging
import os
from typing import Any, Dict, Mapping, Optional, Sequence, Tuple, Union

import requests

from .handler import ResponseType, check_response, extract_download_filename, parse_response, write_output_file

logger = logging.getLogger(__name__)

TimeoutType = Optional[Union[float, Tuple[float, float]]]


class Client:
    """Low-level HTTP transport client for the REDCap API."""

    def __init__(
        self,
        url: str,
        token: str,
        *,
        timeout: TimeoutType = 60.0,
    ) -> None:
        self.url = url
        self.token = token
        self.timeout = timeout

    def post(
        self,
        data: Mapping[str, Any],
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        *,
        response_type: Optional[ResponseType] = None,
        file_path: Optional[Union[str, os.PathLike[str]]] = None,
        output_file: Optional[Union[str, os.PathLike[str]]] = None,
        empty_columns: Sequence[str] = (),
    ) -> Any:
        """Execute a REDCap API POST request, optionally saving raw output, and parse the response."""
        resolved_type: ResponseType
        if response_type is not None:
            resolved_type = response_type
        else:
            fmt = data.get("format")
            if fmt == "csv" and data.get("returnContent") == "ids":
                resolved_type = "json"
            elif fmt == "csv" and "data" in data:
                resolved_type = "text"
            else:
                resolved_type = fmt if fmt in ("json", "csv") else "text"

        payload: Dict[str, Any] = dict(data)
        payload["token"] = self.token
        payload.setdefault("returnFormat", "json")

        response = self._send(payload, file_path=file_path)
        check_response(response)

        if output_file is not None:
            write_output_file(
                response,
                output_file,
                binary=(resolved_type == "bytes"),
            )

        return parse_response(
            response,
            resolved_type,
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            empty_columns=empty_columns,
        )

    def text_api(self, data: Mapping[str, Any]) -> str:
        """Legacy helper for v1 RedcapClient methods (removed in PR #2)."""
        return self.post(data, response_type="text")

    def file_download_api(self, data: Mapping[str, Any], file_dictionary: str = "") -> requests.Response:
        """Legacy helper for v1 RedcapClient file download methods (removed in PR #2)."""
        payload: Dict[str, Any] = dict(data)
        payload["token"] = self.token
        payload.setdefault("returnFormat", "json")
        response = self._send(payload)
        check_response(response)
        file_name = extract_download_filename(getattr(response, "headers", None))
        with open(os.path.join(file_dictionary, file_name), "wb") as f:
            f.write(response.content)
        return response

    def file_upload_api(self, file_path: Union[str, os.PathLike[str]], data: Mapping[str, Any]) -> requests.Response:
        """Legacy helper for v1 RedcapClient file upload methods (removed in PR #2)."""
        payload: Dict[str, Any] = dict(data)
        payload["token"] = self.token
        payload.setdefault("returnFormat", "json")
        response = self._send(payload, file_path=file_path)
        return check_response(response)

    def _send(
        self,
        payload: Mapping[str, Any],
        *,
        file_path: Optional[Union[str, os.PathLike[str]]] = None,
    ) -> requests.Response:
        if file_path is not None:
            with open(file_path, "rb") as file_obj:
                response = requests.post(
                    self.url,
                    data=payload,
                    files={"file": file_obj},
                    timeout=self.timeout,
                    verify=True,
                )
        else:
            response = requests.post(
                self.url,
                data=payload,
                timeout=self.timeout,
                verify=True,
            )

        logger.debug("HTTP Status: %s", response.status_code)
        return response
