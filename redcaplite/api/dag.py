from __future__ import annotations

from typing import Any, Sequence

from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, ImportFormat, build_payload, export_response_type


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


def delete_dags(dags: Sequence[str]) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "dag", "action": "delete", "format": "json"},
            required_indexed={"dags": dags},
        ),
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
