from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime
import functools
import inspect
import json
from typing import (
    Any,
    Callable,
    Dict,
    Literal,
    Optional,
    ParamSpec,
    Tuple,
    TypeVar,
    overload,
)

import pandas as pd

ResponseType = Literal[
    "json", "csv", "text", "count", "ids", "empty", "bytes", "background"
]
ExportFormat = Literal["json", "csv"]
ImportFormat = Literal["json", "csv"]

_UNSET = object()

P = ParamSpec("P")
R = TypeVar("R", "APIRequest", Dict[str, Any])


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


def _extract_indexed_entries(
    field: str,
    items: Any,
    *,
    required: bool,
) -> Dict[str, str]:
    if items is None:
        if required:
            raise ValueError(f"Required parameter '{field}' must not be None.")
        return {}
    if isinstance(items, (str, bytes, Mapping)) or not isinstance(items, Iterable):
        raise TypeError(
            f"Parameter '{field}' must be an iterable of items (e.g. list), not {type(items).__name__}."
        )
    item_list = list(items)
    if required and not item_list:
        raise ValueError(f"Required parameter '{field}' must not be empty.")
    return {f"{field}[{index}]": str(item) for index, item in enumerate(item_list)}


@overload
def _merge_indexed_result(
    result: APIRequest, indexed_entries: Dict[str, str]
) -> APIRequest: ...


@overload
def _merge_indexed_result(
    result: Dict[str, Any], indexed_entries: Dict[str, str]
) -> Dict[str, Any]: ...


def _merge_indexed_result(
    result: APIRequest | Dict[str, Any],
    indexed_entries: Dict[str, str],
) -> APIRequest | Dict[str, Any]:
    if isinstance(result, APIRequest):
        return APIRequest(
            payload={**result.payload, **indexed_entries},
            response_type=result.response_type,
            empty_columns=result.empty_columns,
        )
    return {**result, **indexed_entries}


def field_to_index(
    field: str,
    required: bool = False,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    Decorator that expands an iterable function argument into REDCap indexed form keys
    (e.g. ``arms=[1, 2]`` -> ``{'arms[0]': '1', 'arms[1]': '2'}``) while preserving
    the wrapped function's signature and static types.
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        sig = inspect.signature(func)
        if field not in sig.parameters:
            raise ValueError(
                f"@field_to_index('{field}') target parameter not found in {func.__name__}{sig}."
            )

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            indexed_entries = _extract_indexed_entries(
                field,
                bound.arguments.get(field),
                required=required,
            )
            result = func(*args, **kwargs)
            if not indexed_entries:
                return result
            return _merge_indexed_result(result, indexed_entries)

        return wrapper

    return decorator


def _apply_required_fields(payload: Dict[str, Any], fields: Mapping[str, Any]) -> None:
    for key, value in fields.items():
        if value is None:
            raise ValueError(f"Required parameter '{key}' must not be None.")
        payload[key] = serialize_value(value)


def _apply_optional_fields(payload: Dict[str, Any], fields: Mapping[str, Any]) -> None:
    for key, value in fields.items():
        if value is not None:
            payload[key] = serialize_value(value)


def build_payload(
    base: Mapping[str, Any],
    *,
    required: Optional[Mapping[str, Any]] = None,
    optional: Optional[Mapping[str, Any]] = None,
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
