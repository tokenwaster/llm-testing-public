
import shutil
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from . import vram, throughput
from .vram import _footprint_mib, history as _vram_history, estimate as _vram_estimate
from . import config, gguf, isolation, profiles, scoring
from .adapters import (AdapterError, BaseAdapter, ChatResult, OpenAICompatAdapter, _fmt_epoch,
                       make_adapter)
from .registry import Model
from .tasks import Task, display_id, tasks_for
from .tools import TOOL_DEFS, execute_tool
from .util import append_jsonl, now_iso, now_ms, write_json


class RunInProgress(Exception):
    pass


class SpendRefused(Exception):
    pass


def _owner() -> dict:
    import os
    import socket
    from .util import process_started
    return {"host": socket.gethostname(), "pid": os.getpid(),
            "started": process_started(os.getpid())}


def _owner_gone(manifest: dict) -> bool:
    import socket
    from .util import process_alive
    owner = manifest.get("owner") or {}
    if not owner.get("pid") or owner.get("host") != socket.gethostname():
        return False
    return not process_alive(owner["pid"], owner.get("started"))


def _close_orphan(run_dir: Path, manifest: dict) -> None:
    import re
    last = None
    try:
        for line in (run_dir / "run.log").read_text(encoding="utf-8").splitlines():
            m = re.match(r"(\d{4}-\d\d-\d\dT\S+)\s", line)
            if m:
                last = m.group(1)
    except OSError:
        pass
    manifest["finished"] = last or now_iso()
    manifest["stopped_reason"] = manifest.get("stopped_reason") or "interrupted"
    write_json(run_dir / "run.json", manifest)


def active_run() -> str | None:
    from .util import read_json
    for base in (config.RUNS_DIR, getattr(config, "SCOUTS_DIR", None),
                 getattr(config, "SPECIAL_DIR", None),
                 getattr(config, "PRIVATE_RUNS_DIR", None)):
        if not base or not base.is_dir():
            continue
        for run_dir in sorted(p for p in base.iterdir() if p.is_dir()):
            manifest = read_json(run_dir / "run.json", {})
            if manifest and not manifest.get("finished"):
                if _owner_gone(manifest):
                    _close_orphan(run_dir, manifest)
                    continue
                return run_dir.name
    return None


def _window_limited() -> dict[str, dict[str, str]]:
    from .util import read_json
    out: dict[str, dict[str, str]] = {}
    if not config.RUNS_DIR.is_dir():
        return {}
    for mfile in config.RUNS_DIR.glob("*/*/*/metrics.json"):
        d = read_json(mfile, {})
        if d.get("status") != "error":
            continue
        atts = d.get("attempts") or [{}]
        if atts[0].get("error_kind") == "rumination_spiral":
            reason = "silence"
        elif atts[-1].get("error_kind") == "timeout":
            reason = "timeout"
        else:
            continue
        model, task = mfile.parents[1].name, mfile.parent.name
        cur = out.setdefault(model, {})
        if cur.get(task) != "silence":
            cur[task] = reason
    return out


def spiral_matrix() -> dict[str, list[str]]:
    return {m: sorted(t) for m, t in sorted(_window_limited().items())}


def window_reasons() -> dict[str, dict[str, str]]:
    return _window_limited()


_WINDOW_NEED: dict | None = None


def measured_window_need(model: str, task: str) -> float | None:
    global _WINDOW_NEED
    if _WINDOW_NEED is None:
        import re
        from .util import read_json
        need: dict = {}
        base = getattr(config, "SPECIAL_DIR", None)
        if base and base.is_dir():
            probe_runs = {rj.parent.name for rj in base.glob("*/run.json")
                          if re.search(r"spiral@\d+s",
                                       read_json(rj, {}).get("tag") or "")}
            for mfile in base.glob("*/*/*/metrics.json"):
                if mfile.parents[2].name not in probe_runs:
                    continue
                d = read_json(mfile, {})
                ftm = next((a.get("first_text_ms")
                            for a in (d.get("attempts") or [])
                            if a.get("first_text_ms") is not None), None)
                if ftm is None:
                    continue
                key = (mfile.parents[1].name, mfile.parent.name)
                need[key] = max(need.get(key, 0.0), ftm / 1000)
        _WINDOW_NEED = need
    return _WINDOW_NEED.get((model, task))


def _same_delivery(m: Model, used: dict, want: dict) -> bool | None:
    """True when a result's recorded sampling reached the model the same way the
    current config would: keys the route never accepted, or sampling the model
    ignores entirely, change nothing about the result. None means OpenRouter
    capability data is missing, so equivalence cannot be verified."""
    if used == want or not m.sampling_settable:
        return True
    if used in (m.sampling_equivalent or []):
        return True
    from .catalog import is_openrouter, route_params
    allowed = route_params(m, fetch=False)
    if allowed is None:
        return None if is_openrouter(m) else False
    keep = lambda d: {k: v for k, v in d.items() if k in allowed}
    return keep(used) == keep(want)


def sampling_drift(models=None, *, runs=None) -> dict[str, dict]:
    from .registry import load_models
    from .tasks import load_tasks
    from .util import read_json
    models = models or load_models(include_disabled=True)
    tasks = {t.id: t for t in load_tasks()}
    newest: dict[tuple, dict] = {}
    if runs is not None:
        for run in runs:
            for result in run["results"]:
                newest[result["model"], result["task"]] = result
    elif config.RUNS_DIR.is_dir():
        for mfile in sorted(config.RUNS_DIR.glob("*/*/*/metrics.json")):
            key = (mfile.parents[1].name, mfile.parent.name)
            if key[1] in tasks:
                newest[key] = read_json(mfile, {})
    out = {}
    for m in models:
        mismatch, unverified, current = [], 0, 0
        for tid, task in tasks.items():
            d = newest.get((m.name, tid))
            if d is None:
                continue
            used = d.get("sampling_used")
            if used is None:
                unverified += 1
                continue
            same = _same_delivery(m, used, m.sampling_payload(task.category))
            if same is None:
                unverified += 1
            elif same:
                current += 1
            else:
                mismatch.append(tid)
        out[m.name] = {"mismatch": len(mismatch),
                       "mismatch_tasks": sorted(mismatch),
                       "unverified": unverified, "current": current,
                       "total": len(mismatch) + unverified + current}
    return out


def turns_matrix() -> dict[str, list[str]]:
    from .util import read_json
    from . import assess
    thr = assess.load_cfg().get("pass_threshold", 0.8)
    out: dict[str, set] = {}
    if not config.RUNS_DIR.is_dir():
        return {}
    for mfile in config.RUNS_DIR.glob("*/*/*/metrics.json"):
        d = read_json(mfile, {})
        if d.get("status") != "max_turns":
            continue
        sc = read_json(mfile.parent / "score.json", {})
        score = sc.get("score")
        if sc.get("status") == "scored" and score is not None and score >= thr:
            continue
        out.setdefault(mfile.parents[1].name, set()).add(mfile.parent.name)
    return {m: sorted(t) for m, t in sorted(out.items())}


BUDGET_MUTE_TOKENS = 64
BUDGET_CEILING_FRAC = 0.9


def budget_matrix() -> dict[str, list[str]]:
    from .util import read_json
    out: dict[str, set] = {}
    if not config.RUNS_DIR.is_dir():
        return {}
    caps = _model_caps()
    run_caps: dict = {}
    for mfile in config.RUNS_DIR.glob("*/*/*/metrics.json"):
        model = mfile.parents[1].name
        run_dir = mfile.parents[2]
        if run_dir not in run_caps:
            run_caps[run_dir] = read_json(run_dir / "run.json",
                                          {}).get("model_sampling") or {}
        cap = ((run_caps[run_dir].get(model) or {}).get("max_tokens")
               or caps.get(model))
        vis = _visible_answer(mfile, cap)
        if vis is not None and vis <= BUDGET_MUTE_TOKENS:
            out.setdefault(model, set()).add(mfile.parent.name)
    return {m: sorted(t) for m, t in sorted(out.items())}


def _model_caps() -> dict[str, int]:
    from .registry import load_models
    try:
        return {m.name: m.max_tokens for m in load_models(include_disabled=True)}
    except Exception:
        return {}


def _visible_answer(mfile, cap: int | None = None) -> int | None:
    from .util import read_json
    d = read_json(mfile, {})
    best = None
    for a in (d.get("attempts") or []):
        if a.get("error_kind") != "runaway":
            continue
        out, rz = a.get("tokens_out"), a.get("reasoning_tokens")
        if out is None or rz is None or out <= 0:
            continue
        if cap and out < cap * BUDGET_CEILING_FRAC:
            continue
        v = out - rz
        best = v if best is None else max(best, v)
    return best


def budget_reasons() -> dict[str, dict[str, str]]:
    from .util import read_json
    out: dict[str, dict[str, str]] = {}
    matrix = budget_matrix()
    if not matrix:
        return {}
    for mfile in config.RUNS_DIR.glob("*/*/*/metrics.json"):
        model, task = mfile.parents[1].name, mfile.parent.name
        if task not in matrix.get(model, []):
            continue
        vis = _visible_answer(mfile)
        if vis is None:
            continue
        d = read_json(mfile, {})
        cap = max((a.get("tokens_out") or 0) for a in (d.get("attempts") or []))
        out.setdefault(model, {})[task] = f"{vis} of {cap:,} tokens went to output"
    return out


