from __future__ import annotations

from typing import Optional
from .utils import APIRequest, optional_field, require_field


@require_field('record')
@require_field('field')
@optional_field('event')
@optional_field('repeat_instance')
def get_file(record: str | int, field: str, event: Optional[str] = None, repeat_instance: Optional[int] = None) -> APIRequest:
    new_data = {
        'content': 'file',
        'action': 'export',
    }
    return APIRequest(new_data, 'bytes')


@require_field('record')
@require_field('field')
@optional_field('event')
@optional_field('repeat_instance')
def import_file(
    record: str | int, field: str, event: Optional[str] = None, repeat_instance: Optional[int] = None
) -> APIRequest:
    new_data = {
        'content': 'file',
        'action': 'import',
    }
    return APIRequest(new_data, 'empty')


@require_field('record')
@require_field('field')
@optional_field('event')
@optional_field('repeat_instance')
def delete_file(
    record: str | int, field: str, event: Optional[str] = None, repeat_instance: Optional[int] = None
) -> APIRequest:
    new_data = {
        'content': 'file',
        'action': 'delete',
    }
    return APIRequest(new_data, 'empty')
