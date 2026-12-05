from __future__ import annotations

from typing import Any

from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, ImportFormat, build_payload, export_response_type


def get_user_role_mappings(format: ExportFormat = "json") -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "userRoleMapping", "format": format}),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("get_user_role_mappings"),
    )


def import_user_role_mappings(
    data: Any,
    format: ImportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "userRoleMapping", "action": "import"},
            data=data,
            default_data_format=format,
        ),
        response_type="count",
    )
