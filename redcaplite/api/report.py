from __future__ import annotations

from typing import Literal, Optional
from .utils import APIRequest, ExportFormat, export_response_type, optional_field, require_field


@optional_field('format', 'csv')
@require_field('report_id')
@optional_field('csvDelimiter', ',')
@optional_field('rawOrLabel', 'raw')
@optional_field('rawOrLabelHeaders', 'raw')
@optional_field('exportCheckboxLabel', 'false')
@optional_field('decimalCharacter')
def get_report(
    report_id: int | str,
    format: ExportFormat = 'csv',
    rawOrLabel: Literal['raw', 'label'] = 'raw',
    rawOrLabelHeaders: Literal['raw', 'label'] = 'raw',
    exportCheckboxLabel: bool = False,
    csvDelimiter: str = ',',
    decimalCharacter: Optional[str] = None,
) -> APIRequest:
    new_data = {
        'content': 'report',
    }
    return APIRequest(new_data, export_response_type(format))
