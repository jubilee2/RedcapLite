from __future__ import annotations

from typing import Optional

from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, build_payload, export_response_type


def create_folder_file_repository(
    name: str,
    folder_id: Optional[int | str] = None,
    dag_id: Optional[int | str] = None,
    role_id: Optional[int | str] = None,
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "fileRepository", "action": "createFolder", "format": "json"},
            required={"name": name},
            optional={"folder_id": folder_id, "dag_id": dag_id, "role_id": role_id},
        ),
        response_type="json",
    )


def list_file_repository(
    folder_id: Optional[int | str] = None,
    format: ExportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "fileRepository", "action": "list", "format": format},
            optional={"folder_id": folder_id},
        ),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("list_file_repository"),
    )


def export_file_repository(doc_id: int | str) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "fileRepository", "action": "export"},
            required={"doc_id": doc_id},
        ),
        response_type="bytes",
    )


def import_file_repository(folder_id: Optional[int | str] = None) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "fileRepository", "action": "import"},
            optional={"folder_id": folder_id},
        ),
        response_type="empty",
    )


def delete_file_repository(doc_id: int | str) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "fileRepository", "action": "delete"},
            required={"doc_id": doc_id},
        ),
        response_type="empty",
    )
