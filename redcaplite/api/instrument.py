from .schemas import get_empty_csv_columns
from .utils import APIRequest, ExportFormat, optional_field


@optional_field('format', 'json')
def get_instruments(format: ExportFormat = 'json') -> APIRequest:
    new_data = {
        'content': 'instrument',
    }
    return APIRequest(new_data, empty_columns=get_empty_csv_columns('get_instruments'))
