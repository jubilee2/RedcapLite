from .utils import APIRequest, data_formatter, field_to_index, optional_field


@optional_field('format', 'json')
def get_users(data):
    new_data = {
        'content': 'user',
    }
    return APIRequest(new_data, data.get('format') or 'json')


@data_formatter
def import_users(data):
    new_data = {
        'content': 'user',
    }
    return APIRequest(new_data, 'count')


@field_to_index('users', True)
def delete_users(data):
    new_data = {
        'content': 'user',
        'action': 'delete',
        'format': 'json'
    }
    return APIRequest(new_data, 'count')
