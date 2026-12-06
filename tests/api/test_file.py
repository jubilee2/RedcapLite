import pytest
from redcaplite.api import get_file, import_file, delete_file


def test_get_file_required_fields():
    result = get_file(record='123', field='file_field')
    assert result.payload == {'content': 'file', 'action': 'export',
                              'field': 'file_field', 'record': '123'}
    assert result.response_type == 'bytes'


def test_get_file_optional_fields():
    result = get_file(record='123', field='file_field',
                      event='event_name', repeat_instance=1)
    assert result.payload == {'content': 'file', 'action': 'export', 'record': '123',
                              'field': 'file_field', 'event': 'event_name', 'repeat_instance': 1}


def test_get_file_missing_required_field():
    with pytest.raises((TypeError, ValueError)):
        get_file(field='file_field')  # type: ignore[call-arg]


def test_import_file_required_fields():
    result = import_file(record='123', field='file_field')
    assert result.payload == {'content': 'file', 'action': 'import',
                              'record': '123', 'field': 'file_field'}
    assert result.response_type == 'empty'


def test_import_file_optional_fields():
    result = import_file(record='123', field='file_field',
                         event='event_name', repeat_instance=1)
    assert result.payload == {'content': 'file', 'action': 'import', 'record': '123',
                              'field': 'file_field', 'event': 'event_name', 'repeat_instance': 1}


def test_import_file_missing_required_field():
    with pytest.raises((TypeError, ValueError)):
        import_file(field='file_field')  # type: ignore[call-arg]


def test_delete_file_required_fields():
    result = delete_file(record='123', field='file_field')
    assert result.payload == {'content': 'file', 'action': 'delete',
                              'record': '123', 'field': 'file_field'}
    assert result.response_type == 'empty'


def test_delete_file_optional_fields():
    result = delete_file(record='123', field='file_field',
                         event='event_name', repeat_instance=1)
    assert result.payload == {'content': 'file', 'action': 'delete',
                              'record': '123', 'field': 'file_field', 'event': 'event_name', 'repeat_instance': 1}


def test_delete_file_missing_required_field():
    with pytest.raises((TypeError, ValueError)):
        delete_file(field='file_field')  # type: ignore[call-arg]


def test_file_none_required_raises():
    with pytest.raises(ValueError, match="Required parameter"):
        get_file(record=None, field='file_field')  # type: ignore[arg-type]
