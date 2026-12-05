import json
import pandas as pd

from redcaplite.api import delete_arms, get_arms, import_arms


def test_get_arms():
    req = get_arms()
    assert req.payload == {"content": "arm", "format": "json"}
    assert req.response_type == "json"
    assert req.empty_columns == ("arm_num", "name")

    csv_req = get_arms(arms=[1, 2], format="csv")
    assert csv_req.payload == {
        "content": "arm",
        "format": "csv",
        "arms[0]": "1",
        "arms[1]": "2",
    }
    assert csv_req.response_type == "csv"


def test_import_arms():
    records = [{"arm_num": 1, "name": "Arm 1"}, {"arm_num": 2, "name": "Arm 2"}]
    req = import_arms(records, override=1)
    assert req.payload == {
        "content": "arm",
        "action": "import",
        "override": 1,
        "format": "json",
        "data": json.dumps(records),
    }
    assert req.response_type == "count"

    df = pd.DataFrame(records)
    df_req = import_arms(df)
    assert df_req.payload["format"] == "csv"
    assert df_req.response_type == "count"


def test_delete_arms():
    req = delete_arms([1, 2, 3])
    assert req.payload == {
        "content": "arm",
        "action": "delete",
        "format": "json",
        "arms[0]": "1",
        "arms[1]": "2",
        "arms[2]": "3",
    }
    assert req.response_type == "count"
