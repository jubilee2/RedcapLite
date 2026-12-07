from .utils import APIRequest, json_data_formatter, field_to_index, optional_field


@optional_field('format', 'json')
@field_to_index('arms')
def get_arms(data):
    new_data = {
        'content': 'arm',
    }
    return APIRequest(new_data, data.get('format') or 'json')


@json_data_formatter
@optional_field('override')
def import_arms(data):
    new_data = {
        'content': 'arm',
        'action': 'import',
    }
    return APIRequest(new_data, 'count')


@field_to_index('arms', True)
def delete_arms(data):
    new_data = {
        'content': 'arm',
        'action': 'delete',
        'format': 'json'
    }
    return APIRequest(new_data, 'count')
