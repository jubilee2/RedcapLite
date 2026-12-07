from .utils import APIRequest, optional_field, require_field


@require_field('name')
@optional_field('folder_id')
@optional_field('dag_id')
@optional_field('role_id')
def create_folder_file_repository(data):
    new_data = {
        'content': 'fileRepository',
        'action': 'createFolder',
        'format': 'json'
    }
    return APIRequest(new_data, 'json')


@optional_field('format', 'json')
@optional_field('folder_id')
def list_file_repository(data):
    new_data = {
        'content': 'fileRepository',
        'action': 'list',
    }
    return APIRequest(new_data, data.get('format') or 'json')


@require_field('doc_id')
def export_file_repository(data):
    new_data = {
        'content': 'fileRepository',
        'action': 'export',
    }
    return APIRequest(new_data, 'bytes')


@optional_field('folder_id')
def import_file_repository(data):
    new_data = {
        'content': 'fileRepository',
        'action': 'import'
    }
    return APIRequest(new_data, 'empty')


@require_field('doc_id')
def delete_file_repository(data):
    new_data = {
        'content': 'fileRepository',
        'action': 'delete',
    }
    return APIRequest(new_data, 'empty')
