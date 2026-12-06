from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, export_response_type, optional_field


@optional_field('format', 'json')
def get_instruments(format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'instrument',
    }
    return APIRequest(new_data, export_response_type(format), get_empty_csv_columns('get_instruments'))
