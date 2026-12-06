from typing import Any
from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, ImportFormat, export_response_type, json_data_formatter, optional_field


@optional_field('format', 'json')
def get_user_role_mappings(format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'userRoleMapping',
    }
    return APIRequest(new_data, export_response_type(format), get_empty_csv_columns('get_user_role_mappings'))


@json_data_formatter
def import_user_role_mappings(data: Any, format: ImportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'userRoleMapping',
        'action': 'import',
    }
    return APIRequest(new_data, 'count')
