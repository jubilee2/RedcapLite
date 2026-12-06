from .utils import APIRequest


def get_version() -> APIRequest:
    new_data = {
        'content': 'version'
    }
    return APIRequest(new_data, 'text')
