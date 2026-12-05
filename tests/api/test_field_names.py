from redcaplite.api import get_field_names


def test_get_field_names():
    req_with_field = get_field_names(field="test_value")
    assert req_with_field.payload == {
        "content": "exportFieldNames",
        "format": "json",
        "field": "test_value",
    }
    assert req_with_field.response_type == "json"

    req_all = get_field_names()
    assert req_all.payload == {"content": "exportFieldNames", "format": "json"}
    assert req_all.empty_columns == (
        "original_field_name",
        "choice_value",
        "export_field_name",
    )
