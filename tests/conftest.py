"""Default tests have no live credentials or socket access."""
import socket

import pytest


@pytest.fixture(autouse=True)
def offline(monkeypatch, tmp_path, request):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    monkeypatch.setenv("LLM_MODE", "mock")
    monkeypatch.setenv("PYTEST_DISABLE_PLUGIN_AUTOLOAD", "1")
    if request.node.get_closest_marker("live"):
        return
    def blocked(*args, **kwargs):
        raise AssertionError("Test không được mở kết nối mạng")
    monkeypatch.setattr(socket, "socket", blocked)
    monkeypatch.setattr(socket, "create_connection", blocked)