class UsageLimitReached(Exception):
    def __init__(self, reset_at: float | None = None, reset_hint: str = ""):
        super().__init__("claude subscription usage limit reached")
        self.reset_at = reset_at
        self.reset_hint = reset_hint


class RequestRejected(Exception):

    def __init__(self, message: str, kind: str = "request_rejected") -> None:
        super().__init__(message)
        self.kind = kind


class RateLimited(Exception):
    def __init__(self, message: str = "", retry_after: float | None = None):
        super().__init__(message or "provider rate limit")
        self.detail = message
        self.retry_after = retry_after


RATE_LIMIT_STREAK = 3

SYSTEM_PROMPT = (
    "You are being evaluated by an automated benchmark harness. "
    "Solve the task exactly as instructed. Follow output format requirements precisely."
)

AGENT_SYSTEM_PROMPT = (
    "You are being evaluated by an automated benchmark harness. You have a private "
    "workspace directory and tools to list, read, write and run files in it. "
    "Work step by step: inspect the workspace, make your changes, and run your code "
    "to verify it before finishing. When everything works, reply with a short summary "
    "and no further tool calls."
)


def single_prompt(task):
    instructions = {"pytest": config.CODE_INSTRUCTION, "webapp": config.HTML_INSTRUCTION,
                    "answer": config.ANSWER_INSTRUCTION}
    return task.prompt + instructions.get(getattr(task, "scoring_type", None), "")


def initial_request(task, agent):
    return {"messages": [{"role": "system", "content": AGENT_SYSTEM_PROMPT if agent else SYSTEM_PROMPT},
                         {"role": "user", "content": task.prompt if agent else single_prompt(task)}],
            "tools": [{"type": "function", "function": tool} for tool in TOOL_DEFS] if agent else []}


def _cli_effort_default() -> str | None:
    from pathlib import Path as _P
    import json as _json
    import os as _os
    env = _os.environ.get("CLAUDE_EFFORT_LEVEL")
    if env:
        return env
    for cand in (config.ROOT / ".claude" / "settings.json",
                 _P.home() / ".claude" / "settings.json"):
        try:
            d = _json.loads(cand.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        lvl = d.get("effortLevel")
        if lvl:
            return str(lvl)
    return None


def new_run_id() -> str:
    return datetime.now().strftime("%Y-%m-%d_%H%M%S")


def new_run_ids(n: int, base: Path | None = None) -> list[str]:
    from datetime import timedelta
    base = base or config.RUNS_DIR
    out: list[str] = []
    t = datetime.now()
    while len(out) < max(1, n):
        rid = t.strftime("%Y-%m-%d_%H%M%S")
        if rid not in out and not (base / rid).exists():
            out.append(rid)
        t += timedelta(seconds=1)
    return out


def env_snapshot() -> dict:
    import platform
    import subprocess
    env = {"os": platform.platform(), "python": platform.python_version()}
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
             "--format=csv,noheader"],
            capture_output=True, text=True, encoding="utf-8", timeout=10)
        if out.returncode == 0 and out.stdout.strip():
            env["gpu"] = out.stdout.strip().splitlines()[0]
    except (OSError, subprocess.TimeoutExpired):
        pass
    return env


def _attempt_note(task: Task, n: int, rec: dict, then: str) -> str:
    secs = (f" after {rec['total_ms'] / 1000:.0f}s" if rec.get("total_ms") else "")
    toks = (f", {rec['tokens_out']:,} tokens out" if rec.get("tokens_out") else "")
    why = str(rec.get("error") or "").split(" - ")[0].split(";")[0][:140]
    nxt = (f" (attempt {n + 1} of {task.max_retries + 1})"
           if then == "retrying" else "")
    return (f"   {task.id}: attempt {n} failed [{rec.get('error_kind')}]{secs}{toks}"
            f" - {why} -> {then}{nxt}")


