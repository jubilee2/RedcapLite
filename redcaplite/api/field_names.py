from typing import Optional
from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, export_response_type, optional_field


@optional_field('format', 'json')
@optional_field('field')
def get_field_names(field: Optional[str] = None, format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'exportFieldNames',
    }
    return APIRequest(new_data, export_response_type(format), get_empty_csv_columns('get_field_names'))
