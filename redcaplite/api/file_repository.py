from __future__ import annotations

from typing import Optional
from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, export_response_type, optional_field, require_field


@require_field('name')
@optional_field('folder_id')
@optional_field('dag_id')
@optional_field('role_id')
def create_folder_file_repository(
    name: str,
    folder_id: Optional[int | str] = None,
    dag_id: Optional[int | str] = None,
    role_id: Optional[int | str] = None,
) -> APIRequest:
    new_data = {
        'content': 'fileRepository',
        'action': 'createFolder',
        'format': 'json'
    }
    return APIRequest(new_data, 'json')


@optional_field('format', 'json')
@optional_field('folder_id')
def list_file_repository(folder_id: Optional[int | str] = None, format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'fileRepository',
        'action': 'list',
    }
    return APIRequest(new_data, export_response_type(format), get_empty_csv_columns('list_file_repository'))


@require_field('doc_id')
def export_file_repository(doc_id: int | str) -> APIRequest:
    new_data = {
        'content': 'fileRepository',
        'action': 'export',
    }
    return APIRequest(new_data, 'bytes')


@optional_field('folder_id')
def import_file_repository(folder_id: Optional[int | str] = None) -> APIRequest:
    new_data = {
        'content': 'fileRepository',
        'action': 'import'
    }
    return APIRequest(new_data, 'empty')


@require_field('doc_id')
def delete_file_repository(doc_id: int | str) -> APIRequest:
    new_data = {
        'content': 'fileRepository',
        'action': 'delete',
    }
    return APIRequest(new_data, 'empty')
