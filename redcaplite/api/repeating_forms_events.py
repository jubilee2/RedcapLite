from .utils import APIRequest, data_formatter, optional_field


@optional_field('format', 'json')
def get_repeating_forms_events(data):
    new_data = {
        'content': 'repeatingFormsEvents',
    }
    return APIRequest(new_data, data.get('format') or 'json')


@data_formatter
def import_repeating_forms_events(data):
    new_data = {
        'content': 'repeatingFormsEvents',
    }
    return APIRequest(new_data, 'count')
