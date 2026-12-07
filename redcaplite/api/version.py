from .utils import APIRequest


def get_version(data):
    new_data = {
        'content': 'version'
    }
    return APIRequest(new_data, 'text')
