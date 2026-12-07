"""Automated pytest validation suite for the Linux admin JSON config and HTTP /health bench."""

from __future__ import annotations

import json
import threading
from pathlib import Path

import pytest

from mock_health_api import create_server
from read_config import DEFAULT_CONFIG, load_and_validate_config, main as config_main
from test_health import check_health, main as health_main


def test_default_config_valid() -> None:
    cfg = load_and_validate_config(DEFAULT_CONFIG)
    assert cfg == {"produit": "A01", "port": 8080, "actif": True}
    assert config_main([str(DEFAULT_CONFIG)]) == 0


def test_missing_config_fails(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.json"
    with pytest.raises(FileNotFoundError):
        load_and_validate_config(missing)
    assert config_main([str(missing)]) == 1


@pytest.mark.parametrize("bad_port", [0, -1, 70000, "8080", True])
def test_invalid_port_rejected(tmp_path: Path, bad_port: object) -> None:
    p = tmp_path / "bad.json"
    p.write_text(json.dumps({"produit": "A01", "port": bad_port, "actif": True}), encoding="utf-8")
    with pytest.raises(ValueError):
        load_and_validate_config(p)


def test_missing_required_key_rejected(tmp_path: Path) -> None:
    p = tmp_path / "incomplete.json"
    p.write_text(json.dumps({"produit": "A01", "port": 8080}), encoding="utf-8")
    with pytest.raises(KeyError):
        load_and_validate_config(p)


def test_health_checker_unit(monkeypatch: pytest.MonkeyPatch) -> None:
    import test_health

    class FakeResp:
        def __init__(self, status: int, body: bytes) -> None:
            self.status = status
            self._body = body

        def read(self, n: int = -1) -> bytes:
            return self._body[:n] if n >= 0 else self._body

        def __enter__(self) -> "FakeResp":
            return self

        def __exit__(self, *args: object) -> None:
            return None

    monkeypatch.setattr(test_health._OPENER, "open", lambda url, timeout=2.0: FakeResp(200, b'{"status":"ok"}'))
    ok, status, body = check_health("http://127.0.0.1:8080/health")
    assert (ok, status, json.loads(body)["status"]) == (True, 200, "ok")

    monkeypatch.setattr(test_health._OPENER, "open", lambda url, timeout=2.0: FakeResp(503, b"unavailable"))
    ok2, status2, _ = check_health("http://127.0.0.1:8080/health")
    assert (ok2, status2) == (False, 503)


def test_health_endpoint_pass_and_404() -> None:
    server = create_server("127.0.0.1", 0)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        ok, status, body = check_health(f"http://127.0.0.1:{port}/health")
        if not ok and status is None and "WinError 10013" in body:
            pytest.skip("Loopback socket connect restricted by sandbox environment")
        assert ok is True
        assert status == 200
        assert json.loads(body)["status"] == "ok"
        assert health_main([f"http://127.0.0.1:{port}/health"]) == 0

        ok_404, status_404, _ = check_health(f"http://127.0.0.1:{port}/missing")
        assert ok_404 is False
        assert status_404 == 404
        assert health_main([f"http://127.0.0.1:{port}/missing"]) == 1
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
