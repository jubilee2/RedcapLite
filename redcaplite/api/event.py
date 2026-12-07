from .utils import APIRequest, json_data_formatter, field_to_index, optional_field


@optional_field('format', 'json')
@field_to_index('arms')
def get_events(data):
    new_data = {
        'content': 'event',
    }
    return APIRequest(new_data, data.get('format') or 'json')


@json_data_formatter
@optional_field('override')
def import_events(data):
    new_data = {
        'content': 'event',
        'action': 'import',
    }
    return APIRequest(new_data, 'count')


@field_to_index('events', True)
def delete_events(data):
    new_data = {
        'content': 'event',
        'action': 'delete',
        'format': 'json'
    }
    return APIRequest(new_data, 'count')
