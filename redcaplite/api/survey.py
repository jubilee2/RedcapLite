from __future__ import annotations

from typing import Optional
from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, export_response_type, optional_field, require_field


@require_field('record')
@require_field('instrument')
@optional_field('event')
@optional_field('repeat_instance')
def get_survey_link(
    record: str | int,
    instrument: str,
    event: Optional[str] = None,
    repeat_instance: Optional[int] = None,
) -> APIRequest:
    new_data = {
        'content': 'surveyLink'
    }
    return APIRequest(new_data, 'text')


@require_field('instrument')
@optional_field('event')
@optional_field('format', 'csv')
def get_participant_list(
    instrument: str,
    event: Optional[str] = None,
    format: ExportFormat = 'csv',
) -> APIRequest:
    new_data = {
        'content': 'participantList'
    }
    return APIRequest(new_data, export_response_type(format), get_empty_csv_columns('get_participant_list'))


@require_field('record')
def get_survey_queue_link(record: str | int) -> APIRequest:
    new_data = {
        'content': 'surveyQueueLink'
    }
    return APIRequest(new_data, 'text')


@require_field('record')
@require_field('instrument')
@optional_field('event')
@optional_field('repeat_instance')
def get_survey_return_code(
    record: str | int,
    instrument: str,
    event: Optional[str] = None,
    repeat_instance: Optional[int] = None,
) -> APIRequest:
    new_data = {
        'content': 'surveyReturnCode'
    }
    return APIRequest(new_data, 'text')
