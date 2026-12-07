from .utils import APIRequest, json_data_formatter, optional_field


@optional_field('format', 'json')
def get_user_role_mappings(data):
    new_data = {
        'content': 'userRoleMapping',
    }
    return APIRequest(new_data, data.get('format') or 'json')


@json_data_formatter
def import_user_role_mappings(data):
    new_data = {
        'content': 'userRoleMapping',
        'action': 'import',
    }
    return APIRequest(new_data, 'count')
