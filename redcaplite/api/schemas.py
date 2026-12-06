from typing import Dict, Tuple

CSV_EMPTY_SCHEMAS: Dict[str, Tuple[str, ...]] = {
    'get_arms': ('arm_num', 'name'),
    'get_dags': ('data_access_group_name', 'unique_group_name', 'data_access_group_id'),
    'get_user_dag_mappings': ('username', 'redcap_data_access_group'),
    'get_events': (
        'event_name', 'arm_num', 'day_offset', 'offset_min', 'offset_max',
        'unique_event_name', 'custom_event_label', 'event_id',
    ),
    'get_field_names': ('original_field_name', 'choice_value', 'export_field_name'),
    'list_file_repository': ('folder_id', 'doc_id', 'name'),
    'get_instruments': ('instrument_name', 'instrument_label'),
    'get_form_event_mappings': ('arm_num', 'unique_event_name', 'form'),
    'get_logs': ('timestamp', 'username', 'action', 'details', 'record'),
    'get_metadata': (
        'field_name', 'form_name', 'section_header', 'field_type', 'field_label',
        'select_choices_or_calculations', 'field_note', 'text_validation_type_or_show_slider_number',
        'text_validation_min', 'text_validation_max', 'identifier', 'branching_logic',
        'required_field', 'custom_alignment', 'question_number', 'matrix_group_name',
        'matrix_ranking', 'field_annotation',
    ),
    'get_repeating_forms_events': ('event_name', 'form_name', 'custom_form_label'),
    'get_participant_list': (
        'email', 'email_occurrence', 'identifier', 'record', 'invitation_sent_status',
        'invitation_send_time', 'response_status', 'survey_access_code', 'survey_link',
    ),
    'get_users': (
        'username', 'email', 'firstname', 'lastname', 'expiration', 'data_access_group',
        'data_access_group_id', 'design', 'alerts', 'user_rights', 'data_access_groups',
        'reports', 'stats_and_charts', 'manage_survey_participants', 'calendar',
        'data_import_tool', 'data_comparison_tool', 'logging', 'email_logging',
        'file_repository', 'data_quality_create', 'data_quality_execute', 'api_export',
        'api_import', 'mobile_app', 'mobile_app_download_data', 'record_create',
        'record_rename', 'record_delete', 'lock_records_all_forms', 'lock_records',
        'lock_records_customization', 'forms', 'forms_export',
    ),
    'get_user_roles': (
        'unique_role_name', 'role_label', 'design', 'alerts', 'user_rights',
        'data_access_groups', 'reports', 'stats_and_charts', 'manage_survey_participants',
        'calendar', 'data_import_tool', 'data_comparison_tool', 'logging', 'email_logging',
        'file_repository', 'data_quality_create', 'data_quality_execute', 'api_export',
        'api_import', 'mobile_app', 'mobile_app_download_data', 'record_create',
        'record_rename', 'record_delete', 'lock_records_customization', 'lock_records',
        'lock_records_all_forms', 'forms', 'forms_export',
    ),
    'get_user_role_mappings': ('username', 'unique_role_name'),
}


def get_empty_csv_columns(endpoint_name: str) -> Tuple[str, ...]:
    return CSV_EMPTY_SCHEMAS.get(endpoint_name, ())
