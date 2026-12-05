from datetime import date, datetime
import pandas as pd
import pytest

from redcaplite.api.schemas import CSV_EMPTY_SCHEMAS, get_empty_csv_columns
from redcaplite.api.utils import (
    APIRequest,
    build_payload,
    export_response_type,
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


def test_build_payload_rejects_string_for_sequence_fields():
    with pytest.raises(TypeError, match="must be a sequence"):
        build_payload({"content": "record"}, indexed={"records": "101"})

    with pytest.raises(TypeError, match="must be a sequence"):
        build_payload({"content": "record"}, required_indexed={"records": "101"})


def test_build_payload_rejects_empty_required_indexed():
    with pytest.raises(ValueError, match="must not be empty"):
        build_payload({"content": "arm"}, required_indexed={"arms": []})

    with pytest.raises(ValueError, match="must not be None"):
        build_payload({"content": "arm"}, required_indexed={"arms": None})  # type: ignore[dict-item]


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
