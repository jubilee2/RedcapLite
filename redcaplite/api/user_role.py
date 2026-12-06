from __future__ import annotations

from collections.abc import Iterable
from typing import Any
from .schemas import get_empty_csv_columns
from .utils import (
    APIRequest, ExportFormat, ImportFormat, export_response_type, json_data_formatter, field_to_index, optional_field
)


@optional_field('format', 'json')
def get_user_roles(format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'userRole',
    }
    return APIRequest(new_data, export_response_type(format), get_empty_csv_columns('get_user_roles'))


@json_data_formatter
def import_user_roles(data: Any, format: ImportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'userRole',
    }
    return APIRequest(new_data, 'count')


@field_to_index('roles', True)
def delete_user_roles(roles: Iterable[str | int]) -> APIRequest:
    new_data = {
        'content': 'userRole',
        'action': 'delete',
        'format': 'json'
    }
    return APIRequest(new_data, 'count')
