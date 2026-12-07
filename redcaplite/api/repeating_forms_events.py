from .utils import APIRequest, json_data_formatter, optional_field


@optional_field('format', 'json')
def get_repeating_forms_events(data):
    new_data = {
        'content': 'repeatingFormsEvents',
    }
    return APIRequest(new_data, data.get('format') or 'json')


@json_data_formatter
def import_repeating_forms_events(data):
    new_data = {
        'content': 'repeatingFormsEvents',
    }
    return APIRequest(new_data, 'count')
