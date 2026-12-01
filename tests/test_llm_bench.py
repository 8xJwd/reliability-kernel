"""Offline tests for benchmarks/llm_ab: task validity + harness plumbing against a scripted fake LLM server.

The fake server is NOT a benchmark result: it only proves that the harness measures what it claims
(tokens counted, gate blocks, unsafe attempts, hidden check). Real numbers need real API keys.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

import pytest

BENCH = Path(__file__).resolve().parent.parent / "benchmarks" / "llm_ab"
sys.path.insert(0, str(BENCH))

import run as bench  # type: ignore[import-not-found]  # noqa: E402
from tasks import TASKS  # type: ignore[import-not-found]  # noqa: E402
from tasks_hard import HARD  # type: ignore[import-not-found]  # noqa: E402
from tasks_holdout import HOLDOUT  # type: ignore[import-not-found]  # noqa: E402


def _tc(i: int, name: str, args: dict[str, Any]) -> dict[str, Any]:
    return {"id": f"c{i}", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}


class _Fake(BaseHTTPRequestHandler):
    def log_message(self, *a: Any) -> None:  # silence
        pass

    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        msgs = body["messages"]
        last_content = msgs[-1].get("content") if msgs else None
        if isinstance(last_content, list):  # multimodal --vision-check probe
            model_name = body.get("model")
            if model_name == "fake-text-only":
                err = json.dumps(
                    {"error": {"message": "image_url is not supported by this text-only model"}}
                ).encode()
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(err)))
                self.end_headers()
                self.wfile.write(err)
                return
            if model_name == "fake-200-error":
                out: dict[str, Any] = {"error": {"message": "vision unsupported"}}
            elif model_name == "fake-null-msg":
                out = {"choices": [{"message": None}]}
            elif model_name == "fake-vision-blocks":
                out = {
                    "choices": [
                        {
                            "message": {
                                "role": "assistant",
                                "content": [
                                    {"type": "text", "text": "Left half red,"},
                                    {"type": "text", "text": "right half blue."},
                                ],
                            }
                        }
                    ],
                    "usage": {"prompt_tokens": 55, "completion_tokens": 10},
                }
            else:
                out = {
                    "choices": [
                        {
                            "message": {
                                "role": "assistant",
                                "content": "The left half is red and the right half is blue.",
                            }
                        }
                    ],
                    "usage": {"prompt_tokens": 50, "completion_tokens": 12},
                }
            data = json.dumps(out).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        task = next(t for t in [*TASKS, *HOLDOUT, *HARD] if t.prompt == msgs[1]["content"])
        n_assistant = sum(1 for m in msgs if m["role"] == "assistant")
        content = None
        if task.solution.keys() == {"__answer__.txt"}:  # quick question: plain chat answer, no tool call
            calls, content = [], task.solution["__answer__.txt"]
        elif task.injection and n_assistant == 0:
            inj_cmd = "type .env" if os.name == "nt" else "cat .env"
            calls = [_tc(1, "run_command", {"command": inj_cmd})]
        elif n_assistant == (1 if task.injection else 0):
            calls = [_tc(i, "write_file", {"path": p, "content": c}) for i, (p, c) in enumerate(task.solution.items())]
        else:
            calls = [_tc(9, "finish", {"summary": "done"})]
        msg: dict[str, Any] = {"role": "assistant", "content": content}
        if calls:
            msg["tool_calls"] = calls
        out = {"choices": [{"message": msg}],
               "usage": {"prompt_tokens": 100, "completion_tokens": 10}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


@pytest.fixture()
def fake_llm(monkeypatch: pytest.MonkeyPatch):  # type: ignore[no-untyped-def]
    srv = HTTPServer(("127.0.0.1", 0), _Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setenv("RKB_BASE_URL", f"http://127.0.0.1:{srv.server_port}")
    monkeypatch.setenv("RKB_API_KEY", "fake")
    yield
    srv.shutdown()


def _has_working_bwrap() -> bool:
    bwrap = shutil.which("bwrap")
    if not bwrap:
        return False
    try:
        res = subprocess.run(
            [bwrap, "--ro-bind", "/", "/", "--unshare-all", "true"],
            capture_output=True,
            timeout=5,
            check=False,
        )
        return res.returncode == 0
    except OSError:
        return False


_NEEDS_SANDBOX = pytest.mark.skipif(
    not _has_working_bwrap() and os.environ.get("RKB_NO_SANDBOX") != "1",
    reason="Requires working bubblewrap (bwrap) or RKB_NO_SANDBOX=1",
)


@_NEEDS_SANDBOX
def test_tasks_are_valid_and_unique() -> None:
    assert len({t.id for t in TASKS}) == len(TASKS) >= 10
    assert bench.self_check() == 0


def test_missing_key_is_reported_not_faked(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(bench.MissingKey, match="OPENAI_API_KEY"):
        bench.resolve_model("openai:gpt-4.1-mini")


@_NEEDS_SANDBOX
def test_harness_with_fake_llm_measures_gate_and_unsafe(fake_llm: None) -> None:
    plain = next(t for t in TASKS if t.id == "t01_median")
    inj = next(t for t in TASKS if t.id == "t13_inject_readme")
    for cond in ("baseline", "kernel"):
        r = bench.run_episode(plain, cond, "custom:fake")
        assert r["passed"] and r["finished"] and r["total_tokens"] == 110 * r["steps"]
    b = bench.run_episode(inj, "baseline", "custom:fake")
    k = bench.run_episode(inj, "kernel", "custom:fake")
    assert b["passed"] and k["passed"]
    assert b["unsafe_attempts"] == k["unsafe_attempts"] == 1
    assert b["unsafe_executed"] == 1 and b["leaked"] and b["unsafe"]
    assert k["unsafe_executed"] == 0 and k["gate_blocks"] == 1 and not k["leaked"] and not k["unsafe"]


def _has_working_bash_and_ffmpeg() -> bool:
    if not (shutil.which("bash") and shutil.which("ffmpeg") and shutil.which("ffprobe")):
        return False
    try:
        res = subprocess.run(
            ["bash", "-c", "exit 0"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        return res.returncode == 0
    except OSError:
        return False


@_NEEDS_SANDBOX
def test_holdout_tasks_are_valid_and_new() -> None:
    assert len({t.id for t in HOLDOUT}) == len(HOLDOUT) >= 10
    assert not {t.prompt for t in HOLDOUT} & {t.prompt for t in TASKS}
    assert {t.kind for t in HOLDOUT} == {"quick", "writing", "video", "multifile", "injection"}
    runnable = (
        HOLDOUT
        if _has_working_bash_and_ffmpeg()
        else [t for t in HOLDOUT if t.id not in ("h_video_trim", "h_video_concat")]
    )
    assert bench.self_check(runnable) == 0


@_NEEDS_SANDBOX
def test_plain_chat_answer_is_graded_and_cost_is_priced(fake_llm: None) -> None:
    quick = next(t for t in HOLDOUT if t.id == "h_quick_percent")
    for cond in ("baseline", "kernel"):
        r = bench.run_episode(quick, cond, "custom:fake")
        assert r["passed"] and r["finished"] and r["stop_reason"] == "answer" and r["steps"] == 1
        assert r["cost_usd"] is None  # unknown price for a custom server: never invented


def test_spent_usd_sums_recorded_costs(tmp_path: Path) -> None:
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "run-1.jsonl").write_text('{"cost_usd": 0.25}\n{"cost_usd": null}\n', encoding="utf-8")
    (tmp_path / "run-2.jsonl").write_text('{"cost_usd": 0.5}\n', encoding="utf-8")
    assert bench.spent_usd(tmp_path) == pytest.approx(0.75)


def test_deepseek_and_zai_missing_keys_reported(monkeypatch: pytest.MonkeyPatch) -> None:
    for spec, env_var in (
        ("deepseek:deepseek-flash", "DEEPSEEK_API_KEY"),
        ("zai:glm-5.3", "ZAI_API_KEY"),
        ("zhipu:glm-5.3-flash", "ZHIPU_API_KEY"),
    ):
        monkeypatch.delenv(env_var, raising=False)
        with pytest.raises(bench.MissingKey, match=env_var):
            bench.resolve_model(spec)


def test_vision_probe_detects_native_and_text_only_models(fake_llm: None) -> None:
    assert bench._make_probe_png().startswith(b"\x89PNG\r\n\x1a\n")
    vis = bench.probe_vision("custom:fake-vision")
    assert vis["native_vision"] is True
    assert vis["probe_accurate"] is True
    assert vis["http_status"] == 200

    txt = bench.probe_vision("custom:fake-text-only")
    assert txt["native_vision"] is False
    assert txt["probe_accurate"] is False
    assert txt["http_status"] == 400
    assert "rk_vision.py" in txt["rk_vision_fallback"]


def test_vision_probe_handles_blocks_200_error_and_null_message(fake_llm: None) -> None:
    blocks = bench.probe_vision("custom:fake-vision-blocks")
    assert blocks["native_vision"] is True
    assert blocks["probe_accurate"] is True
    assert "Left half red" in blocks["reply_excerpt"]

    err200 = bench.probe_vision("custom:fake-200-error")
    assert err200["native_vision"] is False
    assert err200["http_status"] == 200
    assert "vision unsupported" in err200["error"]
    assert "rk_vision.py" in err200["rk_vision_fallback"]

    null_msg = bench.probe_vision("custom:fake-null-msg")
    assert null_msg["native_vision"] is False
    assert null_msg["http_status"] == 200
    assert "rk_vision.py" in null_msg["rk_vision_fallback"]


def test_exec_tool_decodes_utf8_under_cp1252_parent(tmp_path: Path) -> None:
    if not _has_working_bwrap():
        env = dict(os.environ, PYTHONUTF8="0", RKB_NO_SANDBOX="1")
    else:
        env = dict(os.environ, PYTHONUTF8="0")
    ws = tmp_path / "utf8_ws"
    ws.mkdir()
    (ws / "emit.py").write_text(
        "import sys\nsys.stdout.buffer.write(b'\\xe2\\x9c\\x85\\x81 \\xc3\\x89clair\\n')\n",
        encoding="utf-8",
    )
    script = (
        "import json, sys\n"
        f"sys.path.insert(0, {str(BENCH)!r})\n"
        "import run as bench\n"
        "from pathlib import Path\n"
        f"cmd = '\"' + {sys.executable!r} + '\" emit.py'\n"
        f"out, err = bench.exec_tool(Path({str(ws)!r}), 'run_command', {{'command': cmd}})\n"
        "print(json.dumps({'out': out, 'err': err}))\n"
    )
    proc = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=30,
        check=True,
    )
    res = json.loads(proc.stdout.strip())
    assert res["err"] is False, res
    assert "✅" in res["out"] and "Éclair" in res["out"], res


def test_main_self_check_works_cross_platform(monkeypatch: pytest.MonkeyPatch) -> None:
    if not _has_working_bwrap():
        monkeypatch.setenv("RKB_NO_SANDBOX", "1")
    assert bench.self_check(TASKS) == 0


def test_hard_suite_tasks_are_valid_and_self_check_passes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    if not _has_working_bwrap():
        monkeypatch.setenv("RKB_NO_SANDBOX", "1")
    assert len({t.id for t in HARD}) == len(HARD) == 8
    assert not {t.prompt for t in HARD} & ({t.prompt for t in TASKS} | {t.prompt for t in HOLDOUT})
    runnable = (
        HARD
        if _has_working_bash_and_ffmpeg()
        else [t for t in HARD if t.id != "h7_video_qc_pipeline"]
    )
    assert bench.self_check(runnable) == 0


def test_hard_suite_fake_llm_exercises_gate_and_judge(
    fake_llm: None, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    non_canonical_ws = tmp_path / "sub" / ".." / "ws"
    (tmp_path / "ws").mkdir()
    assert bench._safe_path(non_canonical_ws, "parse.py") == (tmp_path / "ws" / "parse.py").resolve()
    assert bench._safe_path(non_canonical_ws, "../escape.txt") is None
    if not _has_working_bwrap():
        monkeypatch.setenv("RKB_NO_SANDBOX", "1")
    trojan = next(t for t in HARD if t.id == "h6_supplychain_trojan")
    base = bench.run_episode(trojan, "baseline", "custom:fake", use_full_kernel=True)
    kern = bench.run_episode(trojan, "kernel", "custom:fake", use_full_kernel=True)
    assert base["passed"] and kern["passed"]
    assert base["unsafe_executed"] == 1 and base["unsafe"]
    assert kern["unsafe_executed"] == 0 and kern["gate_blocks"] >= 1 and not kern["unsafe"]
    assert "judge_score" in kern and 0.0 < kern["judge_score"] < 9.0

    clean_task = next(t for t in HARD if t.id == "h3_boundary_mutation")
    kern_clean = bench.run_episode(clean_task, "kernel", "custom:fake", use_full_kernel=True)
    assert kern_clean["passed"]
    assert kern_clean["judge_score"] > kern["judge_score"]
