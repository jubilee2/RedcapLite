from .utils import APIRequest


def get_version(data=None):
    new_data = {
        'content': 'version'
    }
    return APIRequest(new_data, 'text')
