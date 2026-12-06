from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from .schemas import get_empty_csv_columns
from .utils import (
    APIRequest,
    ExportFormat,
    ImportFormat,
    build_payload,
    export_response_type,
    field_to_index,
)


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


@field_to_index("users", required=True)
def delete_users(users: Iterable[str]) -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "user", "action": "delete", "format": "json"}),
        response_type="count",
    )
