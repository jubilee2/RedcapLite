from .schemas import get_empty_csv_columns
from .utils import APIRequest, optional_field, require_field


@require_field('record')
@require_field('instrument')
@optional_field('event')
@optional_field('repeat_instance')
def get_survey_link(data):
    new_data = {
        'content': 'surveyLink'
    }
    return APIRequest(new_data, 'text')


@require_field('instrument')
@optional_field('event')
@optional_field('format', 'csv')
def get_participant_list(data):
    new_data = {
        'content': 'participantList'
    }
    return APIRequest(new_data, data.get('format') or 'csv', get_empty_csv_columns('get_participant_list'))


@require_field('record')
def get_survey_queue_link(data):
    new_data = {
        'content': 'surveyQueueLink'
    }
    return APIRequest(new_data, 'text')


@require_field('record')
@require_field('instrument')
@optional_field('event')
@optional_field('repeat_instance')
def get_survey_return_code(data):
    new_data = {
        'content': 'surveyReturnCode'
    }
    return APIRequest(new_data, 'text')
