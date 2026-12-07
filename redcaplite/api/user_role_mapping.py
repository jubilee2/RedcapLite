from typing import Any
from .utils import APIRequest, ExportFormat, ImportFormat, json_data_formatter, optional_field


@optional_field('format', 'json')
def get_user_role_mappings(format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'userRoleMapping',
    }
    return APIRequest(new_data, format)


@json_data_formatter
def import_user_role_mappings(data: Any, format: ImportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'userRoleMapping',
        'action': 'import',
    }
    return APIRequest(new_data, 'count')
