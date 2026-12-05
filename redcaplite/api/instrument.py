from __future__ import annotations

from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, build_payload, export_response_type


def get_instruments(format: ExportFormat = "json") -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "instrument", "format": format}),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("get_instruments"),
    )
