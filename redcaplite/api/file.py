from .utils import APIRequest, optional_field, require_field


@require_field('record')
@require_field('field')
@optional_field('event')
@optional_field('repeat_instance')
def get_file(data):
    new_data = {
        'content': 'file',
        'action': 'export',
    }
    return APIRequest(new_data, 'bytes')


@require_field('record')
@require_field('field')
@optional_field('event')
@optional_field('repeat_instance')
def import_file(data):
    new_data = {
        'content': 'file',
        'action': 'import',
    }
    return APIRequest(new_data, 'empty')


@require_field('record')
@require_field('field')
@optional_field('event')
@optional_field('repeat_instance')
def delete_file(data):
    new_data = {
        'content': 'file',
        'action': 'delete',
    }
    return APIRequest(new_data, 'empty')
