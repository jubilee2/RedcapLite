from pathlib import Path
from unittest.mock import Mock, mock_open, patch
import pandas as pd

from redcaplite.api.utils import APIRequest
from redcaplite.http import Client


def _mock_ok_response(text: str = '{"ok": true}', content: bytes | None = None, json_val=None):
    resp = Mock()
    resp.status_code = 200
    resp.text = text
    resp.content = content if content is not None else text.encode("utf-8")
    resp.headers = {"content-type": 'application/octet-stream; name="sample.bin"'}
    resp.json.return_value = {"ok": True} if json_val is None else json_val
    return resp


def test_client_init_and_context_manager():
    with Client("https://example.com/api/", "secret-token", timeout=15.0, verify=False) as client:
        assert client.url == "https://example.com/api/"
        assert client.token == "secret-token"
        assert client.timeout == 15.0
        assert client.verify is False
        mock_close = Mock()
        client.session.close = mock_close
    mock_close.assert_called_once()


def test_client_external_session_not_closed():
    external_session = Mock()
    with Client("https://example.com/api/", "token", session=external_session):
        pass
    external_session.close.assert_not_called()


def test_client_post_does_not_mutate_caller_dict_or_print_stdout(capsys):
    session = Mock()
    session.post.return_value = _mock_ok_response(text='{"project_id": 1}', json_val={"project_id": 1})
    client = Client("https://example.com/api/", "secret-token", session=session)

    caller_payload = {"content": "project", "format": "json"}
    result = client.post(caller_payload)

    assert result == {"project_id": 1}
    assert "token" not in caller_payload
    assert "returnFormat" not in caller_payload
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""

    session.post.assert_called_once_with(
        "https://example.com/api/",
        data={
            "content": "project",
            "format": "json",
            "token": "secret-token",
            "returnFormat": "json",
        },
        timeout=60.0,
        verify=True,
    )


def test_client_post_apirequest_csv_with_empty_columns_and_output_file(tmp_path: Path):
    session = Mock()
    session.post.return_value = _mock_ok_response(text="")
    client = Client("https://example.com/api/", "token", session=session)

    req = APIRequest(
        payload={"content": "arm", "format": "csv"},
        response_type="csv",
        empty_columns=("arm_num", "name"),
    )
    out_path = tmp_path / "arms.csv"
    df = client.post(req, output_file=out_path)

    assert isinstance(df, pd.DataFrame)
    assert list(df.columns) == ["arm_num", "name"]
    assert out_path.read_text(encoding="utf-8") == ""


def test_client_post_file_upload():
    session = Mock()
    session.post.return_value = _mock_ok_response(text="")
    client = Client("https://example.com/api/", "token", session=session)

    req = APIRequest(
        payload={"content": "file", "action": "import", "record": "1", "field": "doc"},
        response_type="empty",
    )
    fake_file = mock_open(read_data=b"file-bytes")
    with patch("builtins.open", fake_file):
        res = client.post(req, file_path="upload.pdf")

    assert res is None
    fake_file.assert_called_once_with("upload.pdf", "rb")
    assert session.post.call_args.kwargs["files"] == {"file": fake_file.return_value}