class TaskRunner:
    def __init__(self, run_dir: Path, model: Model, adapter: BaseAdapter,
                 cancel=None):
        self.run_dir = run_dir
        self.model = model
        self.adapter = adapter
        self.weights = None
        self.weight_pin = None
        self.cancel = cancel
        self.progress = None

    def _say(self, msg: str) -> None:
        say = getattr(self, "progress", None)
        if say:
            try:
                say(msg)
            except Exception:
                pass

    def _cancelled(self) -> bool:
        return self.cancel is not None and self.cancel.is_set()


    def _task_dir(self, task: Task) -> Path:
        d = self.run_dir / self.model.name / task.id
        d.mkdir(parents=True, exist_ok=True)
        return d

    def _log(self, task_dir: Path, event: str, data: dict) -> None:
        append_jsonl(task_dir / "transcript.jsonl", {"ts": now_iso(), "event": event, **data})

    def warm_up(self, preload_ms: float | None = None,
                unloaded_others: bool = False,
                model_info: dict | None = None) -> dict:
        t0 = now_ms()
        try:
            self.adapter.chat([{"role": "user", "content": "Reply with exactly: OK"}],
                              timeout_s=max(300, config.DEFAULT_REQUEST_TIMEOUT_S))
            err = None
        except AdapterError as e:
            err = str(e)
        ping_ms = round(now_ms() - t0, 1)
        meta = {**({"weights": self.weights} if self.weights else {}),
                "cold_start_ms": round(preload_ms, 1) if preload_ms else ping_ms,
                "preload_ms": round(preload_ms, 1) if preload_ms else None,
                "warm_ping_ms": ping_ms,
                "unloaded_others": unloaded_others,
                "warmup_error": err,
                "model_info": model_info,
                "local": self.model.local, "timestamp": now_iso()}
        write_json(self.run_dir / self.model.name / "model_meta.json", meta)
        return meta


    def _attempt(self, task_dir: Path, messages: list[dict], system: str,
                 tools: list[dict] | None, timeout_s: int, n: int,
                 max_tokens=None, can_retry=False) -> tuple[ChatResult | None, dict]:
        override = {"max_tokens": max_tokens} if max_tokens is not None else {}
        self._log(task_dir, "request", {
            **override, "attempt": n, "n_messages": len(messages),
            "roles": [m["role"] for m in messages],
            "messages": messages[-1:]})
        rec: dict = {"n": n, "t_start": now_iso()}
        if isinstance(self.adapter, OpenAICompatAdapter) and self.adapter.direct_openai:
            rec["endpoint"] = "responses" if tools else "chat/completions"
        if max_tokens is not None:
            rec["max_tokens_used"] = max_tokens
        try:
            if tools and self.model.is_cli:
                from .adapters import cli_tool_turn
                res = cli_tool_turn(self.adapter, messages, system, tools, timeout_s)
            else:
                res = self.adapter.chat(messages, system=system, tools=tools, timeout_s=timeout_s, **override)
        except AdapterError as e:
            rec.update({"error": str(e), "error_kind": e.kind,
                        "retryable": e.retryable, "reset_at": e.reset_at,
                        "reset_hint": e.reset_hint,
                        "retry_after": getattr(e, "retry_after", None),
                        "total_ms": None,
                        "ttft_ms": None, "tokens_in": None, "tokens_out": None})
            if (can_retry and max_tokens is None and e.kind == "api"
                    and isinstance(self.adapter, OpenAICompatAdapter)):
                room = self.adapter.reservation_retry(str(e))
                if room is not None:
                    rec.update(retryable=True, reservation_retry_tokens=room)
            if e.identity:
                rec["identity"] = e.identity
            if e.stream:
                rec["stream"] = e.stream
            if e.stream_fallback:
                rec["stream_fallback"] = True
            if e.provider_failure:
                rec["provider_failure"] = True
            self._log(task_dir, "error", {"attempt": n, "kind": e.kind,
                                          **({"provider_failure": True} if e.provider_failure else {}),
                                          "retryable": rec["retryable"],
                                          "message": str(e),
                                          **({"identity": e.identity} if e.identity else {}),
                                          **({"stream": e.stream}
                                             if e.stream else {})})
            return None, rec
        rec.update({
            "error": None, "error_kind": None,
            "total_ms": round(res.total_ms, 1),
            "ttft_ms": round(res.ttft_ms, 1) if res.ttft_ms is not None else None,
            "first_text_ms": (round(res.first_text_ms, 1)
                              if res.first_text_ms is not None else None),
            "tokens_in": res.tokens_in, "tokens_out": res.tokens_out,
            "cache_read_tokens": res.cache_read_tokens,
            "cache_write_tokens": res.cache_write_tokens,
            "reasoning_tokens": res.reasoning_tokens,
            "stop_reason": res.stop_reason,
            "over_cap_tokens": res.over_cap_tokens,
            "cost_usd": res.cost_usd, "served_by": res.served_by,
            **({"identity": res.identity} if res.identity else {}),
            "tool_attempts": res.tool_attempts,
            **({"stream_fallback": True} if getattr(res, "stream_fallback", False) else {}),
            **({"timings": res.timings} if getattr(res, "timings", None) else {}),
        })
        self._log(task_dir, "response", {
            "attempt": n, "text": res.text, "stop_reason": res.stop_reason,
            "tokens_in": res.tokens_in, "tokens_out": res.tokens_out,
            "reasoning_tokens": res.reasoning_tokens,
            "total_ms": rec["total_ms"], "ttft_ms": rec["ttft_ms"],
            "cost_usd": res.cost_usd, "served_by": res.served_by,
            **({"identity": res.identity} if res.identity else {}),
            "tool_calls": [{"id": tc.id, "name": tc.name, "args": tc.args}
                           for tc in res.tool_calls],
        })
        return res, rec

    def _chat_with_retries(self, task_dir: Path, task: Task, messages: list[dict],
                           system: str, tools: list[dict] | None,
                           attempts: list[dict],
                           validate=None, deadline=None) -> ChatResult | None:
        runaway_retries = 0
        max_tokens = None
        for n in range(1, task.max_retries + 2):
            if self._cancelled():
                return None
            timeout = task.timeout_s
            if deadline is not None:
                timeout = min(timeout, deadline - time.monotonic())
                if timeout <= 0:
                    return None
            res, rec = self._attempt(task_dir, messages, system, tools, timeout,
                                     len(attempts) + 1, max_tokens, n <= task.max_retries)
            attempts.append(rec)
            rec["retry_index"] = n - 1
            last_try = n == task.max_retries + 1
            if res is None:
                if rec.get("reservation_retry_tokens"):
                    max_tokens = rec["reservation_retry_tokens"]
                    self._say(_attempt_note(task, n, rec, f"retrying with {max_tokens:,} output tokens"))
                    continue
                if rec.get("retryable") and rec.get("error_kind") != "usage_limit":
                    self._say(_attempt_note(task, n, rec,
                                            "giving up" if last_try else "retrying"))
                elif rec.get("error_kind") != "usage_limit":
                    self._say(_attempt_note(task, n, rec, "not retryable, giving up"))
                if rec.get("error_kind") == "usage_limit":
                    raise UsageLimitReached(rec.get("reset_at"),
                                            rec.get("reset_hint", ""))
                if not rec.get("retryable"):
                    if rec.get("error_kind") in ("request_rejected", "auth", "cli_identity", "tools_rejected",
                                                "infra", "tool_use"):
                        raise RequestRejected(str(rec.get("error") or "")[:300],
                                              rec.get("error_kind"))
                    return None
                if rec.get("error_kind") == "rate_limit":
                    if last_try:
                        break
                    wait = rec.get("retry_after") or min(10 * (2 ** (n - 1)), 60)
                    if deadline is not None:
                        wait = min(wait, max(0, deadline - time.monotonic()))
                    self._log(task_dir, "rate_limit",
                              {"attempt": n, "waiting_s": round(wait, 1)})
                    if self.cancel is not None:
                        if self.cancel.wait(min(wait, 120)):
                            raise RateLimited(str(rec["error"]), wait)
                    else:
                        time.sleep(min(wait, 120))
                else:
                    pause = min(2 ** n, 15)
                    if deadline is not None:
                        pause = min(pause, max(0, deadline - time.monotonic()))
                    time.sleep(pause)
                continue
            if validate:
                problem = validate(res)
                if problem:
                    runaway = res.stop_reason == "length"
                    rec["error"] = problem
                    rec["error_kind"] = "runaway" if runaway else "format"
                    self._log(task_dir, "format_error",
                              {"message": problem, "runaway": runaway})
                    if runaway:
                        runaway_retries += 1
                        if runaway_retries > 1:
                            self._say(_attempt_note(task, n, rec, "giving up"))
                            return None
                    self._say(_attempt_note(task, n, rec,
                                            "giving up" if last_try else "retrying"))
                    continue
            return res
        last = attempts[-1] if attempts else {}
        if last.get("error_kind") == "rate_limit":
            raise RateLimited(str(last.get("error") or "")[:200],
                              last.get("retry_after"))
        if last.get("error_kind") in ("request_rejected", "auth", "infra", "tools_rejected"):
            raise RequestRejected(str(last.get("error") or "")[:300],
                                  last.get("error_kind"))
        return None


    def run_task(self, task: Task) -> dict:
        route = self.model.for_task(task.id)
        if route is not self.model:
            self._say(f"{task.id} · {self.model.paid_task_note}")
            routed = TaskRunner(self.run_dir, route, make_adapter(route), cancel=self.cancel)
            routed.progress = self.progress
            return routed.run_task(task)
        self.adapter.task_category = task.category
        task_dir = self._task_dir(task)
        workspace = task_dir / "workspace"
        from .util import robust_rmtree
        if not robust_rmtree(workspace):
            raise RuntimeError(f"workspace locked, cannot reset: {workspace}")
        workspace.mkdir(parents=True)
        if task.setup_dir:
            shutil.copytree(task.setup_dir, workspace, dirs_exist_ok=True)

        started = now_iso()
        t0 = now_ms()
        attempts: list[dict] = []
        turns = 0
        status = "ok"
        response_text = ""

        if task.tier >= 2 and (self.model.is_cli or self.model.supports_tools):
            turns, response_text, status = self._run_agentic(task, task_dir, workspace, attempts)
        else:
            response_text, status = self._run_single(task, task_dir, workspace, attempts)
            turns = 1

        wall_ms = now_ms() - t0
        if getattr(self, "gpu_sampler", None):
            self.task_window = self.gpu_sampler.window(self.sample_mark)
        if self.weights:
            from . import lmstudio
            from .quantization import WeightError
            try:
                loader = self.adapter.runtime if self.model.runtime != "default" else lmstudio
                self.actual_after = loader.verified_info(
                    self.model, self.weights["instance"], self.weight_pin).get("actual", {})
            except (WeightError, OSError) as exc:
                self._log(task_dir, "weight_mismatch", {"error": str(exc)})
                raise RequestRejected(str(exc), "weight_mismatch") from exc
        reason = None
        if never_reached_provider(attempts):
            reason = "connect"
        elif provider_failure_only(attempts):
            reason = "provider_failure"
        if reason:
            score = {"status": "unscored", "score": None,
                     "summary": "No model answer delivered due to endpoint errors"}
            (task_dir / "score.json").unlink(missing_ok=True)
            _record_dropped(self.run_dir, self.model.name, task.id, reason)
            self._say(f"{task.id}: UNSCORED ({reason}) — remains in Gaps")
        else:
            score = self._score(task, workspace, response_text, status)
            write_json(task_dir / "score.json", score)

        tokens_in = _sum_tokens(attempts, "tokens_in")
        tokens_out = _sum_tokens(attempts, "tokens_out")
        reasoning_tokens = _sum_tokens(attempts, "reasoning_tokens")
        cache_read = _sum_tokens(attempts, "cache_read_tokens")
        cache_write = _sum_tokens(attempts, "cache_write_tokens")
        per_attempt = [
            a.get("cost_usd") if a.get("cost_usd") is not None
            else self.model.cost_usd(a.get("tokens_in"), a.get("tokens_out"),
                                     a.get("cache_read_tokens"),
                                     a.get("cache_write_tokens"))
            for a in attempts]
        known = [c for c in per_attempt if c is not None]
        cost_usd = sum(known) if known \
            else self.model.cost_usd(tokens_in, tokens_out, cache_read, cache_write)
        cost_source = ("billed" if any(a.get("cost_usd") is not None
                                       for a in attempts) else "list")
        served_by = sorted({a["served_by"] for a in attempts
                            if a.get("served_by")})
        metrics = {
            "run_id": self.run_dir.name, "model": self.model.name,
            **({"route_model": self.model.model, "pricing_endpoint": self.model.pricing_endpoint}
               if "openrouter.ai" in (self.model.base_url or "") else {}),
            **({"weights": self.weights} if self.weights else {}),
            "task": task.id, "task_hash": task.content_hash,
            "category": task.category, "tier": task.tier,
            "started": started, "finished": now_iso(),
            "status": status,
            "failure_mode": reason or _failure_mode(attempts, status),
            "wall_ms": round(wall_ms, 1),
            "turns": turns,
            "agent_harness": "workspace-tools-v2" if task.tier >= 2 else None,
            **({"cli_tool_parser": 2} if task.tier >= 2 and self.model.is_cli else {}),
            "attempts": attempts,
            "n_attempts": len(attempts),
            "n_retries": max(0, len(attempts) - turns),
            "tokens_in": tokens_in, "tokens_out": tokens_out,
            "cache_read_tokens": cache_read, "cache_write_tokens": cache_write,
            "reasoning_tokens": reasoning_tokens,
            "sampling_used": self.model.sampling_payload(task.category),
            "sampling_profile": self.model.resolved_sampling(task.category)[1],
            **profiles.effort_record(self.model),
            "effort_used": (self.model.effort_as_tested
                            if self.model.effort_settable else None),
            "thinking_off": self.model.thinking_off or None,
            "cost_usd": cost_usd, "cost_source": cost_source,
            "served_by": served_by or None,
        }
        throughput.refresh(metrics)
        write_json(task_dir / "metrics.json", metrics)
        return metrics

    def _run_single(self, task: Task, task_dir: Path, workspace: Path,
                    attempts: list[dict]) -> tuple[str, str]:
        prompt = single_prompt(task)
        validate = None
        if task.scoring_type == "pytest":
            validate = lambda r: (None if scoring.extract_code_block(r.text)
                                  else "no python code block in response")
        elif task.scoring_type == "webapp":
            validate = lambda r: (None if scoring.extract_html_block(r.text)
                                  else "no html code block in response")
        elif task.scoring_type == "answer":
            validate = lambda r: (None if scoring.extract_answer(r.text)
                                  else "no ANSWER: line in response")
        elif task.scoring_type == "response":
            validate = lambda r: (None if (r.text or "").strip()
                                  else "empty response")

        res = self._chat_with_retries(task_dir, task, [{"role": "user", "content": prompt}],
                                      SYSTEM_PROMPT, None, attempts, validate)
        if res is None:
            return "", "error"
        if task.scoring_type == "pytest":
            code = scoring.extract_code_block(res.text)
            if code:
                (workspace / "solution.py").write_text(code, encoding="utf-8")
        elif task.scoring_type == "webapp":
            html_doc = scoring.extract_html_block(res.text)
            if html_doc:
                (workspace / "app.html").write_text(html_doc, encoding="utf-8")
        elif task.scoring_type == "response":
            (workspace / "response.txt").write_text(res.text, encoding="utf-8")
        return res.text, "ok"

    def _run_agentic(self, task: Task, task_dir: Path, workspace: Path,
                     attempts: list[dict]) -> tuple[int, str, str]:
        messages: list[dict] = [{"role": "user", "content": task.prompt}]
        turns = 0
        last_text = ""
        deadline = time.monotonic() + task.timeout_s if self.model.is_cli else None
        for _ in range(task.max_turns):
            if self._cancelled():
                return turns, last_text, "error"
            res = self._chat_with_retries(task_dir, task, messages,
                                          AGENT_SYSTEM_PROMPT, TOOL_DEFS, attempts,
                                          deadline=deadline)
            if res is None:
                return turns, last_text, "error"
            turns += 1
            last_text = res.text or last_text
            if self.model.is_cli and res.tool_format_error:
                problem = res.tool_format_error
                attempts[-1].update(error=problem, error_kind="tool_format")
                self._log(task_dir, "format_error", {"message": problem, "turn": turns})
                self._say(f"[{self.model.name}] {task.id}: invalid CLI tool format on turn {turns}: {problem}")
                messages.extend([{"role": "assistant", "content": res.text},
                                 {"role": "user", "content": f"No actions ran ({problem}). "
                                  'Return only {"calls": [...]} or {"done": "summary"}.'}])
                continue
            if not res.tool_calls:
                return turns, last_text, "ok"
            messages.append({"role": "assistant", "content": "" if self.model.is_cli else res.text,
                             "tool_calls": [{"id": tc.id, "name": tc.name, "args": tc.args}
                                            for tc in res.tool_calls]})
            if getattr(res, "continuation", None):
                messages[-1]["continuation"] = res.continuation
            results = []
            for tc in res.tool_calls:
                if self._cancelled() or (deadline is not None and time.monotonic() >= deadline):
                    return turns, last_text, "error"
                output = execute_tool(workspace, tc.name, tc.args, deadline=deadline)
                self._log(task_dir, "tool_result",
                          {"tool": tc.name, "args": tc.args, "output": output})
                results.append({"id": tc.id, "name": tc.name, "output": output})
            messages.append({"role": "tool_results", "results": results})
        return turns, last_text, "max_turns"

    def _score(self, task: Task, workspace: Path, response_text: str, status: str) -> dict:
        if status == "error":
            return {"status": "scored", "score": 0.0, "scored_by": "harness",
                    "summary": "run failed (all attempts errored)", "timestamp": now_iso()}
        st = task.scoring_type
        if st in ("pytest", "webapp", "response"):
            return scoring.run_pytest_checker(task, workspace)
        if st == "answer":
            return scoring.score_answer(task, response_text)
        return scoring.pending_manual()


