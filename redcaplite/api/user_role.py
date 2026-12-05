from __future__ import annotations

from typing import Any, Sequence

from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, ImportFormat, build_payload, export_response_type


def get_user_roles(format: ExportFormat = "json") -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "userRole", "format": format}),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("get_user_roles"),
    )


def import_user_roles(data: Any, format: ImportFormat = "json") -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "userRole"},
            data=data,
            default_data_format=format,
        ),
        response_type="count",
    )


def delete_user_roles(roles: Sequence[str | int]) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "userRole", "action": "delete", "format": "json"},
            required_indexed={"roles": roles},
        ),
        response_type="count",
    )
