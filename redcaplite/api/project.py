from .utils import APIRequest, json_data_formatter, field_to_index, optional_field


@json_data_formatter
@optional_field('odm')
def create_project(data):
    new_data = {
        'content': 'project',
    }
    return APIRequest(new_data, 'text')


@json_data_formatter
def import_project_settings(data):
    new_data = {
        'content': 'project_settings',
    }
    return APIRequest(new_data, 'count')


@optional_field('format', 'json')
def get_project(data):
    new_data = {
        'content': 'project',
    }
    return APIRequest(new_data, data.get('format') or 'json')


@optional_field('returnMetadataOnly')
@field_to_index('records')
@field_to_index('fields')
@field_to_index('events')
@optional_field('exportSurveyFields')
@optional_field('exportDataAccessGroups')
@optional_field('filterLogic')
@optional_field('exportFiles')
def get_project_xml(data):
    new_data = {
        'content': 'project_xml',
        'format': 'xml',
    }
    return APIRequest(new_data, 'text')
