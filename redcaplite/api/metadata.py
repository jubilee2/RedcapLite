from .schemas import get_empty_csv_columns
from .utils import APIRequest, data_formatter, field_to_index, optional_field


@optional_field('format', 'csv')
@field_to_index('fields')
@field_to_index('forms')
def get_metadata(data):
    new_data = {
        'content': 'metadata',
    }
    return APIRequest(new_data, data.get('format') or 'csv', get_empty_csv_columns('get_metadata'))


@data_formatter
def import_metadata(data):
    new_data = {
        'content': 'metadata',
    }
    return APIRequest(new_data, 'count')
