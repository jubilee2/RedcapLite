from collections.abc import Iterable
from typing import Any
from .utils import APIRequest, ExportFormat, ImportFormat, json_data_formatter, field_to_index, optional_field


@optional_field('format', 'json')
def get_users(format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'user',
    }
    return APIRequest(new_data, format)


@json_data_formatter
def import_users(data: Any, format: ImportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'user',
    }
    return APIRequest(new_data, 'count')


@field_to_index('users', True)
def delete_users(users: Iterable[str]) -> APIRequest:
    new_data = {
        'content': 'user',
        'action': 'delete',
        'format': 'json'
    }
    return APIRequest(new_data, 'count')
