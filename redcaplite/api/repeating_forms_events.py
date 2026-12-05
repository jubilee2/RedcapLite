from __future__ import annotations

from typing import Any

from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, ImportFormat, build_payload, export_response_type


def get_repeating_forms_events(format: ExportFormat = "json") -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "repeatingFormsEvents", "format": format}),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("get_repeating_forms_events"),
    )


def import_repeating_forms_events(
    data: Any,
    format: ImportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "repeatingFormsEvents"},
            data=data,
            default_data_format=format,
        ),
        response_type="count",
    )
