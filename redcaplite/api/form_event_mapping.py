from .utils import APIRequest, data_formatter, field_to_index, optional_field


@optional_field('format', 'json')
@field_to_index('arms')
def get_form_event_mappings(data):
    new_data = {
        'content': 'formEventMapping',
    }
    return APIRequest(new_data, data.get('format') or 'json')


@data_formatter
def import_form_event_mappings(data):
    new_data = {
        'content': 'formEventMapping',
        'action': 'import',
    }
    return APIRequest(new_data, 'count')