NEVER_REACHED_KINDS = ("connect",)


def provider_failure_only(attempts):
    """Only confirmed endpoint failures, with no successful or model-failed attempt."""
    return any(a.get("provider_failure") for a in attempts) and all(
        a.get("error") and (a.get("provider_failure") or never_reached_provider([a]))
        for a in attempts)


def never_reached_provider(attempts: list[dict]) -> bool:
    if not attempts:
        return False
    errs = [a for a in attempts if a.get("error")]
    if len(errs) != len(attempts):
        return False
    if any(a.get("tokens_in") or a.get("tokens_out") for a in attempts):
        return False
    return all(a.get("error_kind") in NEVER_REACHED_KINDS for a in errs)


def _sum_tokens(attempts: list[dict], key: str) -> int | None:
    vals = [a[key] for a in attempts if a.get(key) is not None]
    return sum(vals) if vals else None


def _failure_mode(attempts: list[dict], status: str) -> str | None:
    if status == "max_turns":
        return "max_turns"
    if not attempts:
        return None
    last = attempts[-1]
    if last.get("error_kind") == "repetition_loop":
        return "repetition_loop"
    if last.get("error_kind") == "runaway":
        return "runaway"
    if last.get("error_kind") == "timeout":
        return "timeout"
    if last.get("error_kind"):
        return "error"
    return None


_CTX_CHUNK = 16384


def _ctx_bucket(need: int) -> int:
    import math
    return max(_CTX_CHUNK, math.ceil(need / _CTX_CHUNK) * _CTX_CHUNK)


def context_buckets(model: Model, tasks: list[Task], fit: dict | None = None) -> list[tuple]:
    cap = model.context_length or (fit or {}).get("max_context") or 0
    rows = (fit or {}).get("tasks") or {}
    groups: dict[int, list] = {}
    for t in tasks:
        need = (rows[t.id]["need"] + 1024 if t.id in rows
                else len(t.prompt) // 3 + model.max_tokens + 1024)
        ctx = _ctx_bucket(max(need, 4096))
        if cap:
            ctx = min(ctx, cap)
        groups.setdefault(ctx, []).append(t)
    return [(c, sorted(groups[c], key=lambda t: t.id)) for c in sorted(groups)]


_VRAM_MB_CACHE = "unset"
_GPU_NAME = None


def _gpu_vram_mb():
    global _VRAM_MB_CACHE, _GPU_NAME
    if _VRAM_MB_CACHE != "unset":
        return _VRAM_MB_CACHE
    import subprocess
    val = None
    try:
        r = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, encoding="utf-8", timeout=10)
        if r.returncode == 0 and r.stdout.strip():
            name, capacity = r.stdout.strip().splitlines()[0].rsplit(",", 1)
            val = int(capacity.strip())
            _GPU_NAME = name.strip()
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        val = None
    _VRAM_MB_CACHE = val
    return val


def _load_footprint(model, vram_mb):
    from .registry import load_models
    fp = gguf.footprint(getattr(model, "weight_id", model.model))
    if not fp:
        return None
    return vram.calibrated(model, fp, _GPU_NAME, vram_mb,
                           lambda: load_models(include_disabled=True),
                           lambda name: vram.records(name, config.RUNS_DIR))


def gpu_budget(model, context, history=None, models=None):
    """Return the planner's usable bytes and evidence for the largest Run-page window."""
    capacity = _gpu_vram_mb()
    if not capacity or not context:
        return None, None
    if history is None:
        fp = _load_footprint(model, capacity)
    else:
        fp = gguf.footprint(model.weight_id)
        if fp:
            fp = vram.calibrated(model, fp, _GPU_NAME, capacity, lambda: models or [],
                                 lambda name: history.get(name, []))
    if not fp:
        return None, None
    ctx = _ctx_bucket(context["largest_need"] + 1024)
    cap = model.context_length or context.get("max_context")
    if cap:
        ctx = min(ctx, cap)
    estimate = _vram_estimate(fp, ctx, capacity)
    if context.get("too_big"):
        estimate["status"] = "Insufficient context"
    elif context.get("no_room"):
        estimate["status"] += " · reduced output room"
    return max(0, capacity - estimate["reserve_mib"]) * 1024**2, estimate


def _bucket_offload(fp: dict | None, ctx: int, vram_mb) -> str:
    if not fp or not vram_mb:
        return "auto"
    return _vram_estimate(fp, ctx, vram_mb)["offload"]


def _log_context_plan(model: Model, tasks: list[Task], fit: dict, progress) -> None:
    from .ctxfit import describe
    mx, rows = fit.get("max_context"), fit.get("tasks") or {}
    src = f" ({fit['max_source']})" if fit.get("max_source") else ""
    big = max(rows.items(), key=lambda kv: kv[1]["need"], default=None)
    head = (f"[{model.name}] context: max {mx:,}{src}" if mx
            else f"[{model.name}] context: max unknown")
    if big:
        head += f"; largest task {display_id(big[0])} · {describe(big[1], mx)}"
    progress(head)
    for tid, row in sorted(rows.items(), key=lambda kv: -kv[1]["need"]):
        if row["verdict"] in ("too-big", "no-room", "tight"):
            progress(f"[{model.name}]   {display_id(tid)}: {describe(row, mx)}")


