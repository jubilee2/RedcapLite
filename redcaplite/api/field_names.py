from .schemas import get_empty_csv_columns
from .utils import APIRequest, optional_field


@optional_field('format', 'json')
@optional_field('field')
def get_field_names(data):
    new_data = {
        'content': 'exportFieldNames',
    }
    return APIRequest(new_data, data.get('format') or 'json', get_empty_csv_columns('get_field_names'))
