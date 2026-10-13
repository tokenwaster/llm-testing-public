
import fnmatch
import hashlib
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from . import config, report, scoring
from .tasks import load_tasks
from .util import read_json, read_jsonl, write_json


def rescore(selector="*", progress=print, force: bool = False) -> int:
    from .util import keep_awake
    with keep_awake():
        return _rescore(selector, progress, force=force)


def _matches(task_id: str, selector) -> bool:
    if isinstance(selector, (list, set, tuple)):
        return task_id in selector
    return fnmatch.fnmatch(task_id, selector)


def _final_response(tdir) -> str | None:
    lines = read_jsonl(tdir / "transcript.jsonl")
    text = None
    for d in lines:
        if d.get("event") == "response" and d.get("text") is not None:
            text = d["text"]
    return text


class RunInProgress(Exception):
    pass


def _active_run() -> str | None:
    from .runner import active_run
    return active_run()


def save_rescore(tdir, record, task):
    """Keep the prior grade and both checker versions before replacing a score."""
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    history = tdir / 'grading-history' / stamp
    history.mkdir(parents=True)
    original = tdir / 'score.json'
    before = original.read_bytes() if original.is_file() else None
    if before is not None:
        (history / 'before-score.json').write_bytes(before)
    else:
        write_json(history / 'before-score.json', None)
    previous_checker = tdir / 'workspace' / 'test_checker.py'
    prior_audit = read_json(original, {}).get('grading_audit')
    if prior_audit:
        prior = (tdir / prior_audit / 'checker.py').resolve()
        if prior.is_relative_to(tdir.resolve()) and prior.is_file():
            previous_checker = prior
    if previous_checker.is_file():
        shutil.copy2(previous_checker, history / 'before-checker.py')
    if task.checker:
        shutil.copy2(task.checker, history / 'checker.py')
    record = dict(record, graded_task_hash=task.content_hash,
                  scorer_version=config.suite_version(),
                  grading_audit=f'grading-history/{stamp}/')
    write_json(history / 'after-score.json', record)
    write_json(history / 'audit.json', {
        'reason': 'Scorer rerun; original model output and generation metadata preserved.',
        'before_score_sha256': hashlib.sha256(before).hexdigest() if before is not None else None,
        'checker_sha256': hashlib.sha256(task.checker.read_bytes()).hexdigest() if task.checker else None,
    })
    write_json(original, record)


def _rescore(selector, progress=print, force: bool = False) -> int:
    active = _active_run()
    if active and not force:
        raise RunInProgress(
            f"run {active} is still executing. Rescoring competes for the CPU "
            "that timing-sensitive checkers (ag-006, the webapp lane) measure "
            "against, which can wrongly zero a correct submission. Wait for the "
            "run to finish, or pass --force if you accept that risk.")

    tasks = {t.id: t for t in load_tasks(include_staging=True)}
    n = 0
    skipped_human: list[str] = []
    for run_dir in sorted(p for p in config.RUNS_DIR.iterdir() if p.is_dir()):
        manifest = read_json(run_dir / "run.json", {})
        if manifest and not manifest.get("finished"):
            progress(f"{run_dir.name}: still running — skipped")
            continue
        for model_dir in sorted(p for p in run_dir.iterdir() if p.is_dir()):
            for tdir in sorted(p for p in model_dir.iterdir() if p.is_dir()):
                task = tasks.get(tdir.name)
                if not task or not _matches(tdir.name, selector):
                    continue
                old = read_json(tdir / "score.json", {})
                metrics = read_json(tdir / "metrics.json")
                if not metrics:
                    continue
                if any(a.get("over_cap_tokens") for a in
                       (metrics.get("attempts") or [])):
                    over = next(a["over_cap_tokens"] for a in metrics["attempts"]
                                if a.get("over_cap_tokens"))
                    rec = {"status": "scored", "score": 0.0,
                           "scored_by": "harness",
                           "summary": (f"over the fleet token budget "
                                       f"({over:,} output tokens)")}
                    if old.get("scored_by") == "human":
                        rec["voided_human_score"] = old.get("score")
                    save_rescore(tdir, rec, task)
                    progress(f"{run_dir.name} {model_dir.name} {tdir.name}: "
                             f"{old.get('score')} -> 0.0  <-- over budget")
                    n += 1
                    continue
                if old.get("scored_by") == "human":
                    skipped_human.append(f"{model_dir.name}/{tdir.name}")
                    continue
                if metrics.get('status') == 'error':
                    continue
                if task.scoring_type in ("pytest", "webapp", "response"):
                    ws = tdir / "workspace"
                    if not ws.is_dir() or old.get("status") != "scored":
                        continue
                    with tempfile.TemporaryDirectory(prefix='llmtest-rescore-') as scratch:
                        work = Path(scratch) / 'workspace'
                        shutil.copytree(ws, work, ignore=shutil.ignore_patterns(
                            '__pycache__', '.pytest_cache', '.git'))
                        rec = scoring.run_pytest_checker(task, work)
                elif task.scoring_type == "answer":
                    text = _final_response(tdir)
                    if text is None:
                        continue
                    rec = scoring.score_answer(task, text)
                else:
                    continue
                rec["summary"] += " (rescored)"
                save_rescore(tdir, rec, task)
                mark = "" if old.get("score") == rec["score"] else "  <-- changed"
                progress(f"{run_dir.name} {model_dir.name} {tdir.name}: "
                         f"{old.get('score')} -> {rec['score']}{mark}")
                n += 1
    report.generate_all()
    if skipped_human:
        progress(f"{len(skipped_human)} human-graded result(s) LEFT ALONE: "
                 + ", ".join(skipped_human))
    progress(f"{n} result(s) rescored; reports regenerated")
    return n
