from typing import Optional
from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, optional_field


@optional_field('format', 'json')
@optional_field('field')
def get_field_names(field: Optional[str] = None, format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'exportFieldNames',
    }
    return APIRequest(new_data, empty_columns=get_empty_csv_columns('get_field_names'))
