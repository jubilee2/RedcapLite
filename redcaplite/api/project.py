from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Optional

from .utils import (
    APIRequest,
    ExportFormat,
    ImportFormat,
    build_payload,
    export_response_type,
    field_to_index,
)


def create_project(
    data: Any,
    odm: Optional[str] = None,
    format: ImportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "project"},
            optional={"odm": odm},
            data=data,
            default_data_format=format,
        ),
        response_type="text",
    )


def import_project_settings(
    data: Any,
    format: ImportFormat = "json",
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {"content": "project_settings"},
            data=data,
            default_data_format=format,
        ),
        response_type="count",
    )


def get_project(format: ExportFormat = "json") -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "project", "format": format}),
        response_type=export_response_type(format),
    )


@field_to_index("records")
@field_to_index("fields")
@field_to_index("events")
def get_project_xml(
    returnMetadataOnly: bool = False,
    records: Optional[Iterable[str | int]] = None,
    fields: Optional[Iterable[str]] = None,
    events: Optional[Iterable[str]] = None,
    exportSurveyFields: bool = False,
    exportDataAccessGroups: bool = False,
    filterLogic: Optional[str] = None,
    exportFiles: bool = False,
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {
                "content": "project_xml",
                "format": "xml",
                "returnMetadataOnly": returnMetadataOnly,
                "exportSurveyFields": exportSurveyFields,
                "exportDataAccessGroups": exportDataAccessGroups,
                "exportFiles": exportFiles,
            },
            optional={"filterLogic": filterLogic},
        ),
        response_type="text",
    )
