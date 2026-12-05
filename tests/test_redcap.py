from datetime import datetime
import json
from pathlib import Path
from unittest.mock import Mock, mock_open, patch

import numpy as np
import pandas as pd
from pandas.testing import assert_frame_equal
import pytest

from redcaplite import APIException, RedcapClient


@pytest.fixture
def mock_session():
    return Mock()


@pytest.fixture
def client(mock_session):
    return RedcapClient("https://example.com", "token", session=mock_session)


def make_response(
    status_code: int = 200,
    return_text: str = '{"foo": "bar"}',
    content: bytes | None = None,
    headers: dict | None = None,
):
    mock_resp = Mock()
    mock_resp.status_code = status_code
    mock_resp.text = return_text
    mock_resp.content = content if content is not None else return_text.encode("utf-8")
    mock_resp.headers = headers or {}
    try:
        mock_resp.json.return_value = json.loads(return_text)
    except json.JSONDecodeError as exc:
        mock_resp.json.side_effect = exc
    return mock_resp


def assert_client_call(
    client: RedcapClient,
    mock_session: Mock,
    method: str,
    *,
    method_kwargs: dict | None = None,
    mock_response=None,
    expected_result=...,
    expected_df: pd.DataFrame | None = None,
    expected_data: dict | None = None,
    expected_files=...,
):
    mock_session.reset_mock()
    mock_session.post.return_value = (
        mock_response if mock_response is not None else make_response()
    )
    result = getattr(client, method)(**(method_kwargs or {}))

    if expected_df is not None:
        assert_frame_equal(result, expected_df)
    elif expected_result is not ...:
        assert result == expected_result

    call_kwargs = mock_session.post.call_args.kwargs
    assert mock_session.post.call_args.args == ("https://example.com",)
    if expected_data is not None:
        assert call_kwargs["data"] == expected_data
    if expected_files is not ...:
        assert call_kwargs.get("files") == expected_files
    else:
        assert "files" not in call_kwargs

    return result


def test_top_level_exports_and_init(client):
    assert client.url == "https://example.com"
    assert client.token == "token"
    assert issubclass(APIException, Exception)


# ------------------------------------------------------------------
# Arms
# ------------------------------------------------------------------
def test_arms_endpoints(client, mock_session):
    assert_client_call(
        client,
        mock_session,
        "get_arms",
        expected_result={"foo": "bar"},
        expected_data={
            "content": "arm",
            "format": "json",
            "returnFormat": "json",
            "token": "token",
        },
    )

    # Empty CSV returns zero-row DataFrame with arm schema columns
    assert_client_call(
        client,
        mock_session,
        "get_arms",
        method_kwargs={"format": "csv"},
        mock_response=make_response(return_text=""),
        expected_df=pd.DataFrame(columns=["arm_num", "name"]),
        expected_data={
            "content": "arm",
            "format": "csv",
            "returnFormat": "json",
            "token": "token",
        },
    )

    # Import via list[dict] -> int
    assert_client_call(
        client,
        mock_session,
        "import_arms",
        method_kwargs={"data": [{"arm_num": 1, "name": "Arm 1"}]},
        mock_response=make_response(return_text="1"),
        expected_result=1,
        expected_data={
            "content": "arm",
            "action": "import",
            "format": "json",
            "data": '[{"arm_num": 1, "name": "Arm 1"}]',
            "returnFormat": "json",
            "token": "token",
        },
    )

    # Import via DataFrame -> ALSO int (consistent!)
    df_arms = pd.DataFrame([{"arm_num": 1, "name": "Arm 1"}])
    res = assert_client_call(
        client,
        mock_session,
        "import_arms",
        method_kwargs={"data": df_arms},
        mock_response=make_response(return_text="1"),
        expected_result=1,
    )
    assert isinstance(res, int)

    assert_client_call(
        client,
        mock_session,
        "delete_arms",
        method_kwargs={"arms": [2, 3]},
        mock_response=make_response(return_text="2"),
        expected_result=2,
        expected_data={
            "content": "arm",
            "action": "delete",
            "format": "json",
            "arms[0]": "2",
            "arms[1]": "3",
            "returnFormat": "json",
            "token": "token",
        },
    )