def _record_context(task_dir: Path, m: dict, fit: dict | None, task_id: str,
                    loaded: int | None) -> None:
    from .ctxfit import rejected_input
    from .util import read_json
    row = ((fit or {}).get("tasks") or {}).get(task_id)
    if not m:
        return
    path = task_dir / "metrics.json"
    disk = read_json(path, {})
    if "hardware" in m:
        loaded = m["hardware"]["actual"].get("context_length")
        if disk:
            disk["hardware"] = m["hardware"]
            if not row:
                write_json(path, disk)
    if not row:
        return
    actual = next((a.get("tokens_in") for a in m.get("attempts") or []
                   if a.get("tokens_in")), None)
    if not actual:
        actual = rejected_input(m.get("attempts") or [])
    m["context"] = {"predicted_input": row["input"], "needed": row["need"],
                    "basis": row["basis"], "source": row.get("source"),
                    "verdict": row["verdict"],
                    "loaded": loaded, "model_max": fit.get("max_context"),
                    "model_max_source": fit.get("max_source") or None,
                    "actual_input": actual if m.get("turns") == 1 else None,
                    "first_turn_input": (m.get("attempts") or [{}])[0].get("tokens_in")}
    if disk:
        disk["context"] = m["context"]
        write_json(path, disk)


def _start_ctx(fit: dict | None, task_id: str) -> str:
    from .ctxfit import tok
    row = ((fit or {}).get("tasks") or {}).get(task_id)
    if not row:
        return ""
    flag = "" if row["verdict"] == "fits" else f" [{row['verdict']}]"
    source = f" · {row['source']}" if row.get("source") else ""
    return f", ~{tok(row['input'])} tokens in{source}{flag}"


def _forecast_warning(previous, current, forecast):
    if forecast > 0 and previous <= forecast < current:
        return (f"Recorded API cost ${current:,.4f} exceeded the per-run forecast "
                f"of ${forecast:,.4f}. Only the configured spend guard can stop a run on cost.")
    return ""


def _context_str(c: dict | None) -> str:
    if not c:
        return ""
    from .ctxfit import tok
    s = f", ctx in ~{tok(c['predicted_input'])} pred"
    if c.get("source"):
        s += f" ({c['source']})"
    if c.get("actual_input"):
        s += f" / {c['actual_input']:,} actual"
    elif c.get("first_turn_input"):
        s += f" / {c['first_turn_input']:,} actual first turn"
    if c.get("loaded"):
        s += f" · loaded {c['loaded']:,}"
    if c.get("model_max"):
        s += f" · max {c['model_max']:,}"
    if c["verdict"] != "fits":
        s += f" [{c['verdict']}]"
    return s


def load_plan(model: Model, tasks: list[Task], footprint=None, vram_mb=None,
              fit: dict | None = None) -> list[tuple]:
    buckets = context_buckets(model, tasks, fit)
    max_tasks, max_ctx, groups = [], 0, []
    for ctx, g in buckets:
        if _bucket_offload(footprint, ctx, vram_mb) == "max":
            max_tasks += g
            max_ctx = max(max_ctx, ctx)
        else:
            groups.append((ctx, "auto", g))
    if max_tasks:
        groups.append((max_ctx, "max", sorted(max_tasks, key=lambda t: t.id)))
    groups.sort(key=lambda x: x[0])
    return groups


def _stamp_load_plan(meta_path, plan: list[tuple], fp=None, vram_mb=None, loads=None) -> None:
    from .util import read_json
    meta = read_json(meta_path, {})
    if not meta:
        return
    meta["parallel_predictions"] = 1
    meta["load_strategy"] = ("grouped-context" if len(plan) > 1
                             else "single-context")
    meta["context_groups"] = [{"ctx": c, "gpu": off, "n_tasks": len(g)}
                              for c, off, g in plan]
    if fp:
        meta["gguf_bytes"] = fp.get("gguf_bytes")
        if vram_mb:
            for group in meta["context_groups"]:
                group["estimate"] = _vram_estimate(fp, group["ctx"], vram_mb)
    for group in meta["context_groups"]:
        group.update((loads or {}).get(group["ctx"], {}))
    write_json(meta_path, meta)


def run_model(run_dir: Path, model: Model, tasks: list[Task], progress=print,
              manage_memory: bool = True, cancel=None, spend=None,
              predicted=None) -> None:
    run_model_cycles([run_dir], model, tasks, progress, manage_memory, cancel,
                     spend=spend, predicted=predicted)


_MANIFEST_LOCK = threading.Lock()


def _stop_all(run_dirs, model_name: str, reason: str,
              extra: dict | None = None) -> None:
    from .util import read_json
    with _MANIFEST_LOCK:
        for rd in run_dirs:
            mani_path = rd / "run.json"
            mani = read_json(mani_path, {})
            if not mani:
                continue
            mani["stopped_reason"] = reason
            for k, v in (extra or {}).items():
                mani[k] = v
            mani.setdefault("stopped_models", [])
            if model_name not in mani["stopped_models"]:
                mani["stopped_models"].append(model_name)
            write_json(mani_path, mani)


