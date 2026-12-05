from __future__ import annotations

from typing import Any, Literal, Optional, Sequence

from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, ImportFormat, build_payload, export_response_type


def get_arms(
    arms: Optional[Sequence[UnionIntOrStr]] = None,
    format: ExportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "arm", "format": format},
            indexed={"arms": arms},
        ),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("get_arms"),
    )


def import_arms(
    data: Any,
    override: Optional[Literal[0, 1]] = None,
    format: ImportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "arm", "action": "import"},
            optional={"override": override},
            data=data,
            default_data_format=format,
        ),
        response_type="count",
    )


def delete_arms(arms: Sequence[UnionIntOrStr]) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "arm", "action": "delete", "format": "json"},
            required_indexed={"arms": arms},
        ),
        response_type="count",
    )


UnionIntOrStr = int | str
