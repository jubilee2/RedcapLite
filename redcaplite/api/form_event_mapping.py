from __future__ import annotations

from typing import Any, Optional, Sequence

from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, ImportFormat, build_payload, export_response_type


def get_form_event_mappings(
    arms: Optional[Sequence[int | str]] = None,
    format: ExportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "formEventMapping", "format": format},
            indexed={"arms": arms},
        ),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("get_form_event_mappings"),
    )


def import_form_event_mappings(
    data: Any,
    format: ImportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "formEventMapping", "action": "import"},
            data=data,
            default_data_format=format,
        ),
        response_type="count",
    )
