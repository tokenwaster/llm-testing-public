
import ast
import contextlib
import json
import tempfile
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from . import config, isolation
from .tasks import Task
from .util import now_iso, run_capped

CODE_BLOCK_RE = re.compile(r"```(?:python3?|py3?)?[ \t]*\n(.*?)```",
                           re.DOTALL | re.IGNORECASE)
HTML_BLOCK_RE = re.compile(r"```html\s*\n(.*?)```", re.DOTALL)
ANSWER_RE = re.compile(
    r"^\s*[*_`]*\s*ANSWER\s*[*_`]*\s*:\s*[*_`]*\s*(.+?)\s*$",
    re.MULTILINE | re.IGNORECASE)
CONTROL_TOKEN_RE = re.compile(
    r"<\|[^|>]*\|>|</?s>|<\|?endoftext\|?>"
    r"|<(?:end|start)_of_turn>|<eos>|<bos>|<\uff5c[^\uff5c>]*\uff5c>")
SUBMISSION_BROKE_RE = re.compile(
    r"^E\s+((?:Syntax|Indentation|Tab|Import|ModuleNotFound|Name|Attribute|Type|Value)"
    r"Error.*)$", re.M)


def extract_code_block(text: str) -> str | None:
    blocks = CODE_BLOCK_RE.findall(text)
    if not blocks:
        return None
    code = [b for b in blocks if re.search(r"^\s*(def|class|import|from)\s",
                                           b, re.M)]
    return (code or blocks)[-1].strip() + "\n"


def extract_html_block(text: str) -> str | None:
    blocks = HTML_BLOCK_RE.findall(text)
    if blocks:
        return blocks[-1].strip() + "\n"
    stripped = text.strip()
    if stripped.lower().startswith(("<!doctype", "<html")):
        return stripped + "\n"
    return None


def extract_answer(text: str) -> str | None:
    text = CONTROL_TOKEN_RE.sub("", text)
    matches = ANSWER_RE.findall(text)
    if not matches:
        return None
    return matches[-1].strip().strip("*`_ \t")


