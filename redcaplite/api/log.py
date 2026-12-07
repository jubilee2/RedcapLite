from .schemas import get_empty_csv_columns
from .utils import APIRequest, optional_field


@optional_field('logtype')
@optional_field('user')
@optional_field('record')
@optional_field('dag')
@optional_field('beginTime')
@optional_field('endTime')
@optional_field('format', 'csv')
def get_logs(data):
    new_data = {
        'content': 'log'
    }
    return APIRequest(new_data, data.get('format') or 'csv', get_empty_csv_columns('get_logs'))
