import json
import os
import socket
import subprocess
import sys

import pytest

from harness import config, runner
from harness.util import process_alive, process_started


@pytest.fixture
def runs(tmp_path, monkeypatch):
    for name in ("RUNS_DIR", "SCOUTS_DIR", "SPECIAL_DIR", "PRIVATE_RUNS_DIR"):
        monkeypatch.setattr(config, name, tmp_path / name.lower())
    config.RUNS_DIR.mkdir()
    return config.RUNS_DIR


def _write(runs, run_id, owner=None, log=None):
    d = runs / run_id
    d.mkdir()
    m = {"run_id": run_id, "started": "2026-09-26T04:30:23.613+00:00",
         "finished": None}
    if owner is not None:
        m["owner"] = owner
    (d / "run.json").write_text(json.dumps(m), encoding="utf-8")
    if log:
        (d / "run.log").write_text(log, encoding="utf-8")
    return d


def _dead_pid():
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    return p.pid


def test_own_process_is_alive():
    started = process_started(os.getpid())
    assert started is not None
    assert process_alive(os.getpid(), started)


def test_exited_process_is_not_alive():
    assert not process_alive(_dead_pid(), None)


def test_reused_pid_is_not_the_owner():
    started = process_started(os.getpid())
    assert not process_alive(os.getpid(), (started or 1000.0) - 3600)


def test_live_owner_keeps_run_active(runs):
    _write(runs, "r1", runner._owner())
    assert runner.active_run() == "r1"
    assert json.loads((runs / "r1" / "run.json").read_text())["finished"] is None


def test_dead_owner_is_closed_at_last_log_line(runs):
    owner = {"host": socket.gethostname(), "pid": _dead_pid(), "started": None}
    log = ("2026-09-26T04:30:23.643+00:00 [m] start (codex-cli)\n"
           "2026-09-26T04:36:13.675+00:00 [m2] start (codex-cli)\n")
    d = _write(runs, "r1", owner, log)
    assert runner.active_run() is None
    m = json.loads((d / "run.json").read_text())
    assert m["finished"] == "2026-09-26T04:36:13.675+00:00"
    assert m["stopped_reason"] == "interrupted"


def test_dead_owner_does_not_hide_a_later_live_run(runs):
    _write(runs, "r1", {"host": socket.gethostname(), "pid": _dead_pid()})
    _write(runs, "r2", runner._owner())
    assert runner.active_run() == "r2"


def test_legacy_manifest_without_owner_stays_active(runs):
    _write(runs, "r1")
    assert runner.active_run() == "r1"


def test_other_host_is_not_judged(runs):
    _write(runs, "r1", {"host": socket.gethostname() + "-elsewhere",
                        "pid": _dead_pid()})
    assert runner.active_run() == "r1"
