"""Copy only regular workspace files across the Windows execution boundary."""
import os
from pathlib import Path
import shutil
import sys
import zipfile
from contextlib import contextmanager
from functools import lru_cache


class IsolationError(RuntimeError):
    pass


MAX_BYTES = 16 * 1024 * 1024
MAX_FILES = 1024


def safe_path(root, name):
    target = root
    for part in name.replace("\\", "/").split("/"):
        if part == ".":
            continue
        if (not part or part == ".." or ":" in part or "\0" in part or part.endswith((" ", "."))
                or getattr(os.path, "isreserved", lambda _: False)(part)):
            raise ValueError("Invalid workspace path")
        target = target / part
        if target.is_symlink() or getattr(target, "is_junction", lambda: False)():
            raise ValueError("Linked workspace path")
    if target.is_file() and target.stat().st_nlink != 1:
        raise ValueError("Linked workspace file")
    if target == root or not target.resolve().is_relative_to(root.resolve()):
        raise ValueError("Path outside workspace")
    return target


def files(root):
    result = {}
    size = 0
    for index, p in enumerate(root.rglob("*")):
        if index >= MAX_FILES * 2:
            raise ValueError("Workspace has too many entries")
        name = p.relative_to(root).as_posix()
        safe_path(root, name)
        if p.is_dir():
            continue
        if not p.is_file():
            raise ValueError("Special workspace file")
        size += p.stat().st_size
        if size > MAX_BYTES or len(result) >= MAX_FILES:
            raise ValueError("Workspace exceeds size limit")
        result[name] = p
    return result


def copy_files(source, dest, *, exclude=()):
    incoming = files(source)
    existing = files(dest)
    combined = existing | incoming
    if len(combined) > MAX_FILES or sum(p.stat().st_size for p in combined.values()) > MAX_BYTES:
        raise ValueError("Combined workspace exceeds size limit")
    for name, path in incoming.items():
        if name.lower() in exclude:
            continue
        out = safe_path(dest, name)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, out)


def require_windows():
    if sys.platform != "win32":
        raise IsolationError("Generated Python requires Windows AppContainer support.")


@contextmanager
def sandbox(root):
    require_windows()
    from . import winprocess
    with winprocess.workspace() as (work, exe, sid):
        copy_files(root, work, exclude=("test_checker.py", "_harness_pytest.ini"))
        yield work, exe, sid


@lru_cache(maxsize=1)
def _pytest_runtime():
    """Only the test runner and its Python dependencies, outside the writable workspace."""
    from importlib.metadata import distribution
    from io import BytesIO
    data = BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        for name in ("pytest", "pluggy", "iniconfig", "packaging", "colorama", "pygments"):
            dist = distribution(name)
            if not dist.files:
                raise IsolationError(f"Cannot locate installed files for {name}")
            for file in dist.files:
                if (file.suffix == ".py" and file.parts[0] in {name, "_pytest", "py.py"}
                        and ".." not in file.parts):
                    archive.write(dist.locate_file(file), file.as_posix())
    return data.getvalue()


_AGENT_BOOT = """
import os, sys
os.environ['PYTEST_DISABLE_PLUGIN_AUTOLOAD'] = '1'
sys.path.append(os.path.join(os.path.dirname(sys.executable), 'agent-pytest.zip'))
"""

_PYTEST_MAIN = _AGENT_BOOT + """
import pytest
sys.path.insert(0, os.getcwd())
raise SystemExit(pytest.main(['-q', '--tb=short', '--color=no', '--noconftest',
    '--import-mode=importlib', '-p', 'no:cacheprovider', '-c', sys.argv[1],
    '--rootdir', os.getcwd(), '--', sys.argv[2]]))
"""

_SCRIPT_MAIN = _AGENT_BOOT + """
import runpy
sys.argv = sys.argv[1:]
sys.path.extend([os.path.dirname(sys.argv[0]), os.getcwd()])
runpy.run_path(sys.argv[0], run_name='__main__')
"""


def run_python(root, path, args, timeout, *, pytest_mode=False):
    require_windows()
    from . import winprocess
    with sandbox(root) as (work, exe, sid):
        target = work / path.relative_to(root.resolve())
        try:
            (exe.parent / "agent-pytest.zip").write_bytes(_pytest_runtime())
        except (ImportError, OSError) as exc:
            raise IsolationError("Cannot prepare the isolated pytest runtime") from exc
        if pytest_mode:
            ini = exe.parent / "agent.ini"
            ini.write_text("[pytest]\n", encoding="ascii")
            cmd = ["-c", _PYTEST_MAIN, str(ini), str(target)]
        else:
            cmd = ["-c", _SCRIPT_MAIN, str(target), *args]
        code, output = winprocess.run(exe, cmd, work, sid, timeout)
        if code is None:
            return f"ERROR: file timed out after {timeout}s"
        if code == 0 and not pytest_mode:
            copy_files(work, root)
        return f"exit code: {code}\n{output}"
