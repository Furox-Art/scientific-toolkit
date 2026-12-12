"""Regression tests for boundary hardening (2026-12-09).

Each test pins a confirmed escape of an intended catch tuple or a
validation gap around transports, upstream subprocess capture, strict
JSON, catalog URLs, version surfaces, and operator scripts.
"""
from __future__ import annotations

import importlib.util
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from http.server import ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

import pytest

from scientific_toolkit_mcp import __version__
from scientific_toolkit_mcp import http_server, tools
from scientific_toolkit_mcp.catalog import catalog
from scientific_toolkit_mcp.strict_json import loads as strict_loads

REPO_ROOT = Path(__file__).resolve().parents[1]
TOKEN = "test-token-not-for-production"


def _load_module(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / rel)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------- strict JSON

def test_strict_loads_deep_nesting_is_value_error_not_recursion() -> None:
    payload = b"[" * 60000 + b"]" * 60000
    with pytest.raises(ValueError):
        strict_loads(payload)


def test_strict_loads_moderate_nesting_still_parses() -> None:
    depth = 100
    payload = b"[" * depth + b"]" * depth
    value = strict_loads(payload)
    for _ in range(depth - 1):
        value = value[0]
    assert value == []


# ---------------------------------------------------------------- HTTP transport

@pytest.fixture(scope="module")
def http_base():
    server = ThreadingHTTPServer(("127.0.0.1", 0), http_server.Handler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield server.server_port
    server.shutdown()
    server.server_close()
    thread.join(timeout=2)


def _raw_request(port: int, raw: bytes) -> bytes:
    with socket.create_connection(("127.0.0.1", port), timeout=5) as sock:
        sock.settimeout(5)
        sock.sendall(raw)
        chunks = []
        try:
            while True:
                chunk = sock.recv(65536)
                if not chunk:
                    break
                chunks.append(chunk)
        except (ConnectionResetError, socket.timeout):
            pass
    return b"".join(chunks)


def test_http_drain_huge_content_length_gets_reply(http_base, monkeypatch) -> None:
    monkeypatch.setenv("SCITOOL_MCP_BEARER_TOKEN", TOKEN)
    huge = b"9" * 5000
    # Unauthenticated /mcp: drain path runs before the 401 reply.
    response = _raw_request(
        http_base,
        b"POST /mcp HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Type: application/json\r\n"
        b"Content-Length: " + huge + b"\r\nConnection: close\r\n\r\n",
    )
    assert b" 401 " in response.split(b"\r\n", 1)[0]
    # Unknown path: drain path runs before the 404 reply.
    response = _raw_request(
        http_base,
        b"POST /elsewhere HTTP/1.1\r\nHost: 127.0.0.1\r\n"
        b"Content-Length: " + huge + b"\r\nConnection: close\r\n\r\n",
    )
    assert b" 404 " in response.split(b"\r\n", 1)[0]


def test_http_deep_json_gets_400_and_server_survives(http_base, monkeypatch) -> None:
    monkeypatch.setenv("SCITOOL_MCP_BEARER_TOKEN", TOKEN)
    body = (
        b'{"jsonrpc":"2.0","id":1,"method":"ping","params":'
        + b"[" * 60000 + b"]" * 60000 + b"}"
    )
    assert len(body) <= http_server.MAX_REQUEST
    response = _raw_request(
        http_base,
        b"POST /mcp HTTP/1.1\r\nHost: 127.0.0.1\r\n"
        b"Authorization: Bearer " + TOKEN.encode() + b"\r\n"
        b"Content-Type: application/json\r\n"
        b"Accept: application/json, text/event-stream\r\n"
        b"Content-Length: " + str(len(body)).encode()
        + b"\r\nConnection: close\r\n\r\n" + body,
    )
    assert b" 400 " in response.split(b"\r\n", 1)[0]
    health = _raw_request(
        http_base,
        b"GET /health HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n",
    )
    assert b" 200 " in health.split(b"\r\n", 1)[0]


def test_http_partial_headers_time_out(http_base, monkeypatch) -> None:
    monkeypatch.setattr(http_server, "BODY_READ_TIMEOUT_SECONDS", 0.3)
    with socket.create_connection(("127.0.0.1", http_base), timeout=5) as sock:
        sock.settimeout(3)
        sock.sendall(b"POST /mcp HTTP/1.1\r\nHost: 127.0.0.1\r\n")
        try:
            # The server must close the connection promptly after its
            # header timeout; a client-side timeout here means it did not.
            assert sock.recv(4096) == b""
        except ConnectionResetError:
            pass
    health = _raw_request(
        http_base,
        b"GET /health HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n",
    )
    assert b" 200 " in health.split(b"\r\n", 1)[0]


# ---------------------------------------------------------------- _call capture

def _fake_run(stdout_bytes: bytes, stderr_bytes: bytes = b"", returncode: int = 0):
    def run(*args, **kwargs):
        assert kwargs.get("stdin") is subprocess.DEVNULL
        out = kwargs.get("stdout")
        err = kwargs.get("stderr")
        assert out is not None and err is not None, "capture must go to bounded files"
        out.write(stdout_bytes)
        err.write(stderr_bytes)
        return SimpleNamespace(returncode=returncode)

    return run


@pytest.mark.parametrize(
    "stdout",
    [
        b'{"a": 1, "a": 2}',
        b'{"x": NaN}',
        b'{"x": Infinity}',
        b'{"x": 1e999}',
        b'{"x": ' + b"9" * 5000 + b"}",
        b'{"x": ' + b"[" * 30000 + b"]" * 30000 + b"}",
    ],
    # Explicit short ids: the auto-generated ones embed the raw payloads,
    # and the deep-nesting case alone exceeds Windows' 32767-char limit for
    # the PYTEST_CURRENT_TEST environment variable.
    ids=["duplicate-key", "nan", "infinity", "huge-float", "huge-int", "deep-nesting"],
)
def test_call_demotes_lax_upstream_json(monkeypatch, stdout: bytes) -> None:
    monkeypatch.setattr(tools, "_bin", lambda _: "/fake/tool")
    monkeypatch.setattr(tools.subprocess, "run", _fake_run(stdout))
    report = tools._call("cds", ["stats", "1,2"])
    assert report["status"] == "COMMAND_SUCCEEDED"
    assert "json" not in report
    assert report["stdout"].startswith("{")


def test_call_parses_strict_upstream_json(monkeypatch) -> None:
    monkeypatch.setattr(tools, "_bin", lambda _: "/fake/tool")
    monkeypatch.setattr(tools.subprocess, "run", _fake_run(b'{"a": 1}'))
    report = tools._call("cds", ["stats", "1,2"])
    assert report["json"] == {"a": 1}


def test_call_capture_is_bounded(monkeypatch) -> None:
    monkeypatch.setattr(tools, "_bin", lambda _: "/fake/tool")
    monkeypatch.setattr(tools, "MAX_CAPTURE_BYTES", 4096)
    monkeypatch.setattr(
        tools.subprocess, "run",
        _fake_run(b"x" * 200_000, b"e" * 100_000),
    )
    report = tools._call("cds", ["stats", "1,2"])
    assert report["truncated"] is True
    assert len(report["stdout"]) <= tools.MAX_OUTPUT
    assert len(report.get("stderr", "")) <= 4000


# ---------------------------------------------------------------- _mcp session

class _SlowStdin:
    """Each write blocks briefly, pausing the consumer in the finally joins."""

    def write(self, _payload: str) -> None:
        time.sleep(0.15)

    def flush(self) -> None:
        pass

    def close(self) -> None:
        pass


class _FakeMcpProcess:
    def __init__(self, lines: list[str], iterator: bool = False,
                 slow_stdin: bool = False) -> None:
        self.stdin = _SlowStdin() if slow_stdin else io.StringIO()
        self.stdout = iter(lines) if iterator else io.StringIO("".join(lines))
        self.returncode = 0
        self.killed = False

    def kill(self) -> None:
        self.killed = True

    def poll(self) -> int:
        return 0

    def wait(self, timeout=None) -> int:
        return 0


def _init_reply(reply_id=1) -> str:
    return json.dumps({"jsonrpc": "2.0", "id": reply_id, "result": {"ok": True}}) + "\n"


def _call_reply(text: str, reply_id=2) -> str:
    return json.dumps({"jsonrpc": "2.0", "id": reply_id, "result": {
        "content": [{"type": "text", "text": text}]}}) + "\n"


def _run_mcp(monkeypatch, lines: list[str], iterator: bool = False,
             slow_stdin: bool = False) -> dict:
    process = _FakeMcpProcess(lines, iterator=iterator, slow_stdin=slow_stdin)
    monkeypatch.setattr(tools.subprocess, "Popen", lambda *a, **k: process)
    return tools._mcp("fake", [sys.executable], [("call", {})], seconds=10)


def test_mcp_ignores_unhashable_and_bool_reply_ids(monkeypatch) -> None:
    lines = [
        '{"jsonrpc":"2.0","id":[1],"result":{}}\n',
        '{"jsonrpc":"2.0","id":true,"result":{}}\n',
        '{"jsonrpc":"2.0","id":1.0,"result":{}}\n',
        _init_reply(1),
        '{"jsonrpc":"2.0","id":{"x":1},"result":{}}\n',
        _call_reply("ok", 2),
    ]
    report = _run_mcp(monkeypatch, lines)
    assert report["calls"][0]["text"] == "ok"


def test_mcp_ignores_preplayed_future_reply(monkeypatch) -> None:
    lines = [_call_reply("preplayed", 2), _init_reply(1)]
    with pytest.raises(tools.ToolFailure, match="PROTOCOL_ERROR"):
        _run_mcp(monkeypatch, lines)


def test_mcp_ignores_deep_noise_line(monkeypatch) -> None:
    lines = ["[" * 60000 + "]" * 60000 + "\n", _init_reply(1), _call_reply("ok", 2)]
    report = _run_mcp(monkeypatch, lines)
    assert report["calls"][0]["text"] == "ok"


def test_mcp_skips_oversized_frame_line(monkeypatch) -> None:
    limit = getattr(tools, "_MAX_UPSTREAM_LINE", 1 << 20)
    lines = ["x" * (limit + 16) + "\n", _init_reply(1), _call_reply("ok", 2)]
    report = _run_mcp(monkeypatch, lines)
    assert report["calls"][0]["text"] == "ok"


def test_mcp_pump_blocks_then_stops_on_session_end(monkeypatch) -> None:
    # Noise before the replies keeps the consumer busy while the pump
    # fills the bounded queue; trailing noise remains buffered when the
    # session ends, so the pump must exit via the stop event, not hang.
    noise = '{"jsonrpc":"2.0","id":99,"result":{}}\n'
    lines = [noise] * 300 + [_init_reply(1)] + [noise] * 300 + [_call_reply("ok", 2)] \
        + [noise] * 300
    report = _run_mcp(monkeypatch, lines, slow_stdin=True)
    assert report["calls"][0]["text"] == "ok"
    # Same shape through the plain-iterator stdout seam used by test doubles.
    report = _run_mcp(monkeypatch, lines, iterator=True, slow_stdin=True)
    assert report["calls"][0]["text"] == "ok"
    # Let the daemon pump threads observe the stop event and exit.
    time.sleep(0.3)


def test_mcp_demotes_lax_entry_json(monkeypatch) -> None:
    lines = [_init_reply(1), _call_reply('{"a": 1, "a": 2}', 2)]
    report = _run_mcp(monkeypatch, lines)
    entry = report["calls"][0]
    assert "json" not in entry
    assert entry["text"] == '{"a": 1, "a": 2}'


# ---------------------------------------------------------------- direct handlers

def test_model_rejects_nonfinite_and_deep_requests_as_tool_failure() -> None:
    with pytest.raises(tools.ToolFailure, match="INVALID_ARGUMENT"):
        tools._model({"action": "validate", "request": {"x": float("inf")}})
    deep: dict = {}
    cursor = deep
    for _ in range(10000):
        cursor["n"] = {}
        cursor = cursor["n"]
    with pytest.raises(tools.ToolFailure, match="INVALID_ARGUMENT"):
        tools._model({"action": "validate", "request": deep})


def test_nomos_decide_rejects_circular_payload_as_tool_failure() -> None:
    payload: dict = {}
    payload["self"] = payload
    with pytest.raises(tools.ToolFailure, match="INVALID_ARGUMENT"):
        tools._nomos_decide(
            {"claims": [{"kind": "k", "payload": payload, "evidence": "e"}]}
        )


@pytest.mark.parametrize("exc_type", [SyntaxError, RuntimeError, AttributeError])
def test_broken_upstream_package_is_not_installed(monkeypatch, exc_type) -> None:
    monkeypatch.delenv("SCITOOL_NOMOSGUARD_BIN", raising=False)

    def boom(_name):
        raise exc_type("broken upper package")

    monkeypatch.setattr(tools.importlib.util, "find_spec", boom)
    doctor = tools._doctor({})
    assert doctor["commands"]["nomosguard"]["installed"] is False
    with pytest.raises(tools.ToolFailure, match="NOT_INSTALLED"):
        tools._module_argv("nomosguard")


# ---------------------------------------------------------------- catalog / versions

def test_catalog_urls_point_at_real_repositories() -> None:
    by_name = {entry["name"]: entry for entry in catalog()}
    assert by_name["nomosguard"]["url"].endswith("/evidence-ledger-policy-gate")
    assert by_name["repocraft"]["url"].endswith("/deterministic-recipe-scaffolder")
    assert len(by_name) == 13


def test_version_surfaces_match_package_version() -> None:
    citation = (REPO_ROOT / "CITATION.cff").read_text(encoding="utf-8")
    match = re.search(r"^version:\s*(\S+)\s*$", citation, re.MULTILINE)
    assert match is not None and match.group(1) == __version__
    for surface in ("README.md", "SKILL.md"):
        text = (REPO_ROOT / surface).read_text(encoding="utf-8")
        assert __version__ in text, surface


# ---------------------------------------------------------------- operator scripts

def test_availability_interpreter_for_bare_shebang(tmp_path) -> None:
    module = _load_module("stk_availability_report", "scripts/availability_report.py")
    stub = tmp_path / "stub"
    stub.write_bytes(b"#!\n")
    assert module._interpreter_for(str(stub)) == sys.executable


def test_determinism_matrix_timeout_validator() -> None:
    module = _load_module("stk_determinism_matrix", "scripts/determinism_matrix.py")
    parser = module.build_parser()
    for bad in ("inf", "nan", "0", "-1", "1e999"):
        with pytest.raises(SystemExit) as caught:
            parser.parse_args(
                ["run", "--workload", "w", "--out", "o", "--timeout", bad]
            )
        assert caught.value.code == 2
    parsed = parser.parse_args(
        ["run", "--workload", "w", "--out", "o", "--timeout", "300"]
    )
    assert parsed.timeout == 300.0


def test_determinism_compare_missing_and_malformed_are_usage(tmp_path) -> None:
    module = _load_module("stk_determinism_matrix2", "scripts/determinism_matrix.py")
    missing = SimpleNamespace(
        baseline=str(tmp_path / "nope.json"),
        candidate=str(tmp_path / "nope2.json"),
        out=None,
    )
    assert module.command_compare(missing) == module.EXIT_USAGE
    bad = tmp_path / "bad.json"
    bad.write_text("{", encoding="utf-8")
    malformed = SimpleNamespace(baseline=str(bad), candidate=str(bad), out=None)
    assert module.command_compare(malformed) == module.EXIT_USAGE
    deep = tmp_path / "deep.json"
    deep.write_text("[" * 60000 + "]" * 60000, encoding="utf-8")
    deep_args = SimpleNamespace(baseline=str(deep), candidate=str(deep), out=None)
    assert module.command_compare(deep_args) == module.EXIT_USAGE


def test_analysis_pipeline_helpers_reject_nonfinite_and_find_reason_env(
    monkeypatch, tmp_path
) -> None:
    module = _load_module("stk_analysis_pipeline", "examples/analysis_pipeline.py")
    stats = module.parse_cds_stats("| mean | inf |\n| n | 3 |\n")
    assert "mean" not in stats and stats["n"] == 3.0
    stats2 = module.parse_cds2_stats("mean nan\nn 4\n")
    assert "mean" not in stats2 and stats2["n"] == 4.0
    assert module._json_object("[1, 2]") == {}
    assert module._json_object('{"a": 1}') == {"a": 1}
    monkeypatch.setattr(module, "REPO_ROOT", tmp_path)
    monkeypatch.delenv("SCITOOL_REASON_BIN", raising=False)
    monkeypatch.setattr(module.shutil, "which", lambda _name: None)
    wrapper = tmp_path / ".reason-env" / "bin" / "axiomize-reason"
    wrapper.parent.mkdir(parents=True)
    wrapper.write_text("#!/usr/bin/env python\n", encoding="utf-8")
    assert module.installed("axiomize-reason") is True


# ---------------------------------------------------------------- skip gate

def test_skip_gate_fails_without_terminal_reporter(tmp_path) -> None:
    shutil.copy(REPO_ROOT / "conftest.py", tmp_path / "conftest.py")
    (tmp_path / "test_a_skip.py").write_text(
        "import pytest\n\ndef test_skipped():\n    pytest.skip('probe')\n",
        encoding="utf-8",
    )
    completed = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         "-p", "no:terminalreporter", str(tmp_path / "test_a_skip.py")],
        capture_output=True, text=True, timeout=120, cwd=tmp_path, check=False,
    )
    assert completed.returncode != 0
