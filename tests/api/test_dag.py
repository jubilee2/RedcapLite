import json
from redcaplite.api import delete_dags, get_dags, import_dags, switch_dag


def test_get_dags():
    req = get_dags()
    assert req.payload == {"content": "dag", "format": "json"}
    assert req.response_type == "json"
    assert req.empty_columns == (
        "data_access_group_name",
        "unique_group_name",
        "data_access_group_id",
    )


def test_import_dags():
    records = [
        {
            "data_access_group_name": "test1",
            "unique_group_name": "test2",
            "data_access_group_id": 10001,
        },
        {
            "data_access_group_name": "test3",
            "unique_group_name": "test4",
            "data_access_group_id": 10003,
        },
    ]
    req = import_dags(records)
    assert req.payload == {
        "content": "dag",
        "action": "import",
        "format": "json",
        "data": json.dumps(records),
    }
    assert req.response_type == "count"


def test_delete_dags():
    req = delete_dags(["dag1", "dag2"])
    assert req.payload == {
        "content": "dag",
        "action": "delete",
        "format": "json",
        "dags[0]": "dag1",
        "dags[1]": "dag2",
    }
    assert req.response_type == "count"


def test_switch_dag():
    req = switch_dag("site_a")
    assert req.payload == {"content": "dag", "action": "switch", "dag": "site_a"}
    assert req.response_type == "empty"