def run_pytest_checker(task: Task, workspace: Path) -> dict:
    checker = task.checker
    if checker is None:
        return _record(0.0, "checker", "missing checker.py")
    source = checker.read_text(encoding="utf-8-sig")
    expected = {n.name for n in ast.parse(source).body
                if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")}
    if not expected:
        raise isolation.IsolationError("Checker declares no tests")
    kind = getattr(task, "scoring_type", "pytest")
    from .util import child_env
    env = child_env({"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "PYTEST_ADDOPTS": ""})
    env.pop("PYTEST_PLUGINS", None)
    if (config.ROOT / ".pw-browsers").is_dir():
        env["PLAYWRIGHT_BROWSERS_PATH"] = str(config.ROOT / ".pw-browsers")
    env.pop("SUITE_GRADING_PROFILE", None)
    env.pop("SUITE_GRADING_TEMP", None)
    with tempfile.TemporaryDirectory(prefix="suite-check-") as temp, contextlib.ExitStack() as stack:
        if kind == "pytest":
            isolation.require_windows()
            from .winprocess import profile
            env["SUITE_GRADING_PROFILE"] = stack.enter_context(profile())
        env["SUITE_GRADING_TEMP"] = temp
        env["TMP"] = env["TEMP"] = temp
        root = Path(temp)
        work = root / "work"
        work.mkdir()
        isolation.copy_files(workspace, work, exclude=("test_checker.py", "_harness_pytest.ini"))
        target = work / "test_checker.py"
        target.write_text(source, encoding="utf-8")
        (work / "_harness_pytest.ini").write_text("[pytest]\n", encoding="utf-8")
        result = root / "outcomes.json"
        cmd = [sys.executable, "-I", "-B", "-X", "utf8", str(Path(__file__).with_name("grade.py")),
               str(target), str(result), kind]
        proc = run_capped(cmd, task.checker_timeout_s, cwd=str(work), env=env,
                          stdin=subprocess.DEVNULL)
        if proc.timed_out:
            return _record(0.0, "checker", f"checker timed out after {task.checker_timeout_s}s")
        if sys.platform == "win32":
            from .winprocess import DISK_EXIT, MONITOR_EXIT
            if proc.returncode in (DISK_EXIT, MONITOR_EXIT):
                raise isolation.IsolationError("Checker scratch budget exceeded" if proc.returncode == DISK_EXIT
                                               else "Checker scratch monitoring failed")
        if proc.output_exceeded or not result.is_file():
            raise isolation.IsolationError(f"Checker failed ({proc.returncode}): {proc.stderr[-500:]}")
        receipt = json.loads(result.read_text(encoding="utf-8"))
        if receipt.get("exit") != proc.returncode:
            raise isolation.IsolationError("Checker process and result disagree")
        receipt["detail"] = proc.stdout + "\n" + proc.stderr
    saved = isolation.safe_path(workspace, "test_checker.py")
    saved.write_bytes(checker.read_bytes())
    return _grade_receipt(task, expected, receipt)


def _grade_receipt(task, expected, receipt):
    out = receipt.get("detail", "")
    tests = receipt.get("tests")
    status = receipt.get("exit")
    if status == 2 and receipt.get("collection") and tests == {}:
        why = SUBMISSION_BROKE_RE.search("\n".join(receipt["collection"]))
        if why:
            return _record(0.0, "checker", f"submission does not import — {why[1].strip()}",
                           detail=_tail(out))
    if (type(status) is not int or status not in (0, 1) or not isinstance(tests, dict)
            or receipt.get("collection") or set(tests) != expected
            or ("skipped" in tests.values() and not (
                getattr(task, "id", None) == "web-013-billiards"
                and tests.get("test_sim_api_present") == "failed"))
            or any(v not in ("passed", "failed", "skipped") for v in tests.values())
            or (status == 1) != ("failed" in tests.values())):
        raise isolation.IsolationError("Incomplete or inconsistent checker receipt")
    passed = list(tests.values()).count("passed")
    failed = list(tests.values()).count("failed")
    total = passed + failed
    if not total:
        raise isolation.IsolationError("No tests ran")
    cap = float(task.scoring.get("automated_max", 1.0))
    frac = passed / total
    score = frac * cap
    note = (f" (machine max {cap:g}; craft is graded on /review)"
            if cap < 1.0 else "")
    gate = task.scoring.get("gate") or {}
    sub = gate.get("when_failed", "")
    if sub and any(sub in name and state == "failed" for name, state in tests.items()):
        gcap = float(gate.get("cap", 0.5))
        if score > gcap:
            score = gcap
            note += f" · GATE FAILED ({sub}): capped at {gcap:g}"
    return _record(score, "checker",
                   f"{passed}/{total} tests passed" + note, detail=_tail(out))


def score_answer(task: Task, response_text: str) -> dict:
    expected = str(task.scoring.get("answer", "")).strip()
    match_type = task.scoring.get("match", "exact")
    got = extract_answer(response_text)
    if got is None:
        return _record(0.0, "checker", "no ANSWER: line found in response")
    if match_type == "exact":
        ok = _norm(got) == _norm(expected)
    elif match_type == "numeric":
        try:
            tol = float(task.scoring.get("tolerance", 1e-6))
            ok = abs(_to_float(got) - float(expected)) <= tol
        except (ValueError, TypeError):
            ok = False
    elif match_type == "regex":
        ok = re.fullmatch(expected, got, re.IGNORECASE) is not None
    else:
        return _record(0.0, "checker", f"unknown match type '{match_type}'")
    summary = f"expected '{expected}', got '{got}' ({match_type})"
    if not ok and _answer_present(expected, match_type, got):
        summary += "  [FORMAT-MISS: expected value inside the ANSWER line]"
    return _record(1.0 if ok else 0.0, "checker", summary)


def _answer_present(expected: str, match_type: str, got: str) -> bool:
    clean = _norm(CONTROL_TOKEN_RE.sub("", got))
    if match_type == "numeric":
        try:
            want = float(expected)
        except (ValueError, TypeError):
            return False
        for tok in re.findall(r"-?\d+(?:\.\d+)?(?:/\d+)?", clean):
            try:
                if abs(_to_float(tok) - want) <= 1e-6:
                    return True
            except (ValueError, ZeroDivisionError):
                continue
        return False
    return bool(expected) and _norm(expected) in clean


def pending_manual() -> dict:
    return {"status": "pending", "score": None, "scored_by": None,
            "summary": "awaiting manual review", "timestamp": now_iso()}


def _record(score: float, scored_by: str, summary: str, detail: str = "") -> dict:
    return {"status": "scored", "score": round(score, 4), "scored_by": scored_by,
            "summary": summary, "detail": detail, "timestamp": now_iso()}


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().casefold().rstrip(".")


def _to_float(s: str) -> float:
    stripped = re.sub(r"[,$\s]", "", s)
    try:
        if "/" in stripped:
            num, _, den = stripped.partition("/")
            return float(num) / float(den)
        return float(stripped)
    except (ValueError, ZeroDivisionError):
        pass
    m = re.search(r"[-+]?\d*\.?\d+(?:/\d+)?(?=\s|$)", re.sub(r"[,$]", "", s))
    if m is None:
        raise ValueError(f"no numeric value in {s!r}")
    tok = m.group()
    if "/" in tok:
        num, _, den = tok.partition("/")
        return float(num) / float(den)
    return float(tok)


def _tail(text: str, lines: int = 30) -> str:
    return "\n".join(text.strip().splitlines()[-lines:])
