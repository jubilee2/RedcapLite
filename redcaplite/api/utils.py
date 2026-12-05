from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
import json
from typing import Any, Dict, Literal, Mapping, Optional, Sequence, Tuple

import pandas as pd

ResponseType = Literal[
    "json", "csv", "text", "count", "ids", "empty", "bytes", "background"
]
ExportFormat = Literal["json", "csv"]
ImportFormat = Literal["json", "csv"]

_UNSET = object()


@dataclass(frozen=True)
class APIRequest:
    """Declarative specification of a REDCap API request and its expected response shape."""

    payload: Dict[str, Any]
    response_type: ResponseType = "json"
    empty_columns: Tuple[str, ...] = ()


def serialize_value(value: Any) -> Any:
    """Convert Python booleans and dates/datetimes to REDCap API form strings."""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, date):
        return value.strftime("%Y-%m-%d")
    if isinstance(value, bool):
        return "true" if value else "false"
    return value


def serialize_data(
    data: Any,
    default_format: str = "json",
    csv_delimiter: Optional[str] = None,
) -> Tuple[Any, str]:
    """Serialize tabular or structured import payloads and return (serialized_data, format)."""
    if data is None:
        raise ValueError("Parameter 'data' must not be None.")
    if isinstance(data, pd.DataFrame):
        sep = csv_delimiter if csv_delimiter is not None else ","
        return data.to_csv(index=False, sep=sep), "csv"
    if isinstance(data, (dict, list)):
        return json.dumps(data), "json"
    return data, default_format


def _expand_indexed_field(
    payload: Dict[str, Any],
    field: str,
    items: Sequence[Any],
    *,
    require_non_empty: bool = False,
) -> None:
    if isinstance(items, (str, bytes)):
        raise TypeError(
            f"Parameter '{field}' must be a sequence of items (e.g. list), not {type(items).__name__}."
        )
    if require_non_empty and len(items) == 0:
        raise ValueError(f"Required parameter '{field}' must not be empty.")
    for index, item in enumerate(items):
        payload[f"{field}[{index}]"] = str(item)


def _apply_required_fields(payload: Dict[str, Any], fields: Mapping[str, Any]) -> None:
    for key, value in fields.items():
        if value is None:
            raise ValueError(f"Required parameter '{key}' must not be None.")
        payload[key] = serialize_value(value)


def _apply_optional_fields(payload: Dict[str, Any], fields: Mapping[str, Any]) -> None:
    for key, value in fields.items():
        if value is not None:
            payload[key] = serialize_value(value)


def _apply_indexed_fields(
    payload: Dict[str, Any],
    fields: Mapping[str, Optional[Sequence[Any]]],
    *,
    required: bool = False,
) -> None:
    for field, items in fields.items():
        if items is None:
            if required:
                raise ValueError(f"Required parameter '{field}' must not be None.")
            continue
        _expand_indexed_field(payload, field, items, require_non_empty=required)


def build_payload(
    base: Mapping[str, Any],
    *,
    required: Optional[Mapping[str, Any]] = None,
    optional: Optional[Mapping[str, Any]] = None,
    indexed: Optional[Mapping[str, Optional[Sequence[Any]]]] = None,
    required_indexed: Optional[Mapping[str, Sequence[Any]]] = None,
    data: Any = _UNSET,
    default_data_format: str = "json",
    csv_delimiter: Optional[str] = None,
) -> Dict[str, Any]:
    """Build a form-encoded REDCap request payload dictionary without mutating inputs."""
    payload: Dict[str, Any] = {k: serialize_value(v) for k, v in base.items()}

    if required:
        _apply_required_fields(payload, required)
    if optional:
        _apply_optional_fields(payload, optional)
    if indexed:
        _apply_indexed_fields(payload, indexed, required=False)
    if required_indexed:
        _apply_indexed_fields(payload, required_indexed, required=True)

    if data is not _UNSET:
        serialized_data, resolved_format = serialize_data(
            data,
            default_format=default_data_format,
            csv_delimiter=csv_delimiter,
        )
        payload["data"] = serialized_data
        payload["format"] = resolved_format

    return payload


def export_response_type(format_value: str) -> ResponseType:
    """Map an export format parameter ('json', 'csv', 'xml', 'odm') to its parser type."""
    if format_value == "json":
        return "json"
    if format_value == "csv":
        return "csv"
    return "text"
