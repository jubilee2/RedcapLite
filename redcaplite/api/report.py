from __future__ import annotations

from typing import Literal, Optional

from .utils import APIRequest, ExportFormat, build_payload, export_response_type


def get_report(
    report_id: int | str,
    format: ExportFormat = "csv",
    rawOrLabel: Literal["raw", "label"] = "raw",
    rawOrLabelHeaders: Literal["raw", "label"] = "raw",
    exportCheckboxLabel: bool = False,
    csvDelimiter: str = ",",
    decimalCharacter: Optional[str] = None,
) -> APIRequest:
    return APIRequest(
        payload=build_payload(
            {
                "content": "report",
                "format": format,
                "rawOrLabel": rawOrLabel,
                "rawOrLabelHeaders": rawOrLabelHeaders,
                "exportCheckboxLabel": exportCheckboxLabel,
                "csvDelimiter": csvDelimiter,
            },
            required={"report_id": report_id},
            optional={"decimalCharacter": decimalCharacter},
        ),
        response_type=export_response_type(format),
    )
