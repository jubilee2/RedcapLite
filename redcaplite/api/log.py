from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, build_payload, export_response_type

LogType = Literal[
    "export",
    "manage",
    "user",
    "record",
    "record_add",
    "record_edit",
    "record_delete",
    "lock_record",
    "page_view",
]


def get_logs(
    format: ExportFormat = "csv",
    logtype: Optional[LogType] = None,
    user: Optional[str] = None,
    record: Optional[str] = None,
    dag: Optional[str] = None,
    beginTime: Optional[datetime | str] = None,
    endTime: Optional[datetime | str] = None,
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "log", "format": format},
            optional={
                "logtype": logtype,
                "user": user,
                "record": record,
                "dag": dag,
                "beginTime": beginTime,
                "endTime": endTime,
            },
        ),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("get_logs"),
    )
