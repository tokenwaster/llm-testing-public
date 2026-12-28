"""Disposable local index. Only the benchmark JSON files supply evidence."""
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import threading

from . import config, throughput

_LOCK = threading.Lock()
_SCHEMA = 1


class _DamagedRow(ValueError):
    pass


def database():
    return config.PRIVATE_DIR / "cache" / "results.sqlite3"


def _entries(directory):
    with os.scandir(directory) as entries:
        return sorted(entries, key=lambda e: e.name)


def _stamp(entry):
    st = entry.stat()
    return f"{st.st_size}:{st.st_mtime_ns}:{st.st_ctime_ns}"


def _sources(root):
    """Do not descend into submitted workspaces or index transcripts."""
    if not root.is_dir():
        return
    for run in _entries(root):
        if not run.is_dir(follow_symlinks=False):
            continue
        for model in _entries(run.path):
            if model.name == "run.json" and model.is_file():
                yield (run.name, "", "", "manifest"), model
            elif model.is_dir(follow_symlinks=False):
                for task in _entries(model.path):
                    if task.name == "model_meta.json" and task.is_file():
                        yield (run.name, model.name, "", "meta"), task
                    elif task.is_dir(follow_symlinks=False):
                        for item in _entries(task.path):
                            if item.name in ("score.json", "metrics.json") and item.is_file():
                                yield (run.name, model.name, task.name, item.name[:-5]), item


def _init(db, root):
    db.execute("PRAGMA trusted_schema=OFF")
    db.execute("BEGIN IMMEDIATE")
    version = db.execute("PRAGMA user_version").fetchone()[0]
    tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if version != _SCHEMA or not {"source", "evidence"} <= tables:
        db.execute("DROP TABLE IF EXISTS evidence")
        db.execute("DROP TABLE IF EXISTS source")
        db.execute("CREATE TABLE source (root TEXT PRIMARY KEY)")
        db.execute("""CREATE TABLE evidence (
            run_id TEXT, model TEXT, task TEXT, kind TEXT, stamp TEXT NOT NULL,
            payload TEXT NOT NULL, checksum BLOB NOT NULL, score REAL, status TEXT,
            PRIMARY KEY(run_id, model, task, kind)) WITHOUT ROWID""")
        db.execute("CREATE INDEX coverage ON evidence(kind, model, task)")
        db.execute(f"PRAGMA user_version={_SCHEMA}")
    if db.execute("SELECT root FROM source").fetchone() != (str(root),):
        db.execute("DELETE FROM source")
        db.execute("DELETE FROM evidence")
        db.execute("INSERT INTO source VALUES (?)", (str(root),))


def _sync(db, root, rebuild):
    _init(db, root)
    if rebuild:
        db.execute("DELETE FROM evidence")
    old = {tuple(row[:4]): row[4] for row in db.execute(
        "SELECT run_id,model,task,kind,stamp FROM evidence")}
    for key, entry in _sources(root):
        stamp = _stamp(entry)
        if old.pop(key, None) == stamp:
            continue
        path = Path(entry.path)
        raw = path.read_bytes()
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict) or _stamp(path) != stamp:
            raise ValueError("Incomplete or changing result file")
        payload = json.dumps(data, separators=(",", ":"), ensure_ascii=True)
        score = data.get("score") if key[-1] == "score" else None
        db.execute("INSERT OR REPLACE INTO evidence VALUES (?,?,?,?,?,?,?,?,?)",
                   (*key, stamp, payload, hashlib.sha256(payload.encode()).digest(),
                    score, data.get("status")))
    db.executemany("DELETE FROM evidence WHERE run_id=? AND model=? AND task=? AND kind=?", old)


def _load(db):
    runs = []
    last_key = None
    current = None
    meta = {}
    for rid, model, task, kind, payload, checksum in db.execute(
            "SELECT run_id,model,task,kind,payload,checksum FROM evidence "
            "ORDER BY run_id,model,task,kind"):
        if not isinstance(payload, str) or hashlib.sha256(payload.encode()).digest() != checksum:
            raise _DamagedRow("Damaged cached JSON")
        value = json.loads(payload)
        if kind == "manifest":
            current = {"run_id": rid, "manifest": value, "results": []}
            if value:
                runs.append(current)
            meta = {}
        elif current and current["run_id"] == rid:
            if kind == "meta":
                meta[model] = value
            elif kind == "metrics" and value:
                last_key = (rid, model, task)
                current["results"].append({**throughput.refresh(value), "score": {}, "model_meta": meta.get(model, {})})
            elif kind == "score" and current["results"]:
                last = current["results"][-1]
                if last_key == (rid, model, task):
                    last["score"] = value
    counts = list(db.execute("SELECT model,task,count(*) FROM evidence "
                             "WHERE kind='score' GROUP BY model,task"))
    db.commit()
    return runs, counts


def snapshot(root, *, rebuild=False):
    """Synchronize and read a coherent snapshot. Fall back on lock or I/O errors."""
    path = database()
    if not root.is_dir():
        return None
    with _LOCK:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            if (not path.resolve().is_relative_to(config.PRIVATE_DIR.resolve())
                    or path.is_symlink() or (path.exists() and path.stat().st_nlink != 1)):
                return None
            for attempt in range(2):
                try:
                    with closing(sqlite3.connect(path, timeout=.5)) as db:
                        _sync(db, root.resolve(), rebuild or attempt == 1)
                        return _load(db)
                except sqlite3.DatabaseError as exc:
                    if attempt or getattr(exc, "sqlite_errorcode", None) not in (
                            sqlite3.SQLITE_CORRUPT, sqlite3.SQLITE_NOTADB):
                        raise
                    path.unlink(missing_ok=True)
                except _DamagedRow:
                    if attempt:
                        raise
        except (OSError, ValueError, sqlite3.Error, TypeError, OverflowError):
            return None
