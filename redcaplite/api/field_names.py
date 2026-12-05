from __future__ import annotations

from typing import Optional

from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, build_payload, export_response_type


def get_field_names(
    field: Optional[str] = None,
    format: ExportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "exportFieldNames", "format": format},
            optional={"field": field},
        ),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("get_field_names"),
    )
