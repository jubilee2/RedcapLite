from __future__ import annotations

from typing import Optional

from .utils import APIRequest, build_payload


def get_file(
    record: str | int,
    field: str,
    event: Optional[str] = None,
    repeat_instance: Optional[int] = None,
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "file", "action": "export"},
            required={"record": record, "field": field},
            optional={"event": event, "repeat_instance": repeat_instance},
        ),
        response_type="bytes",
    )


def import_file(
    record: str | int,
    field: str,
    event: Optional[str] = None,
    repeat_instance: Optional[int] = None,
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "file", "action": "import"},
            required={"record": record, "field": field},
            optional={"event": event, "repeat_instance": repeat_instance},
        ),
        response_type="empty",
    )


def delete_file(
    record: str | int,
    field: str,
    event: Optional[str] = None,
    repeat_instance: Optional[int] = None,
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "file", "action": "delete"},
            required={"record": record, "field": field},
            optional={"event": event, "repeat_instance": repeat_instance},
        ),
        response_type="empty",
    )
