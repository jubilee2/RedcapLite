import pytest
from redcaplite.api import delete_file, get_file, import_file


def test_get_file_fields():
    req = get_file(record="123", field="file_field")
    assert req.payload == {
        "content": "file",
        "action": "export",
        "field": "file_field",
        "record": "123",
    }
    assert req.response_type == "bytes"

    req_opt = get_file(
        record="123",
        field="file_field",
        event="event_name",
        repeat_instance=1,
    )
    assert req_opt.payload == {
        "content": "file",
        "action": "export",
        "record": "123",
        "field": "file_field",
        "event": "event_name",
        "repeat_instance": 1,
    }


def test_import_file_fields():
    req = import_file(record="123", field="file_field")
    assert req.payload == {
        "content": "file",
        "action": "import",
        "record": "123",
        "field": "file_field",
    }
    assert req.response_type == "empty"


def test_delete_file_fields():
    req = delete_file(
        record="123",
        field="file_field",
        event="event_name",
        repeat_instance=1,
    )
    assert req.payload == {
        "content": "file",
        "action": "delete",
        "record": "123",
        "field": "file_field",
        "event": "event_name",
        "repeat_instance": 1,
    }
    assert "format" not in req.payload
    assert req.response_type == "empty"


def test_file_none_required_raises():
    with pytest.raises(ValueError):
        get_file(record=None, field="file_field")  # type: ignore[arg-type]
