from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Optional
from .utils import (
    APIRequest, ExportFormat, ImportFormat, export_response_type, json_data_formatter, field_to_index, optional_field
)


@json_data_formatter
@optional_field('odm')
def create_project(data: Any, odm: Optional[str] = None, format: ImportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'project',
    }
    return APIRequest(new_data, 'text')


@json_data_formatter
def import_project_settings(data: Any, format: ImportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'project_settings',
    }
    return APIRequest(new_data, 'count')


@optional_field('format', 'json')
def get_project(format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'project',
    }
    return APIRequest(new_data, export_response_type(format))


@optional_field('returnMetadataOnly')
@field_to_index('records')
@field_to_index('fields')
@field_to_index('events')
@optional_field('exportSurveyFields')
@optional_field('exportDataAccessGroups')
@optional_field('filterLogic')
@optional_field('exportFiles')
def get_project_xml(
    returnMetadataOnly: bool = False,
    records: Optional[Iterable[str | int]] = None,
    fields: Optional[Iterable[str]] = None,
    events: Optional[Iterable[str]] = None,
    exportSurveyFields: bool = False,
    exportDataAccessGroups: bool = False,
    filterLogic: Optional[str] = None,
    exportFiles: bool = False,
) -> APIRequest:
    new_data = {
        'content': 'project_xml',
        'format': 'xml',
    }
    return APIRequest(new_data, 'text')
