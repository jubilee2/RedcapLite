from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Optional

from .schemas import get_empty_csv_columns
from .utils import (
    APIRequest,
    ExportFormat,
    ImportFormat,
    build_payload,
    export_response_type,
    field_to_index,
)


@field_to_index("arms")
def get_form_event_mappings(
    arms: Optional[Iterable[int | str]] = None,
    format: ExportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "formEventMapping", "format": format}),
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
