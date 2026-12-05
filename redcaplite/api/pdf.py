from __future__ import annotations

from typing import Optional

from .utils import APIRequest, build_payload


def export_pdf(
    record: Optional[str | int] = None,
    event: Optional[str] = None,
    instrument: Optional[str] = None,
    repeat_instance: Optional[int] = None,
    allRecords: Optional[bool] = None,
    compactDisplay: Optional[bool] = None,
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "pdf"},
            optional={
                "record": record,
                "event": event,
                "instrument": instrument,
                "repeat_instance": repeat_instance,
                "allRecords": allRecords,
                "compactDisplay": compactDisplay,
            },
        ),
        response_type="bytes",
    )
