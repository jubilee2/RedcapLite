from pathlib import Path
from unittest.mock import Mock
import pandas as pd
import pytest

from redcaplite.http import (
    APIException,
    check_response,
    extract_download_filename,
    extract_error_detail,
    parse_response,
    write_output_file,
)


def _make_response(
    status_code: int = 200,
    text: str = "",
    content: bytes = b"",
    json_data=None,
    json_exc: Exception | None = None,
    headers: dict | None = None,
):
    resp = Mock()
    resp.status_code = status_code
    resp.text = text
    resp.content = content if content else text.encode("utf-8")
    resp.headers = headers or {}
    if json_exc is not None:
        resp.json.side_effect = json_exc
    else:
        resp.json.return_value = json_data
    return resp


def test_check_response_200():
    resp = _make_response(200, text="ok")
    assert check_response(resp) is resp


@pytest.mark.parametrize(
    "status_code,expected_message",
    [
        (401, "Unauthorized: API token was missing or incorrect."),
        (403, "Forbidden: You do not have permissions to use the API."),
        (404, "Not Found: The URI requested is invalid or the resource does not exist."),
        (406, "Not Acceptable: The data being imported was formatted incorrectly."),
        (500, "Internal Server Error: The server encountered an error processing your request."),
        (501, "Not Implemented: The requested method is not implemented."),
    ],
)
def test_check_response_known_errors(status_code, expected_message):
    resp = _make_response(status_code, json_exc=ValueError("not json"))
    with pytest.raises(APIException) as exc_info:
        check_response(resp)
    assert str(exc_info.value) == expected_message
    assert exc_info.value.status_code == status_code
    assert exc_info.value.response is resp


def test_check_response_400_json_xml_plaintext_and_html():
    # JSON error (returnFormat='json' supported)
    resp_json = _make_response(400, json_data={"error": "Invalid field name"})
    with pytest.raises(APIException, match="Bad Request: Invalid field name"):
        check_response(resp_json)

    # XML error (endpoint ignored returnFormat='json')
    resp_xml = _make_response(
        400,
        text="<hash><error>XML error detail</error></hash>",
        json_exc=ValueError("not json"),
    )
    with pytest.raises(APIException, match="Bad Request: XML error detail"):
        check_response(resp_xml)

    # Plain-text error
    resp_txt = _make_response(
        400,
        text="ERROR: Invalid token format",
        json_exc=ValueError("not json"),
    )
    with pytest.raises(APIException, match="Bad Request: ERROR: Invalid token format"):
        check_response(resp_txt)

    # Reverse-proxy HTML 400 page does not crash with JSONDecodeError
    resp_html = _make_response(
        400,
        text="<html><body>400 Bad Request</body></html>",
        json_exc=ValueError("not json"),
    )
    with pytest.raises(APIException, match="Bad Request: No message provided"):
        check_response(resp_html)
    assert extract_error_detail(resp_html) is None


def test_check_response_unexpected_status_raises_api_exception():
    resp = _make_response(503, text="Service Temporarily Unavailable", json_exc=ValueError())
    with pytest.raises(APIException) as exc_info:
        check_response(resp)
    assert exc_info.value.status_code == 503
    assert "HTTP 503: Service Temporarily Unavailable" in str(exc_info.value)


def test_extract_download_filename_handles_equals_and_path_traversal():
    assert (
        extract_download_filename(
            {"content-type": 'application/pdf; name="report_a=1.pdf"'}
        )
        == "report_a=1.pdf"
    )
    assert (
        extract_download_filename(
            {"Content-Type": 'application/octet-stream; name="../../etc/passwd"'}
        )
        == "passwd"
    )
    assert (
        extract_download_filename(
            {"Content-Disposition": 'attachment; filename="visit_summary.csv"'}
        )
        == "visit_summary.csv"
    )
    assert extract_download_filename({"content-type": 'application/pdf; name=".."'}) == "download.raw"
    assert extract_download_filename({"content-type": "application/octet-stream"}) == "download.raw"
    assert extract_download_filename({}) == "download.raw"


