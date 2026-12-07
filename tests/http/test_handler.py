import pytest
from unittest.mock import Mock
from redcaplite.http.error import APIException
from redcaplite.http import check_response, extract_download_filename, parse_response, write_output_file


@pytest.mark.parametrize("status_code, message", [
    (401, "Unauthorized: API token was missing or incorrect."),
    (403, "Forbidden: You do not have permissions to use the API."),
    (404, "Not Found: The URI requested is invalid or the resource does not exist."),
    (406, "Not Acceptable: The data being imported was formatted incorrectly."),
    (500, "Internal Server Error: The server encountered an error processing your request."),
    (501, "Not Implemented: The requested method is not implemented."),
])
def test_check_response_status_messages(status_code, message):
    with pytest.raises(APIException) as exc_info:
        check_response(Mock(status_code=status_code, text='', json=Mock(side_effect=ValueError())))
    assert str(exc_info.value) == message
    assert exc_info.value.status_code == status_code


def test_check_response_200_and_400_json_error():
    ok = Mock(status_code=200)
    assert check_response(ok) is ok
    with pytest.raises(APIException, match="Bad Request: Test error message"):
        check_response(Mock(status_code=400, json=lambda: {'error': 'Test error message'}))


def test_check_response_unknown_status_code():
    with pytest.raises(APIException) as exc_info:
        check_response(Mock(status_code=999, text='', json=Mock(side_effect=ValueError())))
    assert exc_info.value.status_code == 999


def test_v3_error_filename_output_and_parsers(tmp_path):
    xml_resp = Mock(status_code=400, text='<hash><error>XML detail</error></hash>', json=Mock(side_effect=ValueError()))
    with pytest.raises(APIException, match="Bad Request: XML detail"):
        check_response(xml_resp)

    html_resp = Mock(status_code=400, text='<html>400</html>', json=Mock(side_effect=ValueError()))
    with pytest.raises(APIException, match="Bad Request: No message provided"):
        check_response(html_resp)

    assert extract_download_filename({'content-type': 'application/pdf; name="a=1.pdf"'}) == 'a=1.pdf'
    assert extract_download_filename({'content-type': 'application/pdf; name="../../etc/passwd"'}) == 'passwd'
    rfc2231 = {'content-disposition': "attachment; filename*=UTF-8''%E4%B8%AD%E6%96%87.pdf"}
    assert extract_download_filename(rfc2231) == '中文.pdf'

    bin_resp = Mock(status_code=200, content=b'%PDF', headers={'content-type': 'application/pdf; name="doc.pdf"'})
    saved = write_output_file(bin_resp, str(tmp_path) + '/', binary=True)
    assert saved.read_bytes() == b'%PDF'

    assert parse_response(Mock(text='{"count": 7}'), 'count') == 7
    assert parse_response(Mock(text='id\n1,old1\n'), 'ids') == ['1,old1']
    assert parse_response(Mock(text=''), 'empty') is None
