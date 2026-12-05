from __future__ import annotations

from typing import Optional

from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, build_payload, export_response_type


def get_survey_link(
    record: str | int,
    instrument: str,
    event: Optional[str] = None,
    repeat_instance: Optional[int] = None,
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "surveyLink"},
            required={"record": record, "instrument": instrument},
            optional={"event": event, "repeat_instance": repeat_instance},
        ),
        response_type="text",
    )


def get_participant_list(
    instrument: str,
    event: Optional[str] = None,
    format: ExportFormat = "csv",
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "participantList", "format": format},
            required={"instrument": instrument},
            optional={"event": event},
        ),
        response_type=export_response_type(format),
        empty_columns=get_empty_csv_columns("get_participant_list"),
    )


def get_survey_queue_link(record: str | int) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "surveyQueueLink"},
            required={"record": record},
        ),
        response_type="text",
    )


def get_survey_return_code(
    record: str | int,
    instrument: str,
    event: Optional[str] = None,
    repeat_instance: Optional[int] = None,
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "surveyReturnCode"},
            required={"record": record, "instrument": instrument},
            optional={"event": event, "repeat_instance": repeat_instance},
        ),
        response_type="text",
    )
