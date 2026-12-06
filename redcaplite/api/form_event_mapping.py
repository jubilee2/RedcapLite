from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Optional
from .schemas import get_empty_csv_columns
from .utils import (
    APIRequest, ExportFormat, ImportFormat, export_response_type, json_data_formatter, field_to_index, optional_field
)


@optional_field('format', 'json')
@field_to_index('arms')
def get_form_event_mappings(arms: Optional[Iterable[int | str]] = None, format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'formEventMapping',
    }
    return APIRequest(new_data, export_response_type(format), get_empty_csv_columns('get_form_event_mappings'))


@json_data_formatter
def import_form_event_mappings(data: Any, format: ImportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'formEventMapping',
        'action': 'import',
    }
    return APIRequest(new_data, 'count')
