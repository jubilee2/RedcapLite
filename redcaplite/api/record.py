from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional, Sequence

from .utils import (
    APIRequest,
    ResponseType,
    build_payload,
    export_response_type,
)

RecordExportFormat = Literal["json", "csv", "xml", "odm"]
RecordImportFormat = Literal["json", "csv", "xml", "odm"]
RecordType = Literal["flat", "eav"]
ReturnContent = Literal["count", "ids", "auto_ids", "nothing"]


def _import_records_response_type(
    return_content: ReturnContent,
    background_flag: Optional[int],
) -> ResponseType:
    if background_flag == 1:
        return "background"
    if return_content == "count":
        return "count"
    if return_content in ("ids", "auto_ids"):
        return "ids"
    return "empty"


def export_records(
    format: RecordExportFormat = "csv",
    type: RecordType = "flat",
    records: Optional[Sequence[str | int]] = None,
    fields: Optional[Sequence[str]] = None,
    forms: Optional[Sequence[str]] = None,
    events: Optional[Sequence[str]] = None,
    rawOrLabel: Optional[Literal["raw", "label"]] = "raw",
    rawOrLabelHeaders: Optional[Literal["raw", "label"]] = None,
    exportCheckboxLabel: Optional[bool] = None,
    exportSurveyFields: Optional[bool] = None,
    exportDataAccessGroups: Optional[bool] = None,
    filterLogic: Optional[str] = None,
    dateRangeBegin: Optional[datetime | str] = None,
    dateRangeEnd: Optional[datetime | str] = None,
    csvDelimiter: Optional[str] = None,
    decimalCharacter: Optional[str] = None,
    exportBlankForGrayFormStatus: Optional[bool] = None,
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {
                "content": "record",
                "action": "export",
                "type": type,
                "format": format,
            },
            optional={
                "rawOrLabel": rawOrLabel,
                "rawOrLabelHeaders": rawOrLabelHeaders,
                "exportCheckboxLabel": exportCheckboxLabel,
                "exportSurveyFields": exportSurveyFields,
                "exportDataAccessGroups": exportDataAccessGroups,
                "filterLogic": filterLogic,
                "dateRangeBegin": dateRangeBegin,
                "dateRangeEnd": dateRangeEnd,
                "csvDelimiter": csvDelimiter,
                "decimalCharacter": decimalCharacter,
                "exportBlankForGrayFormStatus": exportBlankForGrayFormStatus,
            },
            indexed={
                "records": records,
                "fields": fields,
                "forms": forms,
                "events": events,
            },
        ),
        response_type=export_response_type(format),
    )


def import_records(
    data: Any,
    format: RecordImportFormat = "csv",
    type: RecordType = "flat",
    overwriteBehavior: Literal["normal", "overwrite"] = "normal",
    forceAutoNumber: bool = False,
    backgroundProcess: Optional[bool | Literal[0, 1]] = None,
    dateFormat: Optional[Literal["MDY", "DMY", "YMD"]] = None,
    csvDelimiter: Optional[str] = None,
    returnContent: ReturnContent = "ids",
) -> APIRequest:
    bg_flag: Optional[int] = None
    if backgroundProcess is not None:
        bg_flag = 1 if backgroundProcess else 0
    return APIRequest(
        payload=build_payload(
            {
                "content": "record",
                "action": "import",
                "type": type,
                "overwriteBehavior": overwriteBehavior,
                "forceAutoNumber": forceAutoNumber,
                "returnContent": returnContent,
            },
            optional={
                "backgroundProcess": bg_flag,
                "dateFormat": dateFormat,
                "csvDelimiter": csvDelimiter,
            },
            data=data,
            default_data_format=format,
            csv_delimiter=csvDelimiter,
        ),
        response_type=_import_records_response_type(returnContent, bg_flag),
    )


def delete_records(
    records: Sequence[str | int],
    arm: Optional[int | str] = None,
    instrument: Optional[str] = None,
    event: Optional[str] = None,
    repeat_instance: Optional[int] = None,
    delete_logging: Optional[int | str] = None,
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "record", "action": "delete", "format": "json"},
            optional={
                "arm": arm,
                "instrument": instrument,
                "event": event,
                "repeat_instance": repeat_instance,
                "delete_logging": delete_logging,
            },
            required_indexed={"records": records},
        ),
        response_type="count",
    )


def rename_record(
    record: str | int,
    new_record_name: str | int,
    arm: Optional[int | str] = None,
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "record", "action": "rename"},
            required={"record": record, "new_record_name": new_record_name},
            optional={"arm": arm},
        ),
        response_type="empty",
    )


def generate_next_record_name() -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "generateNextRecordName"}),
        response_type="text",
    )
