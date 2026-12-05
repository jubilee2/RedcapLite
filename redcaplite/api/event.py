from __future__ import annotations

from typing import Any, Literal, Optional, Sequence

from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, ImportFormat, build_payload, export_response_type


def get_events(
    arms: Optional[Sequence[int | str]] = None,
    format: ExportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "event", "format": format},
            indexed={"arms": arms},
        ),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("get_events"),
    )


def import_events(
    data: Any,
    override: Optional[Literal[0, 1]] = None,
    format: ImportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "event", "action": "import"},
            optional={"override": override},
            data=data,
            default_data_format=format,
        ),
        response_type="count",
    )


def delete_events(events: Sequence[str]) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "event", "action": "delete", "format": "json"},
            required_indexed={"events": events},
        ),
        response_type="count",
    )
