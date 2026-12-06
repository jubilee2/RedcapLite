from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Literal, Optional
from .schemas import get_empty_csv_columns
from .utils import (
    APIRequest, ExportFormat, ImportFormat, export_response_type, json_data_formatter, field_to_index, optional_field
)


@optional_field('format', 'json')
@field_to_index('arms')
def get_events(arms: Optional[Iterable[int | str]] = None, format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'event',
    }
    return APIRequest(new_data, export_response_type(format), get_empty_csv_columns('get_events'))


@json_data_formatter
@optional_field('override')
def import_events(data: Any, override: Optional[Literal[0, 1]] = None, format: ImportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'event',
        'action': 'import',
    }
    return APIRequest(new_data, 'count')


@field_to_index('events', True)
def delete_events(events: Iterable[str]) -> APIRequest:
    new_data = {
        'content': 'event',
        'action': 'delete',
        'format': 'json'
    }
    return APIRequest(new_data, 'count')
