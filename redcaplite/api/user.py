from __future__ import annotations

from typing import Any, Sequence

from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, ImportFormat, build_payload, export_response_type


def get_users(format: ExportFormat = "json") -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "user", "format": format}),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("get_users"),
    )


def import_users(data: Any, format: ImportFormat = "json") -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "user"},
            data=data,
            default_data_format=format,
        ),
        response_type="count",
    )


def delete_users(users: Sequence[str]) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "user", "action": "delete", "format": "json"},
            required_indexed={"users": users},
        ),
        response_type="count",
    )
