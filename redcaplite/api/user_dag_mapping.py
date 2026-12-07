from .schemas import get_empty_csv_columns
from .utils import APIRequest, json_data_formatter, optional_field


@optional_field('format', 'json')
def get_user_dag_mappings(data):
    new_data = {
        'content': 'userDagMapping',
    }
    return APIRequest(new_data, data.get('format') or 'json', get_empty_csv_columns('get_user_dag_mappings'))


@json_data_formatter
def import_user_dag_mappings(data):
    new_data = {
        'content': 'userDagMapping',
        'action': 'import',
    }
    return APIRequest(new_data, 'count')
