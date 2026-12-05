import json
from redcaplite.api import get_user_dag_mappings, import_user_dag_mappings


def test_get_user_dag_mappings():
    req = get_user_dag_mappings()
    assert req.payload == {"content": "userDagMapping", "format": "json"}
    assert req.response_type == "json"
    assert req.empty_columns == ("username", "redcap_data_access_group")


def test_import_user_dag_mappings():
    records = [
        {"username": "foo1", "redcap_data_access_group": "ca_site"},
        {"username": "bar2", "redcap_data_access_group": ""},
    ]
    req = import_user_dag_mappings(records)
    assert req.payload == {
        "content": "userDagMapping",
        "action": "import",
        "format": "json",
        "data": json.dumps(records),
    }
    assert req.response_type == "count"
