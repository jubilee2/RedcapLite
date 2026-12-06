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


@field_to_index("fields")
@field_to_index("forms")
def get_metadata(
    fields: Optional[Iterable[str]] = None,
    forms: Optional[Iterable[str]] = None,
    format: ExportFormat = "csv",
) -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "metadata", "format": format}),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("get_metadata"),
    )


def import_metadata(data: Any, format: ImportFormat = "csv") -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "metadata"},
            data=data,
            default_data_format=format,
        ),
        response_type="count",
    )
