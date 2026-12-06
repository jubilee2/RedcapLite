from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Optional
from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, ImportFormat, data_formatter, export_response_type, field_to_index, optional_field


@optional_field('format', 'csv')
@field_to_index('fields')
@field_to_index('forms')
def get_metadata(
    fields: Optional[Iterable[str]] = None,
    forms: Optional[Iterable[str]] = None,
    format: ExportFormat = 'csv',
) -> APIRequest:
    new_data = {
        'content': 'metadata',
    }
    return APIRequest(new_data, export_response_type(format), get_empty_csv_columns('get_metadata'))


@data_formatter
def import_metadata(data: Any, format: ImportFormat = 'csv') -> APIRequest:
    new_data = {
        'content': 'metadata',
    }
    return APIRequest(new_data, 'count')
