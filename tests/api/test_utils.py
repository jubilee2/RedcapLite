from datetime import date, datetime
import inspect
import pandas as pd
import pytest

from redcaplite.api.schemas import CSV_EMPTY_SCHEMAS, get_empty_csv_columns
from redcaplite.api.utils import (
    APIRequest,
    data_formatter,
    export_response_type,
    field_to_index,
    optional_field,
    require_field,
    serialize_data,
    serialize_value,
)


def test_serialize_value_and_data():
    assert serialize_value(True) == 'true'
    assert serialize_value(False) == 'false'
    assert serialize_value(datetime(2026, 5, 1, 14, 30, 5)) == '2026-05-01 14:30:05'
    assert serialize_value(date(2026, 5, 1)) == '2026-05-01'
    assert serialize_value(42) == 42

    df = pd.DataFrame([{'arm_num': 1, 'name': 'Arm 1'}])
    csv_text, fmt = serialize_data(df, default_format='json', csv_delimiter=';')
    assert fmt == 'csv'
    assert csv_text.replace('\r\n', '\n') == 'arm_num;name\n1;Arm 1\n'
    assert serialize_data([{'arm_num': 1}], default_format='csv') == ('[{"arm_num": 1}]', 'json')
    assert serialize_data({'a': 1}, default_format='csv') == ('{"a": 1}', 'json')
    assert serialize_data('a,b\n1,2\n', default_format='csv') == ('a,b\n1,2\n', 'csv')
    with pytest.raises(ValueError, match="must not be None"):
        serialize_data(None)


def test_upgraded_decorators_preserve_signature_and_types():
    @data_formatter
    @require_field('record')
    @optional_field('override')
    @field_to_index('records')
    @field_to_index('fields')
    def sample_endpoint(data, record, records=None, fields=None, override=None, format='csv') -> APIRequest:
        return APIRequest({'content': 'record'}, export_response_type(format))

    assert list(inspect.signature(sample_endpoint).parameters) == [
        'data', 'record', 'records', 'fields', 'override', 'format'
    ]
    req = sample_endpoint([{'a': 1}], '101', pd.Series([1, 2]), (f for f in ['id', 'age']), override=True)
    assert req.payload == {
        'content': 'record',
        'records[0]': '1',
        'records[1]': '2',
        'fields[0]': 'id',
        'fields[1]': 'age',
        'override': 'true',
        'record': '101',
        'data': '[{"a": 1}]',
        'format': 'json',
    }

    @field_to_index('arms')
    def plain_dict_endpoint(arms=None):
        return {'content': 'arm'}

    assert plain_dict_endpoint([1, 2]) == {'content': 'arm', 'arms[0]': '1', 'arms[1]': '2'}


def test_decorators_validation_errors():
    @field_to_index('arms', True)
    def req_arms(arms) -> APIRequest:
        return APIRequest({'content': 'arm'})

    @require_field('record')
    def req_record(record) -> APIRequest:
        return APIRequest({'content': 'file'})

    for bad_input in ('101', b'101', {'0': '101'}, 101):
        with pytest.raises(TypeError, match="must be an iterable"):
            req_arms(bad_input)
    with pytest.raises(ValueError, match="must not be empty"):
        req_arms([])
    with pytest.raises(ValueError, match="must not be None"):
        req_arms(None)
    with pytest.raises(ValueError, match="Required parameter 'record'"):
        req_record(None)
    with pytest.raises(ValueError, match="target parameter not found"):
        @field_to_index('missing')
        def _bad(arms=None):
            return {'content': 'arm'}


def test_export_response_type_and_schemas():
    assert export_response_type('json') == 'json'
    assert export_response_type('csv') == 'csv'
    assert export_response_type('xml') == 'text'
    assert get_empty_csv_columns('get_dags') == ('data_access_group_name', 'unique_group_name', 'data_access_group_id')
    assert get_empty_csv_columns('nonexistent') == ()
    assert get_empty_csv_columns('get_users') == ()
    assert get_empty_csv_columns('get_arms') == ()
    assert len(CSV_EMPTY_SCHEMAS) == 7