# ------------------------------------------------------------------
# DAGs & User-DAG Mappings
# ------------------------------------------------------------------
def test_dags_and_user_dag_mappings(client, mock_session):
    assert_client_call(
        client,
        mock_session,
        "get_dags",
        expected_result={"foo": "bar"},
        expected_data={
            "content": "dag",
            "format": "json",
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "import_dags",
        method_kwargs={"data": [{"dag": "1"}]},
        mock_response=make_response(return_text="1"),
        expected_result=1,
        expected_data={
            "content": "dag",
            "action": "import",
            "format": "json",
            "data": '[{"dag": "1"}]',
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "delete_dags",
        method_kwargs={"dags": ["dag1", "dag2"]},
        mock_response=make_response(return_text="2"),
        expected_result=2,
        expected_data={
            "content": "dag",
            "action": "delete",
            "format": "json",
            "dags[0]": "dag1",
            "dags[1]": "dag2",
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "switch_dag",
        method_kwargs={"dag": "site_a"},
        mock_response=make_response(return_text="1"),
        expected_result=None,
        expected_data={
            "content": "dag",
            "action": "switch",
            "dag": "site_a",
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "get_user_dag_mappings",
        expected_result={"foo": "bar"},
        expected_data={
            "content": "userDagMapping",
            "format": "json",
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "import_user_dag_mappings",
        method_kwargs={"data": [{"username": "foo", "redcap_data_access_group": ""}]},
        mock_response=make_response(return_text="1"),
        expected_result=1,
        expected_data={
            "content": "userDagMapping",
            "action": "import",
            "format": "json",
            "data": '[{"username": "foo", "redcap_data_access_group": ""}]',
            "returnFormat": "json",
            "token": "token",
        },
    )


# ------------------------------------------------------------------
# Events & Field Names
# ------------------------------------------------------------------
def test_events_and_field_names(client, mock_session):
    assert_client_call(
        client,
        mock_session,
        "get_events",
        expected_result={"foo": "bar"},
        expected_data={
            "content": "event",
            "format": "json",
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "import_events",
        method_kwargs={"data": [{"event": "1"}]},
        mock_response=make_response(return_text="1"),
        expected_result=1,
        expected_data={
            "content": "event",
            "action": "import",
            "format": "json",
            "data": '[{"event": "1"}]',
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "delete_events",
        method_kwargs={"events": ["ev1", "ev2"]},
        mock_response=make_response(return_text="2"),
        expected_result=2,
        expected_data={
            "content": "event",
            "action": "delete",
            "format": "json",
            "events[0]": "ev1",
            "events[1]": "ev2",
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "get_field_names",
        expected_result={"foo": "bar"},
        expected_data={
            "content": "exportFieldNames",
            "format": "json",
            "returnFormat": "json",
            "token": "token",
        },
    )


# ------------------------------------------------------------------
# Files, File Repository & PDF (bytes in memory + optional output_file)
# ------------------------------------------------------------------
def test_file_and_pdf_downloads_do_not_pollute_disk_by_default(
    client, mock_session, tmp_path: Path, monkeypatch
):
    monkeypatch.chdir(tmp_path)

    # get_file without output_file -> returns bytes, writes NO file to cwd
    data = assert_client_call(
        client,
        mock_session,
        "get_file",
        method_kwargs={"record": "2", "field": "pdf"},
        mock_response=make_response(
            content=b"Hello, world!",
            headers={"content-type": 'application/pdf; name="doc.pdf"'},
        ),
        expected_result=b"Hello, world!",
        expected_data={
            "content": "file",
            "action": "export",
            "record": "2",
            "field": "pdf",
            "returnFormat": "json",
            "token": "token",
        },
    )
    assert data == b"Hello, world!"
    assert list(tmp_path.iterdir()) == []

    # get_file with output_file pointing to directory -> writes header filename
    out_dir = tmp_path / "saved"
    out_dir.mkdir()
    data2 = assert_client_call(
        client,
        mock_session,
        "get_file",
        method_kwargs={"record": "2", "field": "pdf", "output_file": out_dir},
        mock_response=make_response(
            content=b"PDF bytes",
            headers={"content-type": 'application/pdf; name="consent.pdf"'},
        ),
        expected_result=b"PDF bytes",
    )
    assert data2 == b"PDF bytes"
    assert (out_dir / "consent.pdf").read_bytes() == b"PDF bytes"

    # export_pdf with explicit file path
    pdf_path = tmp_path / "instrument.pdf"
    assert_client_call(
        client,
        mock_session,
        "export_pdf",
        method_kwargs={"allRecords": True, "output_file": pdf_path},
        mock_response=make_response(content=b"%PDF-1.7"),
        expected_result=b"%PDF-1.7",
        expected_data={
            "content": "pdf",
            "allRecords": "true",
            "returnFormat": "json",
            "token": "token",
        },
    )
    assert pdf_path.read_bytes() == b"%PDF-1.7"


def test_file_and_repository_mutations_handle_empty_200_responses(client, mock_session):
    fake_file = mock_open(read_data=b"abc")
    with patch("builtins.open", fake_file):
        assert_client_call(
            client,
            mock_session,
            "import_file",
            method_kwargs={"file_path": "file.txt", "record": "2", "field": "pdf"},
            mock_response=make_response(return_text=""),
            expected_result=None,
            expected_data={
                "content": "file",
                "action": "import",
                "record": "2",
                "field": "pdf",
                "returnFormat": "json",
                "token": "token",
            },
            expected_files={"file": fake_file.return_value},
        )

    # Real REDCap returns empty string "" on delete_file and delete_file_repository
    assert_client_call(
        client,
        mock_session,
        "delete_file",
        method_kwargs={"record": "3", "field": "pdf"},
        mock_response=make_response(return_text=""),
        expected_result=None,
        expected_data={
            "content": "file",
            "action": "delete",
            "record": "3",
            "field": "pdf",
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "create_folder_file_repository",
        method_kwargs={"name": "test123", "folder_id": 89},
        mock_response=make_response(return_text='[{"folder_id": 100}]'),
        expected_result=[{"folder_id": 100}],
        expected_data={
            "content": "fileRepository",
            "action": "createFolder",
            "name": "test123",
            "folder_id": 89,
            "format": "json",
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "list_file_repository",
        method_kwargs={"folder_id": 89},
        mock_response=make_response(return_text="[]"),
        expected_result=[],
        expected_data={
            "content": "fileRepository",
            "action": "list",
            "folder_id": 89,
            "format": "json",
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "export_file_repository",
        method_kwargs={"doc_id": 5},
        mock_response=make_response(content=b"repo-bytes"),
        expected_result=b"repo-bytes",
        expected_data={
            "content": "fileRepository",
            "action": "export",
            "doc_id": 5,
            "returnFormat": "json",
            "token": "token",
        },
    )

    with patch("builtins.open", fake_file):
        assert_client_call(
            client,
            mock_session,
            "import_file_repository",
            method_kwargs={"file_path": "file.txt", "folder_id": 24},
            mock_response=make_response(return_text=""),
            expected_result=None,
            expected_data={
                "content": "fileRepository",
                "action": "import",
                "folder_id": 24,
                "returnFormat": "json",
                "token": "token",
            },
            expected_files={"file": fake_file.return_value},
        )

    assert_client_call(
        client,
        mock_session,
        "delete_file_repository",
        method_kwargs={"doc_id": 34},
        mock_response=make_response(return_text=""),
        expected_result=None,
        expected_data={
            "content": "fileRepository",
            "action": "delete",
            "doc_id": 34,
            "returnFormat": "json",
            "token": "token",
        },
    )


# ------------------------------------------------------------------
# Instruments, Form-Event Mappings & Logs
# ------------------------------------------------------------------
def test_instruments_mappings_and_logs(client, mock_session):
    assert_client_call(
        client,
        mock_session,
        "get_instruments",
        expected_result={"foo": "bar"},
        expected_data={
            "content": "instrument",
            "format": "json",
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "get_form_event_mappings",
        method_kwargs={"arms": [1, 2]},
        expected_result={"foo": "bar"},
        expected_data={
            "content": "formEventMapping",
            "arms[0]": "1",
            "arms[1]": "2",
            "format": "json",
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "import_form_event_mappings",
        method_kwargs={
            "data": [
                {"arm_num": 2, "unique_event_name": "screen_arm_2", "form": "form_1"}
            ]
        },
        mock_response=make_response(return_text="1"),
        expected_result=1,
    )

    assert_client_call(
        client,
        mock_session,
        "get_logs",
        method_kwargs={
            "user": "alice",
            "beginTime": datetime(2026, 1, 15, 8, 0, 0),
            "format": "json",
        },
        expected_result={"foo": "bar"},
        expected_data={
            "content": "log",
            "user": "alice",
            "beginTime": "2026-01-15 08:00:00",
            "format": "json",
            "returnFormat": "json",
            "token": "token",
        },
    )


# ------------------------------------------------------------------
# Metadata & Project
# ------------------------------------------------------------------
def test_metadata_preserves_strings_and_imports_return_int(client, mock_session):
    # Ensure "NA" in field_label and blank section_header stay strings instead of NaN/float
    csv_text = "field_name,form_name,section_header,field_label\nrecord_id,demo,,NA\n"
    df = assert_client_call(
        client,
        mock_session,
        "get_metadata",
        mock_response=make_response(return_text=csv_text),
        expected_df=pd.DataFrame(
            {
                "field_name": ["record_id"],
                "form_name": ["demo"],
                "section_header": [""],
                "field_label": ["NA"],
            }
        ),
        expected_data={
            "content": "metadata",
            "format": "csv",
            "returnFormat": "json",
            "token": "token",
        },
    )
    assert df["section_header"].iloc[0] == ""
    assert df["field_label"].iloc[0] == "NA"

    # Import metadata as CSV string returns int count (not str!)
    assert_client_call(
        client,
        mock_session,
        "import_metadata",
        method_kwargs={"format": "csv", "data": "field_name,form_name\nrecord_id,demo\n"},
        mock_response=make_response(return_text="5"),
        expected_result=5,
    )

    # Import metadata as JSON list returns int count
    assert_client_call(
        client,
        mock_session,
        "import_metadata",
        method_kwargs={"data": [{"field_name": "record_id"}]},
        mock_response=make_response(return_text="1"),
        expected_result=1,
    )


def test_project_endpoints_handle_hex_token_and_xml(client, mock_session):
    # Real REDCap create_project returns an unquoted 32-char hex token string!
    token_hex = "9A81268476645C4E5F03428B8AC3AA7B"
    assert_client_call(
        client,
        mock_session,
        "create_project",
        method_kwargs={"data": [{"project_title": "Study", "purpose": 0}]},
        mock_response=make_response(return_text=token_hex),
        expected_result=token_hex,
        expected_data={
            "content": "project",
            "format": "json",
            "data": '[{"project_title": "Study", "purpose": 0}]',
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "get_project",
        expected_result={"foo": "bar"},
        expected_data={
            "content": "project",
            "format": "json",
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "get_project_xml",
        method_kwargs={"returnMetadataOnly": True},
        mock_response=make_response(return_text="<ODM/>"),
        expected_result="<ODM/>",
        expected_data={
            "content": "project_xml",
            "format": "xml",
            "returnMetadataOnly": "true",
            "exportFiles": "false",
            "exportDataAccessGroups": "false",
            "exportSurveyFields": "false",
            "returnFormat": "json",
            "token": "token",
        },
    )

    assert_client_call(
        client,
        mock_session,
        "import_project_settings",
        method_kwargs={"data": {"project_title": "Updated"}},
        mock_response=make_response(return_text="1"),
        expected_result=1,
    )


# ------------------------------------------------------------------
# Records & Reports (delimiters, decimals, auto_ids, output_file)
# ------------------------------------------------------------------
def test_export_records_delimiter_decimal_and_single_col_empty(
    client, mock_session, tmp_path: Path
):
    # Semicolon delimiter + comma decimalCharacter automatically configure pd.read_csv
    assert_client_call(
        client,
        mock_session,
        "export_records",
        method_kwargs={"csvDelimiter": ";", "decimalCharacter": ","},
        mock_response=make_response(return_text="record_id;bmi\n1;23,5\n"),
        expected_df=pd.DataFrame({"record_id": [1], "bmi": [23.5]}),
        expected_data={
            "content": "record",
            "action": "export",
            "type": "flat",
            "format": "csv",
            "rawOrLabel": "raw",
            "csvDelimiter": ";",
            "decimalCharacter": ",",
            "returnFormat": "json",
            "token": "token",
        },
    )

    # Single-column, zero-row export ("record_id\n") returns DataFrame, not raw string
    df_empty = assert_client_call(
        client,
        mock_session,
        "export_records",
        method_kwargs={"fields": ["record_id"]},
        mock_response=make_response(return_text="record_id\n"),
    )
    assert isinstance(df_empty, pd.DataFrame)
    assert list(df_empty.columns) == ["record_id"]
    assert df_empty.empty

    # output_file writes raw response while returning DataFrame
    out_csv = tmp_path / "records.csv"
    assert_client_call(
        client,
        mock_session,
        "export_records",
        method_kwargs={"output_file": out_csv},
        mock_response=make_response(return_text="record_id\n1"),
        expected_df=pd.DataFrame({"record_id": [1]}),
    )
    assert out_csv.read_text(encoding="utf-8") == "record_id\n1"


def test_import_records_all_return_content_modes(client, mock_session):
    df = pd.DataFrame([{"record_id": 1, "age": 30}])

    # DataFrame + auto_ids (JSON response)
    assert_client_call(
        client,
        mock_session,
        "import_records",
        method_kwargs={
            "data": df,
            "forceAutoNumber": True,
            "returnContent": "auto_ids",
        },
        mock_response=make_response(return_text='["101,1"]'),
        expected_result=["101,1"],
    )

    # DataFrame + ids (CSV response from REDCap when format='csv')
    assert_client_call(
        client,
        mock_session,
        "import_records",
        method_kwargs={"data": df, "returnContent": "ids"},
        mock_response=make_response(return_text="id\n1\n"),
        expected_result=["1"],
    )

    # DataFrame + count
    assert_client_call(
        client,
        mock_session,
        "import_records",
        method_kwargs={"data": df, "returnContent": "count"},
        mock_response=make_response(return_text="1"),
        expected_result=1,
    )

    # DataFrame + nothing
    assert_client_call(
        client,
        mock_session,
        "import_records",
        method_kwargs={"data": df, "returnContent": "nothing"},
        mock_response=make_response(return_text=""),
        expected_result=None,
    )

    # DataFrame + backgroundProcess=True sends 1 and parses success response
    bg_result = assert_client_call(
        client,
        mock_session,
        "import_records",
        method_kwargs={"data": df, "backgroundProcess": True},
        mock_response=make_response(return_text="success\ntrue\n"),
        expected_result={"success": True},
    )
    assert bg_result == {"success": True}
    assert mock_session.post.call_args.kwargs["data"]["backgroundProcess"] == 1

    # delete_records, rename_record, generate_next_record_name (non-numeric ID)
    assert_client_call(
        client,
        mock_session,
        "delete_records",
        method_kwargs={"records": [1, 2]},
        mock_response=make_response(return_text="2"),
        expected_result=2,
    )
    assert_client_call(
        client,
        mock_session,
        "rename_record",
        method_kwargs={"record": "old_1", "new_record_name": "new_1"},
        mock_response=make_response(return_text=""),
        expected_result=None,
    )
    assert_client_call(
        client,
        mock_session,
        "generate_next_record_name",
        mock_response=make_response(return_text="DAG1-105"),
        expected_result="DAG1-105",
    )


def test_repeating_reports_version_surveys_and_users(client, mock_session):
    assert_client_call(
        client,
        mock_session,
        "get_repeating_forms_events",
        expected_result={"foo": "bar"},
    )
    assert_client_call(
        client,
        mock_session,
        "import_repeating_forms_events",
        method_kwargs={"data": [{"event_name": "ev1", "form_name": "f1"}]},
        mock_response=make_response(return_text="1"),
        expected_result=1,
    )

    # get_report CSV with custom delimiter & decimal
    assert_client_call(
        client,
        mock_session,
        "get_report",
        method_kwargs={"report_id": 123, "csvDelimiter": ";", "decimalCharacter": ","},
        mock_response=make_response(return_text="name;score\n13;4,25\n"),
        expected_df=pd.DataFrame({"name": [13], "score": [4.25]}),
    )

    # get_report CSV with NaNs
    assert_client_call(
        client,
        mock_session,
        "get_report",
        method_kwargs={"report_id": 123, "format": "csv"},
        mock_response=make_response(
            return_text="name,redcap_event_name,redcap_repeat_instrument\n13,event_1_arm_1,"
        ),
        expected_df=pd.DataFrame(
            {
                "name": [13],
                "redcap_event_name": ["event_1_arm_1"],
                "redcap_repeat_instrument": [np.float64(np.nan)],
            }
        ),
    )

    assert_client_call(
        client,
        mock_session,
        "get_version",
        mock_response=make_response(return_text="16.1.3"),
        expected_result="16.1.3",
    )

    assert_client_call(
        client,
        mock_session,
        "get_survey_link",
        method_kwargs={"record": "1", "instrument": "demo"},
        mock_response=make_response(return_text="https://redcap.org/s/?s=ABC"),
        expected_result="https://redcap.org/s/?s=ABC",
    )
    assert_client_call(
        client,
        mock_session,
        "get_participant_list",
        method_kwargs={"instrument": "demo", "format": "json"},
        expected_result={"foo": "bar"},
    )
    assert_client_call(
        client,
        mock_session,
        "get_survey_queue_link",
        method_kwargs={"record": "1"},
        mock_response=make_response(return_text="https://redcap.org/s/?sq=XYZ"),
        expected_result="https://redcap.org/s/?sq=XYZ",
    )
    assert_client_call(
        client,
        mock_session,
        "get_survey_return_code",
        method_kwargs={"record": "1", "instrument": "demo"},
        mock_response=make_response(return_text="RET123"),
        expected_result="RET123",
    )

    # Users, Roles & Mappings (including empty CSV schema checks)
    df_users = assert_client_call(
        client,
        mock_session,
        "get_users",
        method_kwargs={"format": "csv"},
        mock_response=make_response(return_text=""),
    )
    assert "username" in df_users.columns and df_users.empty

    assert_client_call(
        client,
        mock_session,
        "import_users",
        method_kwargs={"data": [{"username": "alice"}]},
        mock_response=make_response(return_text="1"),
        expected_result=1,
    )
    assert_client_call(
        client,
        mock_session,
        "delete_users",
        method_kwargs={"users": ["alice"]},
        mock_response=make_response(return_text="1"),
        expected_result=1,
    )

    df_roles = assert_client_call(
        client,
        mock_session,
        "get_user_roles",
        method_kwargs={"format": "csv"},
        mock_response=make_response(return_text=""),
    )
    assert "unique_role_name" in df_roles.columns and df_roles.empty

    assert_client_call(
        client,
        mock_session,
        "import_user_roles",
        method_kwargs={"data": [{"role_label": "Coordinator"}]},
        mock_response=make_response(return_text="1"),
        expected_result=1,
    )
    assert_client_call(
        client,
        mock_session,
        "delete_user_roles",
        method_kwargs={"roles": ["ROLE_1"]},
        mock_response=make_response(return_text="1"),
        expected_result=1,
    )

    df_role_map = assert_client_call(
        client,
        mock_session,
        "get_user_role_mappings",
        method_kwargs={"format": "csv"},
        mock_response=make_response(return_text=""),
    )
    assert list(df_role_map.columns) == [
        "username",
        "unique_role_name",
        "data_access_group",
    ]

    assert_client_call(
        client,
        mock_session,
        "import_user_role_mappings",
        method_kwargs={"data": [{"username": "alice", "unique_role_name": "ROLE_1"}]},
        mock_response=make_response(return_text="1"),
        expected_result=1,
    )
