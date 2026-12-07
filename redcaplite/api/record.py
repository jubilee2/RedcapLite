from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any, Literal, Optional
from .utils import APIRequest, ResponseType, data_formatter, field_to_index, optional_field, require_field

RecordExportFormat = Literal['json', 'csv', 'xml', 'odm']
RecordImportFormat = Literal['json', 'csv', 'xml', 'odm']
RecordType = Literal['flat', 'eav']
ReturnContent = Literal['count', 'ids', 'auto_ids', 'nothing']


def _import_response_type(return_content: ReturnContent, bg_flag: Optional[int]) -> ResponseType:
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
def export_records(
    format: RecordExportFormat = 'csv',
    type: RecordType = 'flat',
    records: Optional[Iterable[str | int]] = None,
    fields: Optional[Iterable[str]] = None,
    forms: Optional[Iterable[str]] = None,
    events: Optional[Iterable[str]] = None,
    rawOrLabel: Optional[Literal['raw', 'label']] = 'raw',
    rawOrLabelHeaders: Optional[Literal['raw', 'label']] = None,
    exportCheckboxLabel: Optional[bool] = None,
    exportSurveyFields: Optional[bool] = None,
    exportDataAccessGroups: Optional[bool] = None,
    filterLogic: Optional[str] = None,
    dateRangeBegin: Optional[datetime | str] = None,
    dateRangeEnd: Optional[datetime | str] = None,
    csvDelimiter: Optional[str] = None,
    decimalCharacter: Optional[str] = None,
    exportBlankForGrayFormStatus: Optional[bool] = None,
) -> APIRequest:
    new_data = {
        'content': 'record',
        'action': 'export',
        'type': type,
    }
    return APIRequest(new_data, 'text' if format in ('xml', 'odm') else 'csv' if format == 'csv' else 'json')


@data_formatter
@optional_field('overwriteBehavior', 'normal')
@optional_field('forceAutoNumber', 'false')
@optional_field('dateFormat')
@optional_field('csvDelimiter')
@optional_field('returnContent', 'ids')
def import_records(
    data: Any,
    format: RecordImportFormat = 'csv',
    type: RecordType = 'flat',
    overwriteBehavior: Literal['normal', 'overwrite'] = 'normal',
    forceAutoNumber: bool = False,
    backgroundProcess: Optional[bool | Literal[0, 1]] = None,
    dateFormat: Optional[Literal['MDY', 'DMY', 'YMD']] = None,
    csvDelimiter: Optional[str] = None,
    returnContent: ReturnContent = 'ids',
) -> APIRequest:
    bg_flag = None if backgroundProcess is None else (1 if backgroundProcess else 0)
    new_data: dict[str, Any] = {
        'content': 'record',
        'action': 'import',
        'type': type,
    }
    if bg_flag is not None:
        new_data['backgroundProcess'] = bg_flag
    return APIRequest(new_data, _import_response_type(returnContent, bg_flag))


@field_to_index('records', True)
@optional_field('arm')
@optional_field('instrument')
@optional_field('event')
@optional_field('repeat_instance')
@optional_field('delete_logging')
def delete_records(
    records: Iterable[str | int],
    arm: Optional[int | str] = None,
    instrument: Optional[str] = None,
    event: Optional[str] = None,
    repeat_instance: Optional[int] = None,
    delete_logging: Optional[int | str] = None,
) -> APIRequest:
    new_data = {
        'content': 'record',
        'action': 'delete',
        'format': 'json'
    }
    return APIRequest(new_data, 'count')


@require_field('record')
@require_field('new_record_name')
@optional_field('arm')
def rename_record(
    record: str | int,
    new_record_name: str | int,
    arm: Optional[int | str] = None,
) -> APIRequest:
    new_data = {
        'content': 'record',
        'action': 'rename',
    }
    return APIRequest(new_data, 'empty')


def generate_next_record_name() -> APIRequest:
    new_data = {
        'content': 'generateNextRecordName',
    }
    return APIRequest(new_data, 'text')
