from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Literal, Optional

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
def get_arms(
    arms: Optional[Iterable[int | str]] = None,
    format: ExportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "arm", "format": format}),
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


@field_to_index("arms", required=True)
def delete_arms(arms: Iterable[int | str]) -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "arm", "action": "delete", "format": "json"}),
        response_type="count",
    )
