
import time
from pathlib import Path

from . import config
from . import isolation

TOOL_DEFS = [
    {
        "name": "list_files",
        "description": "List all files in your workspace (recursive), with sizes.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "read_file",
        "description": "Read a text file from your workspace. Path is relative to the workspace root.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string", "description": "Relative path, e.g. 'main.py'"},
        }, "required": ["path"]},
    },
    {
        "name": "write_file",
        "description": "Create or overwrite a text file in your workspace. Parent directories are created automatically.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string", "description": "Relative path, e.g. 'solution.py'"},
            "content": {"type": "string", "description": "Full file content"},
        }, "required": ["path", "content"]},
    },
    {
        "name": "run_python",
        "description": ("Run a Python file from your workspace and get its stdout/stderr and exit code. "
                        "Use this to test your work before finishing."),
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string", "description": "Relative path of the .py file to run"},
            "args": {"type": "array", "items": {"type": "string"},
                     "description": "Optional command-line arguments"},
        }, "required": ["path"]},
    },
]


def _resolve(workspace: Path, rel: str) -> Path:
    return isolation.safe_path(workspace.resolve(), rel.replace("\\", "/"))


def execute_tool(workspace: Path, name: str, args: dict, *, deadline=None) -> str:
    try:
        if name == "list_files":
            files = sorted(isolation.files(workspace).values())
            if not files:
                return "(workspace is empty)"
            return "\n".join(
                f"{p.relative_to(workspace)} ({p.stat().st_size} bytes)" for p in files)[:config.TOOL_OUTPUT_LIMIT]

        if name == "read_file":
            p = _resolve(workspace, args["path"])
            if not p.exists():
                return f"ERROR: file not found: {args['path']}"
            with p.open(encoding="utf-8", errors="replace") as stream:
                return stream.read(config.TOOL_OUTPUT_LIMIT)

        if name == "write_file":
            p = _resolve(workspace, args["path"])
            current = isolation.files(workspace)
            size = sum(f.stat().st_size for f in current.values() if f.resolve() != p)
            if (size + len(args["content"].encode("utf-8")) > isolation.MAX_BYTES
                    or (not p.exists() and len(current) >= isolation.MAX_FILES)):
                raise ValueError("Workspace exceeds size limit")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(args["content"].encode("utf-8"))
            return f"OK: wrote {len(args['content'])} chars to {args['path']}"

        if name == "run_python":
            p = _resolve(workspace, args["path"])
            if not p.exists():
                return f"ERROR: file not found: {args['path']}"
            if not p.is_file() or p.suffix.lower() != ".py":
                raise ValueError("Expected a Python script")
            budget = config.TOOL_RUN_TIMEOUT_S
            if deadline is not None:
                budget = min(budget, max(0, deadline - time.monotonic()))
            output = isolation.run_python(workspace, p, [str(a) for a in args.get("args", [])],
                                          budget)
            return output[:config.TOOL_OUTPUT_LIMIT]

        return f"ERROR: unknown tool '{name}'"
    except isolation.IsolationError:
        raise
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {e}"
