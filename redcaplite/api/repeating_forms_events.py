from typing import Any
from .utils import APIRequest, ExportFormat, ImportFormat, json_data_formatter, optional_field


@optional_field('format', 'json')
def get_repeating_forms_events(format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'repeatingFormsEvents',
    }
    return APIRequest(new_data, format)


@json_data_formatter
def import_repeating_forms_events(data: Any, format: ImportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'repeatingFormsEvents',
    }
    return APIRequest(new_data, 'count')
