from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional
from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, export_response_type, optional_field

LogType = Literal[
    'export', 'manage', 'user', 'record', 'record_add', 'record_edit', 'record_delete', 'lock_record', 'page_view'
]


@optional_field('logtype')
@optional_field('user')
@optional_field('record')
@optional_field('dag')
@optional_field('beginTime')
@optional_field('endTime')
@optional_field('format', 'csv')
def get_logs(
    format: ExportFormat = 'csv',
    logtype: Optional[LogType] = None,
    user: Optional[str] = None,
    record: Optional[str] = None,
    dag: Optional[str] = None,
    beginTime: Optional[datetime | str] = None,
    endTime: Optional[datetime | str] = None,
) -> APIRequest:
    new_data = {
        'content': 'log'
    }
    return APIRequest(new_data, export_response_type(format), get_empty_csv_columns('get_logs'))
