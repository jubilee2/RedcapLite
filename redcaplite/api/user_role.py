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


@field_to_index("roles", required=True)
def delete_user_roles(roles: Iterable[str | int]) -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "userRole", "action": "delete", "format": "json"}),
        response_type="count",
    )
