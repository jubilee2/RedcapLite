from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime
import functools
import json
from typing import Any, Callable, Dict, Literal, Optional, Tuple
import pandas as pd

ResponseType = Literal['json', 'csv', 'text', 'count', 'ids', 'empty', 'bytes', 'background']
ExportFormat = Literal['json', 'csv']
ImportFormat = Literal['json', 'csv']


@dataclass(frozen=True)
class APIRequest:
    payload: Dict[str, Any]
    response_type: ResponseType
    empty_columns: Tuple[str, ...] = ()

    def merge_payload(self, extra: Mapping[str, Any]) -> APIRequest:
        if not extra:
            return self
        return APIRequest(
            payload={**self.payload, **extra},
            response_type=self.response_type,
            empty_columns=self.empty_columns,
        )


EndpointBuilder = Callable[[Mapping[str, Any]], APIRequest]


def serialize_value(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, date):
        return value.strftime("%Y-%m-%d")
    if isinstance(value, bool):
        return "true" if value else "false"
    return value


def serialize_data(
    data: Any,
    default_format: str = 'json',
    csv_delimiter: Optional[str] = None,
) -> Tuple[Any, str]:
    if data is None:
        raise ValueError("Parameter 'data' must not be None.")
    if isinstance(data, pd.DataFrame):
        sep = csv_delimiter if csv_delimiter is not None else ','
        return data.to_csv(index=False, sep=sep), 'csv'
    if isinstance(data, (dict, list)):
        return json.dumps(data), 'json'
    return data, default_format


def data_formatter(func: EndpointBuilder) -> EndpointBuilder:
    @functools.wraps(func)
    def wrapper(data: Mapping[str, Any]) -> APIRequest:
        result = func(data)
        fmt_arg = data.get('format')
        default_fmt = fmt_arg if fmt_arg is not None else result.payload.get('format', 'json')
        serialized, resolved_fmt = serialize_data(
            data.get('data'),
            default_format=default_fmt,
            csv_delimiter=data.get('csvDelimiter'),
        )
        return result.merge_payload({'data': serialized, 'format': resolved_fmt})

    return wrapper


json_data_formatter = data_formatter


def _extract_indexed_entries(field: str, items: Any, *, required: bool) -> Dict[str, str]:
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


def field_to_index(field: str, required: bool = False) -> Callable[[EndpointBuilder], EndpointBuilder]:
    def decorator(func: EndpointBuilder) -> EndpointBuilder:
        @functools.wraps(func)
        def wrapper(data: Mapping[str, Any]) -> APIRequest:
            indexed = _extract_indexed_entries(field, data.get(field), required=required)
            result = func(data)
            return result.merge_payload(indexed)

        return wrapper

    return decorator


def require_field(field: str) -> Callable[[EndpointBuilder], EndpointBuilder]:
    def decorator(func: EndpointBuilder) -> EndpointBuilder:
        @functools.wraps(func)
        def wrapper(data: Mapping[str, Any]) -> APIRequest:
            if not isinstance(data, Mapping):
                raise TypeError(f"Expected a mapping for endpoint data, not {type(data).__name__}.")
            val = data[field]
            if val is None:
                raise ValueError(f"Required parameter '{field}' must not be None.")
            result = func(data)
            return result.merge_payload({field: serialize_value(val)})

        return wrapper

    return decorator


def optional_field(field: str, default: Any = None) -> Callable[[EndpointBuilder], EndpointBuilder]:
    def decorator(func: EndpointBuilder) -> EndpointBuilder:
        @functools.wraps(func)
        def wrapper(data: Mapping[str, Any]) -> APIRequest:
            val = data.get(field)
            resolved = default if val is None else val
            result = func(data)
            if resolved is None:
                return result
            return result.merge_payload({field: serialize_value(resolved)})

        return wrapper

    return decorator
