import os
from unittest.mock import patch, MagicMock

import pytest

from skills.jira_connector import attach_file_to_issue


class DummyResponse:
    def __init__(self, json_data=None, status_code=200):
        self._json = json_data or {"status": "ok"}
        self.status_code = status_code

    def raise_for_status(self):
        if not (200 <= self.status_code < 300):
            raise Exception(f"HTTP {self.status_code}")

    def json(self):
        return self._json


@patch("skills.secrets.get_secret")
@patch("requests.post")
def test_attach_file_uses_mock_endpoint(files_post, get_secret, tmp_path):
    # Secrets return mock base URL
    get_secret.side_effect = lambda k: {
        "JIRA_BASE_URL": "http://mock-ecosystem:8000/jira",
        "JIRA_USER": "mock-user",
        "JIRA_API_TOKEN": "mock-token",
    }.get(k)

    # Prepare a dummy pdf file
    fpath = tmp_path / "doc.pdf"
    fpath.write_bytes(b"PDFDATA")

    resp = DummyResponse({"status": "ok", "saved": [{"filename": "doc.pdf"}]}, 200)
    files_post.return_value = resp

    res = attach_file_to_issue("TEST-1", str(fpath))

    # Ensure requests.post was called and returned parsed JSON
    assert res == {"status": "ok", "saved": [{"filename": "doc.pdf"}]}
    files_post.assert_called()


@patch("skills.secrets.get_secret")
@patch("requests.post")
def test_attach_file_uses_auth_for_real_jira(files_post, get_secret, tmp_path, monkeypatch):
    # Simulate secret manager returning None, env vars used
    get_secret.return_value = None
    monkeypatch.setenv("JIRA_BASE_URL", "https://lti-consulting.atlassian.net")
    monkeypatch.setenv("JIRA_USER", "user@example.com")
    monkeypatch.setenv("JIRA_API_TOKEN", "token123")

    fpath = tmp_path / "doc2.pdf"
    fpath.write_bytes(b"PDFDATA")

    resp = DummyResponse({"id": "attachid"}, 200)
    files_post.return_value = resp

    res = attach_file_to_issue("REAL-1", str(fpath))

    assert res == {"id": "attachid"}
    files_post.assert_called()
    # Check that auth tuple was passed (HTTPBasicAuth object is used inside function)
    called_args, called_kwargs = files_post.call_args
    assert "auth" in called_kwargs


@patch("skills.secrets.get_secret")
def test_attach_file_raises_when_no_base(get_secret):
    get_secret.return_value = None
    if "JIRA_BASE_URL" in os.environ:
        del os.environ["JIRA_BASE_URL"]

    with pytest.raises(RuntimeError):
        attach_file_to_issue("NOPE-1", "/nonexistent.pdf")