def run_model_cycles(run_dirs: list[Path], model: Model, tasks: list[Task],
                     progress=print, manage_memory: bool = True,
                     cancel=None, spend=None, predicted=None) -> None:
    from . import budget
    from .util import read_json
    from .quantization import WeightError, check_pin, pin_fields
    pinned = model.local and model.provider == "openai" and bool(model.source_file or model.gguf_file)
    standalone = None
    if model.runtime != "default":
        from .standalone import Server, configuration_error
        error = configuration_error(model)
        if error:
            progress(f"[{model.name}] UNSCORED: {error}")
            _stop_all(run_dirs, model.name, "weight_mismatch")
            return
        standalone = Server()
    instance = None
    if pinned:
        from . import lmstudio as lms
        from .discover import same_route, LMSTUDIO_DEFAULT_URL
        try:
            if not standalone and (not same_route(model, LMSTUDIO_DEFAULT_URL, local=True) or not lms.lms_exe()):
                raise WeightError("Pinned weights require the local LM Studio loader")
            pin = check_pin(model)
        except (OSError, WeightError) as exc:
            progress(f"[{model.name}] UNSCORED: {exc}")
            _stop_all(run_dirs, model.name, "weight_mismatch")
            return
    per_task_predicted = (predicted or {}).get(model.name, {})
    forecast = sum(p.get("cost") or 0 for p in per_task_predicted.values())
    recorded = dict.fromkeys(run_dirs, 0.0)
    adapter = make_adapter(model)
    runners = [TaskRunner(rd, model, adapter, cancel=cancel) for rd in run_dirs]
    for r in runners:
        r.progress = lambda msg: progress(f"[{model.name}] {msg}")
    n_cycles = len(runners)
    if pinned:
        progress(f"[{model.name}] pinned {model.quantization} · {model.gguf_file}")
    progress(f"[{model.name}] start ({model.provider}"
             f"{', local' if model.local else ''}"
             f"{f', {n_cycles} cycles per load' if n_cycles > 1 else ''})")
    policy = profiles.effort_policy(model)
    if policy:
        progress(f"[{model.name}] reasoning effort · {policy['label']}")
    sampler = None
    windows = {}
    loads = {}
    sample_start = None
    loaded_ctx = None
    try:
        if not model.local and "openrouter" in (model.base_url or ""):
            from .interfaces import endpoint_quants
            quants = {}
            for mid in sorted({model.for_task(t.id).model for t in tasks}):
                quants.update(endpoint_quants(mid))
            if quants:
                for rd in run_dirs:
                    write_json(rd / model.name / "model_meta.json", {
                        "local": False, "gateway_quants": quants,
                        "timestamp": now_iso()})
        lms = None
        lms_ctl = False
        if model.local:
            from . import lmstudio as lms
            lms_ctl = bool(standalone or lms.lms_exe())
        loader = standalone or lms
        _vram = _gpu_vram_mb() if lms_ctl else None
        _fp = _load_footprint(model, _vram) if lms_ctl else None
        try:
            from . import ctxfit
            if pinned:
                progress(f"[{model.name}] checking measured input and counting unseen prompts with the GGUF tokenizer")
            ctx_fit = ctxfit.plan([model], tasks)[model.name]
        except Exception as e:
            ctx_fit = None
            progress(f"[{model.name}] context prediction unavailable: {e}")
        plan = (load_plan(model, tasks, _fp, _vram, ctx_fit) if lms_ctl
                else [(0, "auto", list(tasks))])
        if ctx_fit:
            _log_context_plan(model, tasks, ctx_fit, progress)
        if model.local:
            from .telemetry import GpuSampler
            if GpuSampler.available():
                sampler = GpuSampler()
                sampler.start()

        def _skipped(t: Task) -> bool:
            return (t.tier >= 2 and not model.supports_tools
                    and not model.is_cli)

        def _spread(meta: dict) -> None:
            for rd in run_dirs[1:]:
                write_json(rd / model.name / "model_meta.json", meta)

        if model.local and not lms_ctl:
            progress(f"[{model.name}] warm-up ping (JIT — no lms context control)...")
            meta = runners[0].warm_up(model_info=None)
            _spread(meta)
            if meta["warmup_error"]:
                progress(f"[{model.name}] !! warm-up failed: {meta['warmup_error']}"
                         " — skipping model")
                return

        rl_streak = 0
        tools_rejected = False
        for bctx, gpu, group in plan:
            for t in group:
                if _skipped(t):
                    progress(f"[{model.name}] {t.id}: skipped "
                             f"(supports_tools: false)")
            live = [t for t in group if not _skipped(t)]
            if not live:
                continue
            if lms_ctl and bctx != loaded_ctx:
                if sampler and sample_start is not None:
                    windows[loaded_ctx] = sampler.window(sample_start)
                    loads[loaded_ctx]["telemetry"] = windows[loaded_ctx]
                    sample_start = None
                unloaded = False
                if standalone:
                    standalone.close()
                elif manage_memory:
                    progress(f"[{model.name}] lms: unloading to free VRAM...")
                    unloaded = lms.unload_all(
                        progress=lambda m: progress(f"[{model.name}] {m}"))
                from .telemetry import available_ram_mib
                from uuid import uuid4
                background = sampler.baseline() if sampler and unloaded else None
                load = dict(load_id=uuid4().hex, background_mib=background,
                            ram_free_before_mib=available_ram_mib(), unloaded=unloaded)
                if _fp and _vram:
                    estimate = _vram_estimate(_fp, bctx, _vram, background)
                    load["estimate"] = estimate
                    if estimate["offload"] == "auto":
                        gpu = "auto"
                    progress(f"[{model.name}] VRAM: {estimate['base_mib']:,} MiB model + cache, "
                             f"{estimate['reserve_mib']:,} MiB reserve "
                             f"({estimate['basis']}, n={estimate['samples']})")
                engine = model.runtime if standalone else "lms"
                progress(f"[{model.name}] {engine}: loading {model.model} @ context "
                         f"{bctx:,} ({gpu} GPU offload) for {len(live)} task(s)"
                         f"{f' x {n_cycles} cycles' if n_cycles > 1 else ''}...")
                if pinned:
                    instance = "suite-" + load["load_id"]
                if standalone:
                    preload_ms = standalone.start(model, instance, bctx, gpu, cancel)
                    adapter.runtime = standalone
                else:
                    if pinned:
                        offsets = lms.log_offsets()
                    preload_ms = lms.load_model(
                        model.model, progress=lambda m: progress(f"[{model.name}] {m}"),
                        context_length=bctx, gpu_offload=gpu,
                        **({"identifier": instance, "model": model, "pin": pin} if pinned else {}))
                if preload_ms is None:
                    if pinned:
                        _stop_all(run_dirs, model.name, "weight_mismatch")
                    progress(f"[{model.name}] explicit load failed, skipping model to avoid a JIT load")
                    return
                if pinned:
                    info = loader.verified_info(model, instance, pin)
                    adapter.instance_id = instance
                    for r in runners:
                        r.weight_pin = pin
                        r.weights = {**pin_fields(pin), "instance": instance, "verified": True}
                else:
                    info = lms.model_info(model.base_url or "http://localhost:1234/v1",
                                          model.key_env, model.model)
                actual = dict((info or {}).get("actual") or {})
                if pinned and not standalone:
                    actual.update(lms.load_evidence(offsets, gguf._MODELS_DIR / model.gguf_file))
                actual.setdefault("placement", "unknown")
                load.update(actual=actual, gpu=gpu, ram_free_loaded_mib=available_ram_mib())
                loads[bctx] = load
                meta = runners[0].warm_up(preload_ms=preload_ms,
                                          unloaded_others=unloaded, model_info=info)
                _spread(meta)
                if meta["warmup_error"]:
                    progress(f"[{model.name}] !! warm-up failed: "
                             f"{meta['warmup_error']} — skipping model")
                    return
                for rd in run_dirs:
                    _stamp_load_plan(rd / model.name / "model_meta.json", plan, _fp, _vram, loads)
                progress(f"[{model.name}] loaded @ {bctx:,} "
                         f"(cold {meta['cold_start_ms'] / 1000:.1f}s)")
                loaded_ctx = bctx
                if sampler and (unloaded or standalone):
                    sample_start = sampler.mark()
            for cycle in range(n_cycles):
                runner = runners[cycle]
                run_dir = runner.run_dir
                if n_cycles > 1:
                    progress(f"[{model.name}] cycle {cycle + 1}/{n_cycles} @ "
                             f"context {bctx:,} ({len(live)} task(s)) "
                             f"-> {run_dir.name}")
                for i_task, task in enumerate(live, 1):
                    if tools_rejected and task.tier >= 2:
                        if cancel is not None and cancel.is_set():
                            return
                        _record_dropped(run_dir, model.name, task.id, "tools_rejected")
                        progress(f"[{model.name}] {task.id}: skipped UNSCORED (provider rejected tools)")
                        continue
                    progress(f"[{model.name}] > {task.id} started "
                             f"({i_task}/{len(live)}"
                             f"{f', cycle {cycle + 1}/{n_cycles}' if n_cycles > 1 else ''})"
                             f" - {getattr(task, 'category', '?')}, "
                             f"{getattr(task, 'timeout_s', '?')}s limit, "
                             f"up to {getattr(task, 'max_retries', 0) + 1} attempt(s)"
                             f"{_start_ctx(ctx_fit, task.id)}")
                    if cancel is not None and cancel.is_set():
                        progress(f"[{model.name}] stopped by user — remaining "
                                 f"tasks skipped")
                        return
                    try:
                        if pinned:
                            try:
                                before = loader.verified_info(model, instance, pin).get("actual", {})
                            except WeightError as exc:
                                raise RequestRejected(str(exc), "weight_mismatch") from exc
                        if sampler:
                            runner.gpu_sampler = sampler
                            runner.sample_mark = sampler.mark()
                            runner.task_window = None
                        m = runner.run_task(task)
                        if lms_ctl and m:
                            observed = dict(load["actual"])
                            if pinned:
                                after = getattr(runner, "actual_after", before)
                                if before != after or before != (info.get("actual") or {}):
                                    load["unstable"] = True
                                observed.update(before)
                            if load.get("unstable"):
                                observed = {"placement": "unknown"}
                            m["hardware"] = dict(load_id=load["load_id"], requested_ctx=bctx,
                                requested_gpu=gpu, actual=observed, estimate=load.get("estimate"),
                                background_mib=background, telemetry=getattr(runner, "task_window", None),
                                ram_free_before_mib=load["ram_free_before_mib"],
                                ram_free_loaded_mib=load["ram_free_loaded_mib"],
                                ram_free_mib=available_ram_mib())
                        rl_streak = 0
                        _record_context(run_dir / model.name / task.id, m, ctx_fit,
                                        task.id, loaded_ctx if lms_ctl else None)
                        if spend is not None:
                            spend.add(m.get("cost_usd"))
                    except RequestRejected as rr:
                        task_dir = run_dir / model.name / task.id
                        if rr.kind == "weight_mismatch":
                            _record_dropped(run_dir, model.name, task.id, rr.kind)
                            _stop_all(run_dirs, model.name, rr.kind)
                            progress(f"[{model.name}] {task.id} UNSCORED: {rr}")
                            return
                        if rr.kind in ("cli_identity", "tool_use") and model.is_cli:
                            _record_dropped(run_dir, model.name, task.id, rr.kind)
                            _stop_all(run_dirs, model.name, "cli_identity")
                            progress(f"[{model.name}] {task.id}: {rr}. UNSCORED. "
                                     "Skipping this model. See the saved transcript for evidence.")
                            return
                        if task_dir.exists():
                            shutil.rmtree(task_dir, ignore_errors=True)
                        _record_dropped(run_dir, model.name, task.id, rr.kind)
                        if rr.kind == "tools_rejected" and task.tier >= 2 and not model.is_cli:
                            tools_rejected = True
                            rl_streak = 0
                            progress(f"[{model.name}] {task.id}: provider rejected tools. "
                                     f"Leaving tool tasks UNSCORED and continuing other tasks. {rr}")
                            continue
                        done = sum(1 for t in tasks
                                   if (run_dir / model.name / t.id / "score.json").exists())
                        progress(
                            f"[{model.name}] {task.id}: provider REFUSED the request "
                            f"({rr.kind}) - dropped UNSCORED. Stopping this model. "
                            f"{done} completed task(s) saved. Fix the "
                            f"model's config and re-run {model.name}. -- {rr}")
                        _stop_all(run_dirs, model.name, rr.kind)
                        return
                    except RateLimited as rl:
                        task_dir = run_dir / model.name / task.id
                        workspace = task_dir / "workspace"
                        if workspace.exists():
                            shutil.rmtree(workspace, ignore_errors=True)
                        for stale in ("score.json", "metrics.json"):
                            (task_dir / stale).unlink(missing_ok=True)
                        _record_dropped(run_dir, model.name, task.id, "rate_limit")
                        rl_streak += 1
                        cause = "temporary credit hold (402)" if rl.detail.startswith("HTTP 402:") else "provider rate-limited (429)"
                        progress(f"[{model.name}] {task.id}: {cause} "
                                 f"- dropped UNSCORED, not zeroed. Re-run to fill "
                                 f"it in.")
                        if rl_streak < RATE_LIMIT_STREAK:
                            wait = min(float(getattr(rl, "retry_after", None)
                                             or 30), 120)
                            progress(f"[{model.name}] waiting {wait:.0f}s for "
                                     f"the rate-limit window before the next task")
                            deadline = time.monotonic() + wait
                            while time.monotonic() < deadline:
                                if cancel is not None and cancel.is_set():
                                    break
                                time.sleep(1)
                            continue
                        done = sum(1 for t in tasks
                                   if (run_dir / model.name / t.id / "score.json").exists())
                        progress(
                            f"[{model.name}] rate-limited on {rl_streak} tasks in a row "
                            f"- skipping this model's remaining tasks. {done} completed "
                            f"task(s) saved, nothing scored as failure. Add your own "
                            f"provider key or retry later, then re-run "
                            f"{model.name} to fill the gaps.")
                        _stop_all(run_dirs, model.name, "rate_limit")
                        return
                    except UsageLimitReached as ul:
                        task_dir = run_dir / model.name / task.id
                        if task_dir.exists():
                            shutil.rmtree(task_dir, ignore_errors=True)
                        _record_dropped(run_dir, model.name, task.id, "usage_limit")
                        when = ul.reset_hint or (f"resets {_fmt_epoch(ul.reset_at)}"
                                                 if ul.reset_at else "")
                        done = sum(1 for t in tasks
                                   if (run_dir / model.name / t.id / "score.json").exists())
                        progress(
                            f"[{model.name}] {task.id}: Claude usage limit reached"
                            f"{f' — {when}' if when else ''}. Dropped this task; "
                            f"{done} completed task(s) saved. Skipping {model.name}'s "
                            f"remaining tasks — re-run after the reset to continue "
                            f"(finished tasks won't repeat).")
                        _stop_all(run_dirs, model.name, "usage_limit",
                                  {"reset_at": ul.reset_at,
                                   "reset_hint": ul.reset_hint})
                        return
                    except budget.SpendExceeded:
                        raise
                    except Exception as e:
                        progress(f"[{model.name}] !! {task.id} crashed the runner: "
                                 f"{type(e).__name__}: {e} — dropped UNSCORED "
                                 "(a harness fault is not a model result), "
                                 "continuing with the next task")
                        task_dir = run_dir / model.name / task.id
                        task_dir.mkdir(parents=True, exist_ok=True)
                        m = {"run_id": run_dir.name, "model": model.name,
                             "task": task.id, "task_hash": task.content_hash,
                             "category": task.category, "tier": task.tier,
                             "started": now_iso(), "finished": now_iso(),
                             "status": "crash", "wall_ms": 0, "turns": 0,
                             "attempts": [], "n_attempts": 0, "n_retries": 0,
                             "tokens_in": None, "tokens_out": None, "cost_usd": None,
                             "gen_tokens_per_sec": None,
                             "prefill_tokens_per_sec": None,
                             "crash": f"{type(e).__name__}: {e}"}
                        write_json(task_dir / "metrics.json", m)
                        (task_dir / "score.json").unlink(missing_ok=True)
                        _record_dropped(run_dir, model.name, task.id, "crash")
                    s = read_json(run_dir / model.name / task.id / "score.json", {})
                    score_str = ("pending review" if s.get("status") == "pending"
                                 else "unscored" if not s
                                 else f"score {s.get('score', 0):.2f}")
                    pred = per_task_predicted.get(task.id)
                    if (pred and pred.get("cost") is not None
                            and pred["basis"] in ("known", "projected")):
                        tag = "" if pred["basis"] == "known" else " (projected)"
                        pred_str = f", predicted ${pred['cost']:,.4f}{tag}"
                    elif pred and pred.get("basis") == "blind":
                        pred_str = ", predicted n/a (no comparable data)"
                    else:
                        pred_str = ""
                    if model.is_cli:
                        from .apicost import cli_usage_estimate
                        estimate = cli_usage_estimate([m], model)
                        pred_str = ", API estimate unavailable"
                        if estimate:
                            partial = " (partial)" if estimate["missing"] else ""
                            pred_str = f", API estimate ${estimate['usd']:.4f}{partial}"
                    actual = m.get("cost_usd")
                    label = "billed" if m.get("cost_source") == "billed" else "list price"
                    actual_str = (f", {label} ${actual:,.4f}"
                                  if actual is not None
                                  and not model.local and not model.is_cli else "")
                    pace = m.get("effective_tokens_per_sec")
                    speed = f", {pace:,.1f} effective tok/s" if pace is not None else ""
                    progress(f"[{model.name}] {task.id}: {m['status']}, {score_str}, "
                             f"{m['wall_ms'] / 1000:.1f}s, "
                             f"tok {m['tokens_in'] if m['tokens_in'] is not None else '?'}/"
                             f"{m['tokens_out'] if m['tokens_out'] is not None else '?'}{speed}, "
                             f"retries {m['n_retries']}{pred_str}{actual_str}"
                             f"{_context_str(m.get('context'))}")
                    if actual_str and forecast:
                        previous = recorded[run_dir]
                        recorded[run_dir] += actual
                        warning = _forecast_warning(previous, recorded[run_dir], forecast)
                        if warning:
                            progress(f"[{model.name}] {warning}")
        progress(f"[{model.name}] done")
    except WeightError as exc:
        progress(f"[{model.name}] UNSCORED: {exc}")
        _stop_all(run_dirs, model.name, "weight_mismatch")
        return
    finally:
        if standalone:
            standalone.close()
        if sampler:
            gpu = sampler.stop()
            if sample_start is not None:
                windows[loaded_ctx] = sampler.window(sample_start)
            if gpu:
                for rd in run_dirs:
                    meta_path = rd / model.name / "model_meta.json"
                    meta = read_json(meta_path, {})
                    meta["gpu"] = gpu
                    for group in meta.get("context_groups", []):
                        group.update(loads.get(group["ctx"], {}))
                        if group["ctx"] in windows:
                            group["telemetry"] = windows[group["ctx"]]
                    write_json(meta_path, meta)
                progress(f"[{model.name}] gpu: peak {gpu['vram_peak_mb']:,} MiB "
                         f"VRAM · avg {gpu['power_avg_w']:.0f} W · "
                         f"{gpu['energy_wh']:.2f} Wh")
        if model.local and manage_memory and not standalone:
            try:
                from . import lmstudio as _lms
                if _lms.lms_exe():
                    _lms.unload_all(progress=lambda m: progress(f"[{model.name}] {m}"))
                    progress(f"[{model.name}] lms: unloaded (VRAM freed)")
            except Exception:
                pass


