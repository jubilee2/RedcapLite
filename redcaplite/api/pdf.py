from __future__ import annotations

from typing import Optional
from .utils import APIRequest, optional_field


@optional_field('record')
@optional_field('event')
@optional_field('instrument')
@optional_field('repeat_instance')
@optional_field('allRecords')
@optional_field('compactDisplay')
def export_pdf(
    record: Optional[str | int] = None,
    event: Optional[str] = None,
    instrument: Optional[str] = None,
    repeat_instance: Optional[int] = None,
    allRecords: Optional[bool] = None,
    compactDisplay: Optional[bool] = None,
) -> APIRequest:
    new_data = {
        'content': 'pdf'
    }
    return APIRequest(new_data, 'bytes')
