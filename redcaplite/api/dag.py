from __future__ import annotations

from collections.abc import Iterable
from typing import Any
from .schemas import get_empty_csv_columns
from .utils import (
    APIRequest, ExportFormat, ImportFormat, export_response_type,
    json_data_formatter, field_to_index, optional_field, require_field,
)


@optional_field('format', 'json')
def get_dags(format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'dag',
    }
    return APIRequest(new_data, export_response_type(format), get_empty_csv_columns('get_dags'))


@json_data_formatter
def import_dags(data: Any, format: ImportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'dag',
        'action': 'import',
    }
    return APIRequest(new_data, 'count')


@field_to_index('dags', True)
def delete_dags(dags: Iterable[str]) -> APIRequest:
    new_data = {
        'content': 'dag',
        'action': 'delete',
        'format': 'json'
    }
    return APIRequest(new_data, 'count')


@require_field('dag')
def switch_dag(dag: str) -> APIRequest:
    new_data = {
        'content': 'dag',
        'action': 'switch',
    }
    return APIRequest(new_data, 'empty')