def _record_dropped(run_dir: Path, model: str, task: str, reason: str) -> None:
    from .util import read_json, write_json
    try:
        with _MANIFEST_LOCK:
            mani_path = run_dir / "run.json"
            mani = read_json(mani_path, {})
            lst = mani.setdefault("dropped_unscored", [])
            entry = {"model": model, "task": task, "reason": reason}
            if entry not in lst:
                lst.append(entry)
            write_json(mani_path, mani)
    except OSError:
        pass


def _persisting_progress(run_dirs, progress, lock=None):
    import threading
    lock = lock or threading.Lock()
    if isinstance(run_dirs, Path):
        run_dirs = [run_dirs]
    log_paths = [rd / "run.log" for rd in run_dirs]

    def wrapped(line):
        stamped = f"{now_iso()} {line}\n"
        for log_path in log_paths:
            try:
                with lock, open(log_path, "a", encoding="utf-8") as fh:
                    fh.write(stamped)
            except OSError:
                pass
        progress(line)

    return wrapped


def run_suite(models: list[Model], tasks: list[Task], run_dir: Path | None = None,
              tag: str = "", progress=print, parallel: bool = False,
              cancel=None, force: bool = False,
              run_dirs: list[Path] | None = None) -> Path:
    import threading

    from .validate import validate_models
    if any(getattr(t, "selected_for", None) is not None for t in tasks):
        models = [m for m in models if tasks_for(m, tasks)]
        if not models:
            raise ValueError("No missing tasks remain for the selected models.")
    problems = validate_models(models)
    if parallel and sum(m.local for m in models) > 1:
        problems.append("Use serial mode to compare local weights without concurrent GPU loads.")
    if problems:
        raise ValueError("model configuration problems — fix these before "
                         "running:\n  " + "\n  ".join(problems))

    from . import budget
    if any(getattr(t, "scoring_type", None) == "pytest" or getattr(t, "tier", 1) >= 2 for t in tasks):
        isolation.require_windows()
    pre = budget.preflight(models, tasks, len(run_dirs) if run_dirs else 1)
    if pre["problems"] and not force:
        raise SpendRefused(
            "refusing to start on cost grounds:\n  "
            + "\n  ".join(pre["problems"])
            + f"\nestimated billable spend ${pre['estimate']['billable']:,.2f}."
            + (" Raise max_spend_usd in settings.local.json, top up the"
               " provider, or pass --force." if pre["cap"] is not None else
               " Top up the provider, or pass --force."))
    _spend = budget.SpendTracker(pre["cap"])

    busy = None if force else active_run()
    if busy:
        raise RunInProgress(
            f"run {busy} is already executing. A second concurrent run competes "
            "for the same CPU and GPU that its timing-sensitive measurements "
            "depend on, and would corrupt both. Wait for it, stop it, or delete "
            "it if it crashed. (--force overrides.)")

    if not run_dirs:
        run_dirs = [run_dir or (config.RUNS_DIR / new_run_id())]
    run_dir = run_dirs[0]
    n_cycles = len(run_dirs)
    manifests = []
    for i, rd in enumerate(run_dirs):
        rd.mkdir(parents=True, exist_ok=True)
        manifests.append(_manifest(models, tasks, rd, tag, parallel, i, n_cycles,
                                   run_dirs[0].name,
                                   _forecast_record(pre, n_cycles)))
        write_json(rd / "run.json", manifests[i])

    from .util import keep_awake, read_json
    log = _persisting_progress(run_dirs, progress)
    for name, ids in manifests[0].get("model_tasks", {}).items():
        log(f"[{name}] Gaps · {len(ids)} selected · {', '.join(ids)}")
    if pre["estimate"]["billable"]:
        log(f"estimated billable spend: "
            f"${pre['estimate']['billable']:,.2f}"
            + (f" (ceiling ${pre['cap']:,.2f})" if pre["cap"] else
               " (no ceiling set; put max_spend_usd in settings.local.json)"))
    for row in pre["estimate"]["rows"]:
        if row.get("paid_route"):
            log(f"[{row['model']}] {row['paid_route']}")
        if row.get("blind"):
            log(f"[{row['model']}] {row['blind']} tasks excluded from forecast due to missing usage")
        risk = row.get("retry_scenario")
        if risk:
            log(f"[{row['model']}] forecast ${row['per_sweep']:.4f} per run, "
                f"${row['per_sweep'] + risk['extra']:.4f} if {risk['task']} hits the output limit twice")
    _seen_bal = set()
    for _b in (pre["balances"] or {}).values():
        if not _b or _b.get("remaining") is None:
            continue
        _k = _b.get("pool") or _b.get("provider")
        if _k not in _seen_bal:
            _seen_bal.add(_k)
            detail = _b.get("balance_summary")
            log(f"{_b['provider']}: ${_b['remaining']:,.2f} available" +
                (f" · {detail}" if detail else ""))
    try:
        predicted = {r["model"]: r["per_task"] for r in pre["estimate"]["rows"]}
        with keep_awake():
            _run_all(models, tasks, run_dirs, log, parallel, cancel,
                     spend=_spend, predicted=predicted)
    except budget.SpendExceeded as e:
        log(f"!! {e}")
        for rd in run_dirs:
            _stop_all([rd], "*", "spend_ceiling")
    except BaseException as e:
        log(f"!! run crashed outside the task loop: {type(e).__name__}: {e}")
        for rd in run_dirs:
            _stop_all([rd], "*", "crash",
                      {"crash": f"{type(e).__name__}: {e}"})
        raise
    finally:
        for rd, manifest in zip(run_dirs, manifests):
            disk = read_json(rd / "run.json", {})
            for k in ("stopped_reason", "reset_at", "reset_hint",
                      "stopped_models", "dropped_unscored", "crash"):
                if k in disk:
                    manifest[k] = disk[k]
            manifest["finished"] = now_iso()
            write_json(rd / "run.json", manifest)
    return run_dir


