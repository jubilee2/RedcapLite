from datetime import date, datetime
import inspect
import pandas as pd
import pytest

from redcaplite.api.schemas import CSV_EMPTY_SCHEMAS, get_empty_csv_columns
from redcaplite.api.utils import (
    APIRequest,
    build_payload,
    export_response_type,
    field_to_index,
    serialize_data,
    serialize_value,
)


def test_serialize_value_conversions():
    assert serialize_value(True) == "true"
    assert serialize_value(False) == "false"
    assert serialize_value(datetime(2026, 5, 1, 14, 30, 5)) == "2026-05-01 14:30:05"
    assert serialize_value(date(2026, 5, 1)) == "2026-05-01"
    assert serialize_value(42) == 42
    assert serialize_value("raw") == "raw"


def test_serialize_data_dataframe_dict_list_and_str():
    df = pd.DataFrame([{"arm_num": 1, "name": "Arm 1"}])
    csv_text, fmt = serialize_data(df, default_format="json")
    assert fmt == "csv"
    assert csv_text.replace("\r\n", "\n") == "arm_num,name\n1,Arm 1\n"

    semicolon_csv, fmt = serialize_data(df, default_format="csv", csv_delimiter=";")
    assert fmt == "csv"
    assert semicolon_csv.replace("\r\n", "\n") == "arm_num;name\n1;Arm 1\n"

    json_list, fmt = serialize_data([{"arm_num": 1}], default_format="csv")
    assert fmt == "json"
    assert json_list == '[{"arm_num": 1}]'

    json_dict, fmt = serialize_data({"project_title": "Study"}, default_format="csv")
    assert fmt == "json"
    assert json_dict == '{"project_title": "Study"}'

    raw_csv, fmt = serialize_data("a,b\n1,2\n", default_format="csv")
    assert fmt == "csv"
    assert raw_csv == "a,b\n1,2\n"

    with pytest.raises(ValueError, match="must not be None"):
        serialize_data(None)


def test_field_to_index_preserves_signature_and_supports_stacked_iterables():
    @field_to_index("records")
    @field_to_index("fields")
    def sample_export(records=None, fields=None, format="csv") -> APIRequest:
        return APIRequest(
            payload={"content": "record", "format": format},
            response_type="csv",
        )

    sig = inspect.signature(sample_export)
    assert list(sig.parameters.keys()) == ["records", "fields", "format"]

    # Positional, keyword, pd.Series, and generator inputs
    series_records = pd.Series([101, 102])
    gen_fields = (f for f in ["record_id", "age"])
    req = sample_export(series_records, fields=gen_fields)
    assert req.payload == {
        "content": "record",
        "format": "csv",
        "records[0]": "101",
        "records[1]": "102",
        "fields[0]": "record_id",
        "fields[1]": "age",
    }
    assert req.response_type == "csv"

    # Optional None and empty list omit indexed keys cleanly
    assert sample_export().payload == {"content": "record", "format": "csv"}
    assert sample_export(records=[]).payload == {"content": "record", "format": "csv"}


def test_field_to_index_supports_plain_dict_return():
    @field_to_index("arms")
    def legacy_builder(arms=None):
        return {"content": "arm"}

    assert legacy_builder([1, 2]) == {
        "content": "arm",
        "arms[0]": "1",
        "arms[1]": "2",
    }


def test_field_to_index_rejects_invalid_types_and_missing_required():
    @field_to_index("records")
    def optional_records(records=None) -> APIRequest:
        return APIRequest(payload={"content": "record"})

    @field_to_index("arms", required=True)
    def required_arms(arms) -> APIRequest:
        return APIRequest(payload={"content": "arm", "action": "delete"})

    for bad_input in ("101", b"101", {"0": "101"}, 101):
        with pytest.raises(TypeError, match="must be an iterable of items"):
            optional_records(bad_input)
        with pytest.raises(TypeError, match="must be an iterable of items"):
            required_arms(bad_input)

    with pytest.raises(ValueError, match="must not be empty"):
        required_arms([])

    with pytest.raises(ValueError, match="must not be None"):
        required_arms(None)


def test_field_to_index_invalid_parameter_raises_at_decoration_time():
    with pytest.raises(ValueError, match="target parameter not found"):

        @field_to_index("nonexistent")
        def bad_endpoint(arms=None) -> APIRequest:
            return APIRequest(payload={"content": "arm"})


def test_build_payload_required_none_raises():
    with pytest.raises(ValueError, match="Required parameter 'record'"):
        build_payload({"content": "file"}, required={"record": None})


def test_export_response_type():
    assert export_response_type("json") == "json"
    assert export_response_type("csv") == "csv"
    assert export_response_type("xml") == "text"
    assert export_response_type("odm") == "text"


def test_csv_empty_schemas_registry():
    assert get_empty_csv_columns("get_arms") == ("arm_num", "name")
    assert "field_name" in get_empty_csv_columns("get_metadata")
    assert "username" in get_empty_csv_columns("get_users")
    assert get_empty_csv_columns("nonexistent") == ()
    assert isinstance(APIRequest(payload={"content": "version"}), APIRequest)
    assert len(CSV_EMPTY_SCHEMAS) >= 15
