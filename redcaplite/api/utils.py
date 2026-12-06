from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime
import functools
import inspect
import json
from typing import Any, Callable, Dict, Literal, Optional, ParamSpec, Tuple, TypeVar, overload
import pandas as pd

ResponseType = Literal['json', 'csv', 'text', 'count', 'ids', 'empty', 'bytes', 'background']
ExportFormat = Literal['json', 'csv']
ImportFormat = Literal['json', 'csv']

P = ParamSpec('P')
R = TypeVar('R', 'APIRequest', Dict[str, Any])


@dataclass(frozen=True)
class APIRequest:
    payload: Dict[str, Any]
    response_type: ResponseType = 'json'
    empty_columns: Tuple[str, ...] = ()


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


def export_response_type(format_value: str) -> ResponseType:
    if format_value == 'json':
        return 'json'
    if format_value == 'csv':
        return 'csv'
    return 'text'


@overload
def _merge_payload(result: APIRequest, extra: Mapping[str, Any]) -> APIRequest: ...


@overload
def _merge_payload(result: Dict[str, Any], extra: Mapping[str, Any]) -> Dict[str, Any]: ...


def _merge_payload(
    result: APIRequest | Dict[str, Any],
    extra: Mapping[str, Any],
) -> APIRequest | Dict[str, Any]:
    if not extra:
        return result
    if isinstance(result, APIRequest):
        return APIRequest(
            payload={**result.payload, **extra},
            response_type=result.response_type,
            empty_columns=result.empty_columns,
        )
    return {**result, **extra}


def _check_param(func: Callable[..., Any], field: str, decorator_name: str) -> inspect.Signature:
    sig = inspect.signature(func)
    if field not in sig.parameters:
        raise ValueError(f"@{decorator_name}('{field}') target parameter not found in {func.__name__}{sig}.")
    return sig


def data_formatter(func: Callable[P, R]) -> Callable[P, R]:
    sig = _check_param(func, 'data', 'data_formatter')

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        bound = sig.bind(*args, **kwargs)
        bound.apply_defaults()
        result = func(*args, **kwargs)
        base_payload = result.payload if isinstance(result, APIRequest) else result
        fmt_arg = bound.arguments.get('format')
        default_fmt = fmt_arg if fmt_arg is not None else base_payload.get('format', 'json')
        serialized, resolved_fmt = serialize_data(
            bound.arguments.get('data'),
            default_format=default_fmt,
            csv_delimiter=bound.arguments.get('csvDelimiter'),
        )
        return _merge_payload(result, {'data': serialized, 'format': resolved_fmt})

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


def field_to_index(field: str, required: bool = False) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        sig = _check_param(func, field, 'field_to_index')

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            indexed = _extract_indexed_entries(field, bound.arguments.get(field), required=required)
            result = func(*args, **kwargs)
            return _merge_payload(result, indexed)

        return wrapper

    return decorator


def require_field(field: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        sig = _check_param(func, field, 'require_field')

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            val = bound.arguments.get(field)
            if val is None:
                raise ValueError(f"Required parameter '{field}' must not be None.")
            result = func(*args, **kwargs)
            return _merge_payload(result, {field: serialize_value(val)})

        return wrapper

    return decorator


def optional_field(field: str, default: Any = None) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        sig = _check_param(func, field, 'optional_field')

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            val = bound.arguments.get(field)
            resolved = default if val is None else val
            result = func(*args, **kwargs)
            if resolved is None:
                return result
            return _merge_payload(result, {field: serialize_value(resolved)})

        return wrapper

    return decorator
