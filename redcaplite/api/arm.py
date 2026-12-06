from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Literal, Optional
from .schemas import get_empty_csv_columns
from .utils import (
    APIRequest, ExportFormat, ImportFormat, export_response_type, json_data_formatter, field_to_index, optional_field
)


@optional_field('format', 'json')
@field_to_index('arms')
def get_arms(arms: Optional[Iterable[int | str]] = None, format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'arm',
    }
    return APIRequest(new_data, export_response_type(format), get_empty_csv_columns('get_arms'))


@json_data_formatter
@optional_field('override')
def import_arms(data: Any, override: Optional[Literal[0, 1]] = None, format: ImportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'arm',
        'action': 'import',
    }
    return APIRequest(new_data, 'count')


@field_to_index('arms', True)
def delete_arms(arms: Iterable[int | str]) -> APIRequest:
    new_data = {
        'content': 'arm',
        'action': 'delete',
        'format': 'json'
    }
    return APIRequest(new_data, 'count')
