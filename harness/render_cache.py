"""Local render bookkeeping. Exports and archive renders never reuse pages."""
from contextlib import contextmanager
from contextvars import ContextVar
import hashlib
import json
import os
import tempfile
from pathlib import Path

from . import config


active = ContextVar("local_render", default=(None, False))


@contextmanager
def rendering(pages, rebuild):
    token = active.set((pages, rebuild))
    try:
        yield
    finally:
        active.reset(token)


def digest(*values):
    raw = json.dumps(values, ensure_ascii=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def stamp(path):
    try:
        st = path.stat()
        return [st.st_size, st.st_mtime_ns, st.st_ctime_ns]
    except FileNotFoundError:
        return None


def write_text(path, content, encoding="utf-8"):
    """Publish a complete file or keep the previous copy intact."""
    data = content.replace("\n", os.linesep).encode(encoding)
    if path.is_file() and path.stat().st_size == len(data) and path.read_bytes() == data:
        return
    f = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    tmp = Path(f.name)
    try:
        with f:
            f.write(data)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def tree(base, suffixes=None, *, evidence=False):
    """Use directory metadata already supplied by Windows, including file sizes."""
    try:
        with os.scandir(base) as entries:
            ordered = sorted(entries, key=lambda e: e.name)
    except FileNotFoundError:
        return
    for entry in ordered:
        if entry.is_dir(follow_symlinks=False):
            if evidence and entry.name == "workspace":
                if suffixes and "app.html" in suffixes:
                    app = Path(entry.path) / "app.html"
                    if (state := stamp(app)) is not None:
                        yield str(app), state
                continue
            if entry.name not in (".git", "__pycache__", ".pytest_cache", "grading-history"):
                yield from tree(entry.path, suffixes, evidence=evidence)
        elif suffixes is None or entry.name.endswith(suffixes):
            yield entry.path, stamp(entry)


def shared_inputs():
    code = Path(__file__).parent
    return digest(list(tree(code, (".py", ".css", ".html", ".js", ".svg", "gguf_sources.json"))),
                  list(tree(config.TASKS_DIR)), list(tree(config.STAGING_DIR)),
                  list(tree(config.MODELS_DIR, (".yaml",))),
                  list(tree(config.ARCHIVE_DIR, ("run.json", "metrics.json", "score.json",
                                                 "model_meta.json", ".yaml", "prompt.md"), evidence=True)),
                  [stamp(config.ROOT / f) for f in ("directives.yaml", "families.yaml",
                                                     "SUITE_VERSION", "settings.local.json")])


def task_assets(root, tid, info):
    paths = [root / entry["run_id"] / entry.get("receipt_model", model) / tid for model, entry in info["agg"].items()]
    return [(stamp(p / "transcript.jsonl"), stamp(p / "workspace" / "app.html")) for p in paths]


class Pages:
    def __init__(self, root, previous, shared):
        self.root = root
        self.previous = previous
        self.shared = shared
        self.pages = {}
        self.group_key = ""

    def intact(self, name):
        old = self.previous.get(name)
        rel = Path(name)
        if rel.anchor or ".." in rel.parts or not rel.parts:
            return False
        return bool(isinstance(old, list) and len(old) == 2 and old[1]
                    and stamp(self.root / rel) == old[1])

    def current(self, path, *inputs):
        name = path.relative_to(self.root).as_posix()
        key = digest(self.shared, *inputs)
        self.pages[name] = key
        old = self.previous.get(name)
        return self.intact(name) and old[0] == key

    def reuse_group(self, group, *inputs):
        """A dynamic group can lose outputs, e.g. when comparison leaders change."""
        key = digest(self.shared, group, *inputs)
        names = [name for name, old in self.previous.items()
                 if isinstance(old, list) and old and old[0] == key]
        if names and all(self.intact(name) for name in names):
            self.pages.update(dict.fromkeys(names, key))
            return True
        self.group_key = key
        return False

    def record(self, path):
        self.pages.setdefault(path.relative_to(self.root).as_posix(), self.group_key)

    def cleanup(self):
        for pattern in ("runs/*.html", "tasks/*.html", "models/*.html", "compare--*.html",
                        "stories/*.html", "assets/artifacts/*.txt", "assets/quant/*.json"):
            for path in self.root.glob(pattern):
                if pattern.startswith("assets/") and (len(path.stem) != 64 or
                        any(c not in "0123456789abcdef" for c in path.stem)):
                    continue
                name = path.relative_to(self.root).as_posix()
                if name in self.pages or not path.is_file():
                    continue
                if pattern == "stories/*.html":
                    from .experience import STORIES
                    if (name not in self.previous and path.stem != "fable-no-answer"
                            and not any(path.stem == story["id"] for story in STORIES)):
                        continue
                if path.parent.resolve().is_relative_to(self.root.resolve()):
                    path.unlink()

    def manifest(self, fingerprint):
        return {"inputs": fingerprint,
                "pages": {name: [key, stamp(self.root / name)] for name, key in self.pages.items()}}
