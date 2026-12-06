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


def get_dags(format: ExportFormat = "json") -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "dag", "format": format}),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("get_dags"),
    )


def import_dags(data: Any, format: ImportFormat = "json") -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "dag", "action": "import"},
            data=data,
            default_data_format=format,
        ),
        response_type="count",
    )


@field_to_index("dags", required=True)
def delete_dags(dags: Iterable[str]) -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "dag", "action": "delete", "format": "json"}),
        response_type="count",
    )


def switch_dag(dag: str) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "dag", "action": "switch"},
            required={"dag": dag},
        ),
        response_type="empty",
    )
