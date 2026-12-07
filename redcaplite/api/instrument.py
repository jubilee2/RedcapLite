from .schemas import get_empty_csv_columns
from .utils import APIRequest, optional_field


@optional_field('format', 'json')
def get_instruments(data):
    new_data = {
        'content': 'instrument',
    }
    return APIRequest(new_data, data.get('format') or 'json', get_empty_csv_columns('get_instruments'))
