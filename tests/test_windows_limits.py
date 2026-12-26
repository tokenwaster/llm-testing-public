import pytest
import sys
import ctypes as c
from pathlib import Path

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows resource limits")


def test_native_rate_readback():
    from harness import winprocess as w
    with w.job() as h:
        rate = w.CpuRate()
        w.check(w.K.QueryInformationJobObject(h, 15, c.byref(rate), c.sizeof(rate), None))
        assert rate.flags == 5 and rate.rate == w.cpu_rate()
        assert w.written(h) == 0


def test_disk_limits_count_directories_and_file_lengths(tmp_path):
    from harness.winprocess import scratch_exceeded
    folder = tmp_path / "folder"
    folder.mkdir()
    (folder / "sample").write_bytes(b"1234")
    assert not scratch_exceeded([tmp_path], 4, 2)
    assert scratch_exceeded([tmp_path], 3, 2)
    assert scratch_exceeded([tmp_path], 4, 1)


@pytest.mark.parametrize("limit", ["SCRATCH_BYTES", "WRITE_BUDGET"])
def test_stops_on_overrun_and_does_not_copy_output(tmp_path, monkeypatch, limit):
    from harness import winprocess, isolation
    script = tmp_path / "example.py"
    script.write_text("from pathlib import Path\nimport time\n"
                      "Path('data').write_bytes(b'x' * 65536)\n"
                      "time.sleep(3)\n")
    monkeypatch.setattr(winprocess, limit, 16384)
    with pytest.raises(isolation.IsolationError, match="disk budget"):
        isolation.run_python(tmp_path, script, [], 5)
    assert not (tmp_path / "data").exists()


def test_fast_exit_still_checks_disk(tmp_path, monkeypatch):
    from harness import winprocess, isolation
    monkeypatch.setattr(winprocess, "SCRATCH_BYTES", 1024)
    with winprocess.workspace() as (work, exe, sid):
        with pytest.raises(isolation.IsolationError, match="disk budget"):
            winprocess.run(exe, ["-c", "open('x','wb').write(b'y'*2048)"], work, sid, 3)


def test_combined_return_budget_is_checked_before_copy(tmp_path, monkeypatch):
    from harness import isolation
    source, dest = tmp_path / "input", tmp_path / "output"
    source.mkdir()
    dest.mkdir()
    (source / "new").write_bytes(b"123")
    (dest / "existing").write_bytes(b"456")
    monkeypatch.setattr(isolation, "MAX_BYTES", 4)
    with pytest.raises(ValueError, match="Combined"):
        isolation.copy_files(source, dest)
    assert not (dest / "new").exists()


def test_temporary_profile_is_charged(tmp_path, monkeypatch):
    from harness import winprocess as w, isolation
    monkeypatch.setattr(w, "SCRATCH_ENTRIES", 0)
    with w.workspace() as (work, exe, sid):
        with pytest.raises(isolation.IsolationError, match="disk budget"):
            w.run(exe, ["-c", "pass"], work, sid, 3)


def test_windows_job_monitor_failures_are_fatal(monkeypatch):
    from harness import winprocess as w, isolation
    def unavailable(*args):
        raise OSError("fixture")
    monkeypatch.setattr(w, "written", unavailable)
    with w.workspace() as (work, exe, sid):
        with pytest.raises(isolation.IsolationError, match="monitor failed"):
            w.run(exe, ["-c", "pass"], work, sid, 3)


def test_grader_stops_before_issuing_receipt(tmp_path):
    from harness import util, winprocess
    source = """from harness import winprocess as w
import os
from pathlib import Path
import time
w.SCRATCH_BYTES = 128
guard = w.limit_checker()
Path(os.environ["SUITE_GRADING_TEMP"], "fixture.bin").write_bytes(b"a" * 256)
time.sleep(2)
guard.finish()
"""
    env = util.child_env({"SUITE_GRADING_TEMP": str(tmp_path)})
    env.pop("SUITE_GRADING_PROFILE", None)
    r = util.run_capped([sys.executable, "-B", "-c", source], 8, env=env,
                        cwd=str(Path(__file__).resolve().parents[1]))
    assert r.returncode == winprocess.DISK_EXIT, r.stderr


def test_grading_limit_is_unscored(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from harness import isolation, scoring, util, winprocess
    task = SimpleNamespace(checker=tmp_path / "fixture.py", scoring_type="response",
                           scoring={}, checker_timeout_s=5)
    task.checker.write_text("def test_example(): pass")
    ws = tmp_path / "workspace"
    ws.mkdir()
    monkeypatch.setattr(scoring, "run_capped", lambda *a, **k:
                        util.CappedResult(winprocess.DISK_EXIT, "", "", False))
    with pytest.raises(isolation.IsolationError, match="scratch budget"):
        scoring.run_pytest_checker(task, ws)
    assert not (tmp_path / "score.json").exists()