def test_write_output_file_text_and_binary(tmp_path: Path):
    text_resp = _make_response(200, text="record_id,age\n1,30\n")
    csv_out = tmp_path / "nested" / "records.csv"
    saved = write_output_file(text_resp, csv_out, binary=False)
    assert saved == csv_out
    assert csv_out.read_text(encoding="utf-8") == "record_id,age\n1,30\n"

    bin_resp = _make_response(
        200,
        content=b"%PDF-1.4 binary",
        headers={"content-type": 'application/pdf; name="consent=v1.pdf"'},
    )
    # Directory path (trailing slash, non-existent yet) uses header filename
    dir_out = tmp_path / "downloads/"
    saved_in_dir = write_output_file(bin_resp, str(dir_out) + "/", binary=True)
    assert saved_in_dir == tmp_path / "downloads" / "consent=v1.pdf"
    assert saved_in_dir.read_bytes() == b"%PDF-1.4 binary"

    # Explicit file path writes directly to specified filename
    explicit_out = tmp_path / "custom" / "my_form.pdf"
    saved_explicit = write_output_file(bin_resp, explicit_out, binary=True)
    assert saved_explicit == explicit_out
    assert explicit_out.read_bytes() == b"%PDF-1.4 binary"


def test_parse_response_csv_variants():
    # Empty response without schema
    empty_resp = _make_response(200, text="\n")
    df_empty = parse_response(empty_resp, "csv")
    pd.testing.assert_frame_equal(df_empty, pd.DataFrame())

    # Empty response with fixed schema
    df_schema = parse_response(empty_resp, "csv", empty_columns=("arm_num", "name"))
    pd.testing.assert_frame_equal(df_schema, pd.DataFrame(columns=["arm_num", "name"]))

    # Single-column, zero-row CSV header ("record_id\n") returns DataFrame, NOT str!
    header_only_resp = _make_response(200, text="record_id\n")
    df_header_only = parse_response(header_only_resp, "csv")
    assert isinstance(df_header_only, pd.DataFrame)
    assert list(df_header_only.columns) == ["record_id"]
    assert len(df_header_only) == 0

    # Custom pd_read_csv_kwargs (preserving leading zeros)
    data_resp = _make_response(200, text="record_id,zip\n001,02115\n")
    df_str = parse_response(data_resp, "csv", pd_read_csv_kwargs={"dtype": str})
    pd.testing.assert_frame_equal(
        df_str,
        pd.DataFrame({"record_id": ["001"], "zip": ["02115"]}),
    )


def test_parse_response_count_ids_empty_text_bytes():
    assert parse_response(_make_response(200, text="5"), "count") == 5
    assert parse_response(_make_response(200, text='{"count": 12}'), "count") == 12
    assert parse_response(_make_response(200, text=""), "count") == 0

    # JSON array ids & auto_ids
    assert parse_response(_make_response(200, text='["101", "102"]'), "ids") == ["101", "102"]
    assert parse_response(_make_response(200, text='["1,old1", "2,old2"]'), "ids") == [
        "1,old1",
        "2,old2",
    ]
    # CSV ids & auto_ids (when REDCap responds in CSV format)
    assert parse_response(_make_response(200, text="id\n101\n102\n"), "ids") == ["101", "102"]
    assert parse_response(_make_response(200, text="id\n1,old1\n2,old2\n"), "ids") == [
        "1,old1",
        "2,old2",
    ]

    assert parse_response(_make_response(200, text=""), "empty") is None
    assert parse_response(_make_response(200, text="9A81268476645C4E"), "text") == "9A81268476645C4E"
    assert parse_response(_make_response(200, content=b"\x00\x01\x02"), "bytes") == b"\x00\x01\x02"
