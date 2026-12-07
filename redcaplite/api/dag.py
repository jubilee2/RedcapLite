from .schemas import get_empty_csv_columns
from .utils import APIRequest, json_data_formatter, field_to_index, optional_field, require_field


@optional_field('format', 'json')
def get_dags(data):
    new_data = {
        'content': 'dag',
    }
    return APIRequest(new_data, data.get('format') or 'json', get_empty_csv_columns('get_dags'))


@json_data_formatter
def import_dags(data):
    new_data = {
        'content': 'dag',
        'action': 'import',
    }
    return APIRequest(new_data, 'count')


@field_to_index('dags', True)
def delete_dags(data):
    new_data = {
        'content': 'dag',
        'action': 'delete',
        'format': 'json'
    }
    return APIRequest(new_data, 'count')


@require_field('dag')
def switch_dag(data):
    new_data = {
        'content': 'dag',
        'action': 'switch',
    }
    return APIRequest(new_data, 'empty')
