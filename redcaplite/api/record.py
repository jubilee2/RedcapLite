from __future__ import annotations

from typing import Any, Literal, Optional
from .utils import APIRequest, ResponseType, data_formatter, field_to_index, optional_field, require_field

RecordExportFormat = Literal['json', 'csv', 'xml', 'odm']
RecordImportFormat = Literal['json', 'csv', 'xml', 'odm']
RecordType = Literal['flat', 'eav']
ReturnContent = Literal['count', 'ids', 'auto_ids', 'nothing']


def _import_response_type(return_content: str, bg_flag: Optional[int]) -> ResponseType:
    if bg_flag == 1:
        return 'background'
    if return_content == 'count':
        return 'count'
    if return_content in ('ids', 'auto_ids'):
        return 'ids'
    return 'empty'


@optional_field('format', 'csv')
@field_to_index('records')
@field_to_index('fields')
@field_to_index('forms')
@field_to_index('events')
@optional_field('rawOrLabel')
@optional_field('rawOrLabelHeaders')
@optional_field('exportCheckboxLabel')
@optional_field('exportSurveyFields')
@optional_field('exportDataAccessGroups')
@optional_field('filterLogic')
@optional_field('dateRangeBegin')
@optional_field('dateRangeEnd')
@optional_field('csvDelimiter')
@optional_field('decimalCharacter')
@optional_field('exportBlankForGrayFormStatus')
def export_records(data):
    fmt = data.get('format') or 'csv'
    new_data = {
        'content': 'record',
        'action': 'export',
        'type': data.get('type') or 'flat',
    }
    return APIRequest(new_data, 'text' if fmt in ('xml', 'odm') else 'csv' if fmt == 'csv' else 'json')


@data_formatter
@optional_field('overwriteBehavior', 'normal')
@optional_field('forceAutoNumber', 'false')
@optional_field('dateFormat')
@optional_field('csvDelimiter')
@optional_field('returnContent', 'ids')
def import_records(data):
    bg_raw = data.get('backgroundProcess')
    bg_flag = None if bg_raw is None else (1 if bg_raw else 0)
    new_data: dict[str, Any] = {
        'content': 'record',
        'action': 'import',
        'type': data.get('type') or 'flat',
    }
    if bg_flag is not None:
        new_data['backgroundProcess'] = bg_flag
    return APIRequest(new_data, _import_response_type(data.get('returnContent') or 'ids', bg_flag))


@field_to_index('records', True)
@optional_field('arm')
@optional_field('instrument')
@optional_field('event')
@optional_field('repeat_instance')
@optional_field('delete_logging')
def delete_records(data):
    new_data = {
        'content': 'record',
        'action': 'delete',
        'format': 'json'
    }
    return APIRequest(new_data, 'count')


@require_field('record')
@require_field('new_record_name')
@optional_field('arm')
def rename_record(data):
    new_data = {
        'content': 'record',
        'action': 'rename',
    }
    return APIRequest(new_data, 'empty')


def generate_next_record_name(data=None):
    new_data = {
        'content': 'generateNextRecordName',
    }
    return APIRequest(new_data, 'text')
