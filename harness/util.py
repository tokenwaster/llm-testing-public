
import hashlib
import json
import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path


def terminate_tree(proc) -> None:
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                       capture_output=True)
    else:
        import signal
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except OSError:
            try:
                proc.kill()
            except OSError:
                pass


class CappedResult:

    def __init__(self, returncode, stdout, stderr, timed_out):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr
        self.timed_out = timed_out


SECRET_SUFFIXES = ("_API_KEY", "_TOKEN", "_SECRET", "_PASSWORD")
SECRET_PREFIXES = ("ANTHROPIC_", "OPENAI_", "CLAUDE_CODE_", "AWS_", "AZURE_",
                   "GOOGLE_", "HF_", "HUGGINGFACE_")
SECRET_EXACT = ("MOONSHOT_API_KEY", "OPENROUTER_API_KEY", "LMSTUDIO_API_KEY")


def is_secret_var(name: str) -> bool:
    up = (name or "").upper()
    return (up in SECRET_EXACT
            or up.endswith(SECRET_SUFFIXES)
            or up.startswith(SECRET_PREFIXES))


def child_env(extra: dict | None = None, keep: tuple = ()) -> dict:
    import os
    keep_up = {k.upper() for k in keep}
    env = {k: v for k, v in os.environ.items()
           if k.upper() in keep_up or not is_secret_var(k)}
    if extra:
        env.update(extra)
    return env


def run_capped(cmd, timeout: float, *, output_limit=4 * 1024 * 1024,
               input_bytes=None, **kwargs) -> CappedResult:
    import threading
    kwargs.setdefault("env", child_env())
    kwargs.setdefault("stdout", subprocess.PIPE)
    kwargs.setdefault("stderr", subprocess.PIPE)
    text = kwargs.pop("text", True)
    encoding = kwargs.pop("encoding", "utf-8")
    errors = kwargs.pop("errors", "replace")
    if input_bytes is not None:
        kwargs["stdin"] = subprocess.PIPE
    if os.name != "nt":
        kwargs.setdefault("start_new_session", True)
    proc = subprocess.Popen(cmd, **kwargs)
    buffers = [bytearray(), bytearray()]
    exceeded = threading.Event()
    lock = threading.Lock()

    def drain(pipe, dest):
        with pipe:
            while chunk := pipe.read1(65536):
                with lock:
                    left = output_limit - len(buffers[0]) - len(buffers[1])
                    dest.extend(chunk[:left])
                    if len(chunk) > left and not exceeded.is_set():
                        exceeded.set()
                        terminate_tree(proc)

    def feed():
        try:
            with proc.stdin:
                if input_bytes:
                    proc.stdin.write(input_bytes)
        except (BrokenPipeError, OSError):
            pass

    threads = [threading.Thread(target=drain, args=(pipe, buf), daemon=True)
               for pipe, buf in zip((proc.stdout, proc.stderr), buffers) if pipe]
    if proc.stdin:
        threads.append(threading.Thread(target=feed, daemon=True))
    for thread in threads:
        thread.start()
    timed_out = False
    try:
        proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        terminate_tree(proc)
        proc.wait(timeout=10)
    finally:
        for thread in threads:
            thread.join(timeout=1)
    if text:
        buffers = [b.decode(encoding, errors) for b in buffers]
    result = CappedResult(None if timed_out else proc.returncode, *buffers, timed_out)
    result.output_exceeded = exceeded.is_set()
    if result.output_exceeded:
        result.returncode = -1
    return result


def process_started(pid: int) -> float | None:
    """Epoch start time of a running process; 0.0 if it runs but the time is
    unreadable; None if no such process is running."""
    if os.name != "nt":
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return None
        except PermissionError:
            return 0.0
        return 0.0
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.OpenProcess.restype = wintypes.HANDLE
    handle = k32.OpenProcess(0x1000, False, pid)
    if not handle:
        return 0.0 if ctypes.get_last_error() == 5 else None
    try:
        code = wintypes.DWORD()
        if not k32.GetExitCodeProcess(handle, ctypes.byref(code)):
            return 0.0
        if code.value != 259:
            return None
        created, _exit, _k, _u = (wintypes.FILETIME() for _ in range(4))
        if not k32.GetProcessTimes(handle, ctypes.byref(created),
                                   ctypes.byref(_exit), ctypes.byref(_k),
                                   ctypes.byref(_u)):
            return 0.0
        ticks = (created.dwHighDateTime << 32) | created.dwLowDateTime
        return ticks / 1e7 - 11644473600.0
    finally:
        k32.CloseHandle(handle)


def process_alive(pid: int, started: float | None) -> bool:
    now = process_started(pid)
    if now is None:
        return False
    return not (started and now and abs(now - started) > 2.0)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def now_ms() -> float:
    return time.perf_counter() * 1000.0


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


_HASH_SKIP_DIRS = {"__pycache__", ".pytest_cache"}


def hash_dir(path: Path, patterns: tuple[str, ...] = ("*",)) -> str:
    h = hashlib.sha256()
    files = sorted(p for pat in patterns for p in path.rglob(pat)
                   if p.is_file() and not _HASH_SKIP_DIRS & set(p.parts)
                   and p.suffix not in (".pyc", ".pyo"))
    for f in files:
        h.update(str(f.relative_to(path)).replace("\\", "/").encode("utf-8"))
        h.update(b"\x00")
        h.update(f.read_bytes())
        h.update(b"\x00")
    return h.hexdigest()


def robust_rmtree(path, tries: int = 5, delay: float = 0.3) -> bool:
    import os
    import shutil
    import stat

    path = Path(path)
    if not path.exists():
        return True

    def _onexc(func, p, exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)

    for i in range(tries):
        try:
            shutil.rmtree(path, onexc=_onexc)
            return True
        except OSError:
            if i == tries - 1:
                return not path.exists()
            time.sleep(delay * (i + 1))
    return not path.exists()


def read_json(path: Path, default=None):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return default


def write_json(path: Path, data) -> None:
    import os
    import threading
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(
        f"{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                   encoding="utf-8")
    for attempt in range(20):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if attempt == 19:
                tmp.unlink(missing_ok=True)
                raise
            time.sleep(0.01 * (attempt + 1))


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return []
    for line in text.splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return out


import threading as _threading
from contextlib import contextmanager

_awake = _threading.local()


@contextmanager
def keep_awake():
    import ctypes
    ES_CONTINUOUS = 0x80000000
    ES_SYSTEM_REQUIRED = 0x00000001
    depth = getattr(_awake, "depth", 0)
    set_state = None
    if depth == 0:
        try:
            set_state = ctypes.windll.kernel32.SetThreadExecutionState
            set_state(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
        except (AttributeError, OSError):
            set_state = None
    _awake.depth = depth + 1
    _awake.set_state = set_state if depth == 0 else getattr(
        _awake, "set_state", None)
    try:
        yield
    finally:
        _awake.depth -= 1
        if _awake.depth == 0 and getattr(_awake, "set_state", None):
            try:
                _awake.set_state(ES_CONTINUOUS)
            except OSError:
                pass
            _awake.set_state = None


def truncate(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n...[truncated {len(text) - limit} chars]"


def strip_output_comments(s: str) -> str:
    """Compatibility entry point: preserve generated documents exactly.

    Regex comment removal corrupted quoted JavaScript, JSON evidence and srcdoc
    attributes. Comments cost little; changing executable or evidence bytes costs
    correctness. Source-specific Python/YAML export processing is separate.
    """
    return s
