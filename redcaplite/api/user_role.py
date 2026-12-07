from .utils import APIRequest, json_data_formatter, field_to_index, optional_field


@optional_field('format', 'json')
def get_user_roles(data):
    new_data = {
        'content': 'userRole',
    }
    return APIRequest(new_data, data.get('format') or 'json')


@json_data_formatter
def import_user_roles(data):
    new_data = {
        'content': 'userRole',
    }
    return APIRequest(new_data, 'count')


@field_to_index('roles', True)
def delete_user_roles(data):
    new_data = {
        'content': 'userRole',
        'action': 'delete',
        'format': 'json'
    }
    return APIRequest(new_data, 'count')