def _forecast_record(pre: dict, n_cycles: int) -> dict:
    est = pre.get("estimate") or {}
    rows = []
    for r in est.get("rows") or []:
        if r.get("local") or r.get("subscription"):
            continue
        rows.append({k: r[k] for k in
                     ("model", "basis", "priced", "tasks", "missing",
                      "modelled", "blind", "known", "projected", "total",
                      "per_sweep", "high_peer", "retry_scenario", "fallback", "paid_route")
                     if k in r})
    bal = {}
    for b in (pre.get("balances") or {}).values():
        if b and b.get("remaining") is not None:
            bal[b["provider"]] = b["remaining"]
    return {
        "at": now_iso(),
        "billable": est.get("billable"),
        "known": est.get("known"),
        "projected": est.get("projected"),
        "unpriced_cells": est.get("unpriced_cells"),
        "repeat": est.get("repeat"),
        "cycles": n_cycles,
        "cap": pre.get("cap"),
        "problems": pre.get("problems") or [],
        "balance_at_start": bal,
        "models": rows,
    }


def _manifest(models, tasks, run_dir: Path, tag: str, parallel: bool,
              index: int, n_cycles: int, group: str,
              forecast: dict | None = None) -> dict:
    manifest = {
        "run_id": run_dir.name, "tag": tag, "started": now_iso(),
        "suite_version": config.suite_version(),
        "env": env_snapshot(),
        "mode": "parallel" if parallel else "serial",
        "models": [m.name for m in models],
        "model_sampling": {
            m.name: {"max_tokens": m.max_tokens, "temperature": m.temperature,
                     "sampling": dict(m.sampling or {}),
                     "sampling_profiles": {k: dict(v) for k, v in
                                           (m.sampling_profiles or {}).items()},
                     **profiles.effort_record(m),
                     "effort": (m.effort_as_tested if m.effort_settable
                                else None)}
            for m in models},
        "local_weights": {m.name: {"gguf_file": m.gguf_file, "quantization": m.quantization,
                                    "runtime": m.runtime,
                                    "gguf_bytes": m.gguf_bytes, "variant_group": m.variant_group}
                          for m in models if getattr(m, "gguf_file", "")},
        "cli_effort_default": _cli_effort_default(),
        "tasks": [{"id": t.id, "hash": t.content_hash, "tier": t.tier,
                   "category": t.category} for t in tasks],
        "cost_forecast": forecast,
        "owner": _owner(),
        "finished": None,
    }
    if any(getattr(t, "selected_for", None) is not None for t in tasks):
        manifest["model_tasks"] = {m.name: [t.id for t in tasks_for(m, tasks)] for m in models}
    if n_cycles > 1:
        manifest["cycle"] = index + 1
        manifest["cycles"] = n_cycles
        manifest["cycle_group"] = group
    return manifest


def cycling_models(models: list[Model], repeat: int) -> list[Model]:
    if repeat < 2:
        return []
    from . import lmstudio as lms
    return [m for m in models if m.local and (m.runtime != "default" or lms.lms_exe())]


def cycles_for(model: Model, run_dirs: list[Path]) -> list[Path]:
    return (run_dirs if cycling_models([model], len(run_dirs))
            else run_dirs[:1])


def cycle_plan_summary(models: list[Model], tasks: list[Task],
                       repeat: int) -> list[str]:
    cycling = cycling_models(models, repeat)
    if not cycling:
        return []
    vram = _gpu_vram_mb()
    lines = []
    pinned = [m for m in cycling if getattr(m, "gguf_file", None)]
    from . import ctxfit
    for m in cycling:
        selected = tasks_for(m, tasks)
        if not selected:
            continue
        fit = ctxfit.plan([m], selected).get(m.name) if m in pinned else None
        plan = load_plan(m, selected, _load_footprint(m, vram), vram, fit)
        detail = " + ".join(f"{c:,} {o} ({len(g)} task"
                            f"{'' if len(g) == 1 else 's'})"
                            for c, o, g in plan)
        lines.append(
            f"{m.name}: {len(plan)} model load(s), each running all {repeat} "
            f"cycles — was {len(plan) * repeat} loads. {detail}")
    return lines


def _run_all(models, tasks, run_dirs, progress, parallel, cancel,
             spend=None, predicted=None) -> None:
    run_dir = run_dirs[0]
    if parallel and len(models) > 1:
        from . import budget as _budget
        tripped: list = []

        def _guarded(m):
            try:
                selected = tasks_for(m, tasks)
                if not selected:
                    return
                run_model(run_dir, m, selected, progress, False, cancel,
                          spend=spend, predicted=predicted)
            except _budget.SpendExceeded as e:
                tripped.append(e)

        threads = [threading.Thread(target=_guarded, args=(m,), daemon=True)
                   for m in models]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        if tripped:
            raise tripped[0]
    else:
        for model in models:
            if cancel is not None and cancel.is_set():
                break
            selected = tasks_for(model, tasks)
            if not selected:
                continue
            mine = cycles_for(model, run_dirs)
            if len(mine) > 1:
                run_model_cycles(mine, model, selected, progress, cancel=cancel,
                                 spend=spend, predicted=predicted)
            else:
                for rd in run_dirs:
                    if cancel is not None and cancel.is_set():
                        break
                    run_model(rd, model, selected, progress, cancel=cancel,
                              spend=spend, predicted=predicted)
