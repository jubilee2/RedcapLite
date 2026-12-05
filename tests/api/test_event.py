import json
from redcaplite.api import delete_events, get_events, import_events


def test_get_events():
    req = get_events(arms=[1, 2, 3])
    assert req.payload == {
        "content": "event",
        "format": "json",
        "arms[0]": "1",
        "arms[1]": "2",
        "arms[2]": "3",
    }
    assert req.response_type == "json"


def test_import_events():
    records = [
        {
            "event_name": "Event 1",
            "arm_num": 1,
            "day_offset": 1,
            "offset_min": 0,
            "offset_max": 0,
            "unique_event_name": "event_1_arm_1",
            "custom_event_label": None,
            "event_id": 304804,
        },
    ]
    req = import_events(records, override=0)
    assert req.payload == {
        "content": "event",
        "action": "import",
        "override": 0,
        "format": "json",
        "data": json.dumps(records),
    }
    assert req.response_type == "count"


def test_delete_events():
    req = delete_events(["event1", "event2"])
    assert req.payload == {
        "content": "event",
        "action": "delete",
        "format": "json",
        "events[0]": "event1",
        "events[1]": "event2",
    }
    assert req.response_type == "count"
