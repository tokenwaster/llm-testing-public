import json
from pathlib import Path
import sqlite3
from unittest.mock import Mock

import pytest

from harness import config, report, result_index, render_cache, lmstudio, gguf
from harness.util import write_json


@pytest.fixture
def dataset(tmp_path, monkeypatch):
    for field, name in (("RUNS_DIR", "runs"), ("REPORTS_DIR", "reports"),
                        ("TASKS_DIR", "tasks"), ("STAGING_DIR", "tasks-staging"),
                        ("MODELS_DIR", "models"), ("PRIVATE_DIR", "private"),
                        ("PRIVATE_RUNS_DIR", "private/runs"), ("ARCHIVE_DIR", "archive"),
                        ("SPECIAL_DIR", "special")):
        monkeypatch.setattr(config, field, tmp_path / name)
    monkeypatch.setattr(config, "is_operator_build", lambda: True)
    monkeypatch.setattr(lmstudio, "SERVER_LOG_DIR", tmp_path / "logs")
    monkeypatch.setattr(gguf, "_MODELS_DIR", tmp_path / "weights")
    from harness import registry
    monkeypatch.setattr(registry, "load_models", lambda *args, **kwargs: [])
    monkeypatch.setattr(report, "_registry", lambda: {})
    monkeypatch.setattr(report, "_model_prefs", lambda: ({}, set()))
    monkeypatch.setattr(report, "_model_ids", lambda: {})
    for task in ("rs-001", "rs-002"):
        folder = config.TASKS_DIR / "reasoning" / task
        folder.mkdir(parents=True)
        (folder / "prompt.md").write_text("Synthetic prompt")
        (folder / "meta.yaml").write_text(f"id: {task}\ncategory: reasoning\ntier: 1\n"
                                           "title: Example\nscoring: {type: answer, answer: 1}\n")
    return tmp_path


def result(run, model, task, value):
    folder = config.RUNS_DIR / run
    cell = folder / model / task
    cell.mkdir(parents=True, exist_ok=True)
    write_json(folder / "run.json", dict(run_id=run, models=[model], tasks=[{"id": task}],
               started="2026-10-01T01:00:00+00:00", finished="2026-10-01T01:01:00+00:00",
               suite_version="0.7.36", tag="", mode="serial", env={}))
    write_json(cell.parent / "model_meta.json", {"local": False})
    write_json(cell / "metrics.json", dict(run_id=run, model=model, task=task,
               task_hash="fixture", category="reasoning", tier=1, attempts=[], n_attempts=1,
               n_retries=0, tokens_in=10, tokens_out=5, wall_ms=30, status="ok",
               turns=1, cost_usd=.001, started="2026-10-01T01:00:00+00:00"))
    write_json(cell / "score.json", {"score": value, "status": "scored", "summary": "fixture"})
    return cell


def direct():
    return report._read_snapshot(config.RUNS_DIR, indexed=False)[0]


def test_historical_timing_recalculated_without_rewriting_evidence(dataset):
    cell = result("r1", "sample", "rs-001", .75)
    path = cell / "metrics.json"
    metrics = json.loads(path.read_bytes())
    metrics.update(gen_tokens_per_sec=50000, prefill_tokens_per_sec=99999,
                   attempts=[dict(tokens_out=5, tokens_in=10, ttft_ms=29.9, total_ms=30)])
    write_json(path, metrics)
    before = [p.read_bytes() for p in (path, cell / "score.json")]
    runs, _ = report.dashboard_snapshot()
    assert runs == direct()
    row = runs[0]["results"][0]
    assert row["effective_tokens_per_sec"] == pytest.approx(5000 / 30)
    assert row["gen_tokens_per_sec"] is row["prefill_tokens_per_sec"] is None
    assert row["score"]["score"] == .75
    assert before == [p.read_bytes() for p in (path, cell / "score.json")]


def test_index_matches_json_through_edit_delete_and_repeat(dataset):
    a = result("r1", "alpha", "rs-001", 1)
    b = result("r2", "alpha", "rs-001", 0)
    runs, counts = report.dashboard_snapshot()
    assert runs == direct()
    assert counts == [("alpha", "rs-001", 2)]
    assert report.collect_task_data(runs)["rs-001"]["agg"]["alpha"]["score"]["score"] == .5
    runs[0]["results"][0]["score"]["score"] = 123
    assert report.load_all_runs() == direct()
    write_json(a / "score.json", {"status": "scored", "score": .25})
    write_json(a.parent / "model_meta.json", {"local": True})
    (b / "score.json").unlink()
    runs, counts = report.dashboard_snapshot()
    assert runs == direct() and counts == [("alpha", "rs-001", 1)]
    assert report.collect_task_data(runs)["rs-001"]["agg"]["alpha"]["score"]["score"] == .25
    (a / "metrics.json").unlink()
    assert report.load_all_runs() == direct()
    (b.parent.parent / "run.json").unlink()
    assert report.load_all_runs() == []


def test_index_disposable_and_repairable(dataset, monkeypatch):
    result("r1", "alpha", "rs-001", .125)
    expected = direct()
    assert report.load_all_runs() == expected
    db = result_index.database()
    assert db.is_file()
    db.unlink()
    assert report.load_all_runs() == expected and db.is_file()
    db.write_bytes(b"invalid sqlite file")
    assert report.load_all_runs() == expected
    with sqlite3.connect(db) as con:
        con.execute("UPDATE evidence SET payload='{}' WHERE kind='score'")
    con.close()
    assert report.load_all_runs() == expected
    monkeypatch.setattr(result_index.sqlite3, "connect", Mock(side_effect=sqlite3.OperationalError("busy")))
    runs, counts = report.dashboard_snapshot()
    assert runs == expected and counts == [("alpha", "rs-001", 1)]


def test_warm_index_only_opens_changed_json(dataset, monkeypatch):
    a = result("r1", "alpha", "rs-001", 1)
    report.load_all_runs()
    reads = []
    original = Path.read_bytes
    def tracked(path):
        if path.is_relative_to(config.RUNS_DIR):
            reads.append(path)
        return original(path)
    monkeypatch.setattr(Path, "read_bytes", tracked)
    report.load_all_runs()
    assert reads == []
    write_json(a / "score.json", {"score": 0, "status": "scored"})
    report.load_all_runs()
    assert reads == [a / "score.json"]


def output(root):
    return {p.relative_to(root): p.read_bytes() for p in root.rglob("*")
            if p.is_file() and p.name != report._STAMP_NAME}


def test_incremental_matches_clean_render(dataset, monkeypatch):
    a = result("r1", "alpha", "rs-001", 1)
    result("r2", "beta", "rs-002", .5)
    out = config.REPORTS_DIR
    report.generate_all()
    before = output(out)
    for name in ("build_run_report", "build_task_report", "build_model_report"):
        monkeypatch.setattr(report, name, Mock(wraps=getattr(report, name)))
    report.generate_all()
    report.build_run_report.assert_not_called()
    write_json(a / "score.json", {"score": .9, "status": "scored", "summary": "changed"})
    report.generate_all()
    assert [call.args[0]["run_id"] for call in report.build_run_report.call_args_list] == ["r1"]
    assert [call.args[0] for call in report.build_task_report.call_args_list] == ["rs-001"]
    assert [call.args[0] for call in report.build_model_report.call_args_list] == ["alpha"]
    assert before != output(out)
    full = dataset / "clean"
    report.generate_all(out_dir=full)
    assert output(full) == output(out)
    (a / "transcript.jsonl").write_text('{"event":"response","text":"updated transcript"}\n')
    report.generate_all()
    assert "updated transcript" in (out / "tasks/rs-001.html").read_text(encoding="utf8")
    (out / "tasks/rs-002.html").unlink()
    report.generate_all()
    assert (out / "tasks/rs-002.html").is_file()
    (a / "metrics.json").unlink()
    report.generate_all()
    assert not (out / "runs/r1.html").exists()
    assert not (out / "tasks/rs-001.html").exists()
    assert not (out / "models/alpha.html").exists()
    assert not list(out.glob("*.sqlite*"))


def test_public_site_uses_json_even_without_index(dataset, monkeypatch):
    result("r1", "alpha", "rs-001", 1)
    monkeypatch.setattr(result_index, "snapshot", Mock(side_effect=AssertionError("index used")))
    out = dataset / "site"
    report.generate_all(out_dir=out, public_nav=True)
    assert (out / "index.html").is_file() and (out / "downloads/results.csv").is_file()
    assert not result_index.database().exists()
    assert not (out / report._STAMP_NAME).exists()
    assert all(b"sqlite3" not in data for data in output(out).values())


def test_interrupted_render_recovers(dataset, monkeypatch):
    cell = result("r1", "alpha", "rs-001", 1)
    report.generate_all()
    write_json(cell / "score.json", {"score": .25, "status": "scored"})
    with monkeypatch.context() as m:
        m.setattr(report, "build_index", Mock(side_effect=RuntimeError("interrupted")))
        with pytest.raises(RuntimeError, match="interrupted"):
            report.generate_all()
    assert not (config.REPORTS_DIR / report._STAMP_NAME).exists()
    report.generate_all()
    assert json.loads((config.REPORTS_DIR / "downloads/results.json").read_bytes())[
        "models"]["alpha"]["cells"]["rs-001"]["score"] == .25


def test_new_run_only_refreshes_affected_run_pages(dataset, monkeypatch):
    result("r1", "alpha", "rs-001", 1)
    report.generate_all()
    page = config.REPORTS_DIR / "runs/r1.html"
    before = render_cache.stamp(page)
    result("r2", "beta", "rs-002", .5)
    write_json(config.RUNS_DIR / "r2/run.json", dict(run_id="r2", models=["beta"], tasks=[],
               started="2026-10-02T00:00:00", finished="2026-10-02T00:02:00", suite_version="0.7"))
    monkeypatch.setattr(report, "build_run_report", Mock(wraps=report.build_run_report))
    report.generate_all()
    assert render_cache.stamp(page) == before
    assert [c.args[0]["run_id"] for c in report.build_run_report.call_args_list] == ["r2"]
    incremental = output(config.REPORTS_DIR)
    report.generate_all(rebuild=True)
    assert incremental == output(config.REPORTS_DIR)


def test_unfinished_result_and_missing_score_do_not_count(dataset):
    cell = result("r1", "alpha", "rs-001", 1)
    score = cell / "score.json"
    score.unlink()
    runs, counts = report.dashboard_snapshot()
    assert not counts and runs[0]["results"][0]["score"] == {}
    for status in ("pending", "unscored"):
        write_json(score, {"status": status, "score": None})
        assert report.dashboard_snapshot()[1] == []
    write_json(score, {"status": "scored", "score": 0})
    assert report.dashboard_snapshot()[1] == [("alpha", "rs-001", 1)]
    score.write_text('{"status":')
    assert report.load_all_runs() == direct()
    write_json(score, {"score": .75, "status": "scored"})
    assert report.load_all_runs()[0]["results"][0]["score"]["score"] == .75


def test_archive_invalidates_legacy_speed_pages(dataset):
    from harness import archive
    rel = "datasets/v0.6/models/fixture.html"
    page = config.REPORTS_DIR / rel
    assert archive.needs_render(rel)
    page.parent.mkdir(parents=True)
    page.write_text("<head></head>")
    assert archive.needs_render(rel)
    page.write_text('<head>' + ' ' * 8000 + '<meta name="suite-throughput" content="request-v1"></head>')
    assert not archive.needs_render(rel)
    assert not archive.needs_render("datasets/v0.6/../../unrelated.html")


def test_archive_and_special_are_not_live_scores(dataset):
    result("r1", "alpha", "rs-001", 1)
    for base in (config.SPECIAL_DIR, config.PRIVATE_RUNS_DIR, config.ARCHIVE_DIR / "v0.6/runs"):
        write_json(base / "r2/alpha/rs-001/score.json", {"score": 0, "status": "scored"})
    runs, counts = report.dashboard_snapshot()
    assert counts == [("alpha", "rs-001", 1)]
    assert runs == direct()


def test_exports_reject_database_files(dataset):
    from harness import boundary
    site = dataset / "public"
    site.mkdir()
    (site / "results.sqlite3-wal").write_bytes(b"fixture")
    with pytest.raises(RuntimeError, match="private file"):
        boundary.guard_tree(site)


def test_staging_results_and_shared_template_invalidation(dataset, monkeypatch):
    import shutil
    result("r1", "alpha", "rs-001", 1)
    result("r2", "beta", "rs-002", .25)
    report.generate_all()
    staged = config.STAGING_DIR / "reasoning"
    staged.mkdir(parents=True)
    shutil.move(config.TASKS_DIR / "reasoning/rs-002", staged / "rs-002")
    assert [r["run_id"] for r in report.load_all_runs()] == ["r1"]
    report.generate_all()
    assert not (config.REPORTS_DIR / "runs/r2.html").exists()
    monkeypatch.setattr(report, "build_run_report", Mock(wraps=report.build_run_report))
    monkeypatch.setattr(render_cache, "shared_inputs", lambda: "changed")
    report.generate_all()
    report.build_run_report.assert_called_once()


def test_current_index_is_not_shared_across_private_and_public(dataset, monkeypatch):
    result("r1", "alpha", "rs-001", 1)
    report.generate_all()
    monkeypatch.setattr(result_index, "snapshot", Mock(side_effect=AssertionError("index used")))
    site = dataset / "static"
    report.generate_all(out_dir=site, public_nav=True)
    assert not list(site.rglob("*.sqlite*"))
    assert not (site / report._STAMP_NAME).exists()
    assert "github.com/tokenwaster" in (site / "downloads/results.json").read_text(encoding="utf8")


def test_rebuild_repairs_an_undetectable_same_stamp_edit(dataset, monkeypatch):
    cell = result("r1", "alpha", "rs-001", .25)
    monkeypatch.setattr(result_index, "_stamp", lambda f: "fixed")
    report.generate_all()
    write_json(cell / "score.json", {"status": "scored", "score": .75})
    report.generate_all(rebuild=True)
    assert report.load_all_runs() == direct()
    assert json.loads((config.REPORTS_DIR / "downloads/results.json").read_bytes())[
        "models"]["alpha"]["cells"]["rs-001"]["score"] == .75


def test_private_snapshot_filters_and_timeout_risks(dataset):
    from harness import fit, runner
    from harness.registry import Model
    cell = result("r1", "alpha", "rs-001", 1)
    metrics = json.loads((cell / "metrics.json").read_bytes())
    metrics.update(sampling_used={"temperature": 0.2}, attempts=[{"total_ms": 500000}])
    write_json(cell / "metrics.json", metrics)
    models = [Model(name="alpha", provider="openai", model="alpha", temperature=.2)]
    tasks = list(report._task_defs().values())
    runs, counts = report.dashboard_snapshot()
    assert runner.sampling_drift(models, runs=runs) == runner.sampling_drift(models)
    assert fit.timeout_risks(tasks, runs=runs) == fit.timeout_risks(tasks)
    assert counts == [("alpha", "rs-001", 1)]


def test_changing_a_transcript_skips_unrelated_builders(dataset, monkeypatch):
    from harness import experience
    cell = result("r1", "alpha", "rs-001", 1)
    report.generate_all()
    for module, name in ((experience, "write_choices"), (experience, "write_stories"),
                         (report, "build_index"), (report, "build_run_report"),
                         (report, "build_model_report")):
        monkeypatch.setattr(module, name, Mock(side_effect=AssertionError(name)))
    (cell / "transcript.jsonl").write_text('{"event":"response","text":"new evidence"}')
    report.generate_all()
    assert "new evidence" in (config.REPORTS_DIR / "tasks/rs-001.html").read_text(encoding="utf8")


def test_static_downloads_and_comparisons_follow_leader_changes(dataset):
    for m in ("alpha", "beta", "gamma", "delta"):
        for i in (1, 2):
            result(m + str(i), m, f"rs-00{i}", .9 if m != "delta" else 0)
    report.generate_all()
    out = config.REPORTS_DIR
    assert len(list(out.glob("compare--*.html"))) == 3
    (out / "downloads/results.csv").unlink()
    report.generate_all()
    assert (out / "downloads/results.csv").is_file()
    for i in (1, 2):
        result("delta" + str(i), "delta", f"rs-00{i}", 1)
    report.generate_all()
    assert len(list(out.glob("compare--*.html"))) == 3
    assert len(list(out.glob("compare--delta--*.html"))) == 2
    report.generate_all(out_dir=dataset / "clean")
    assert output(out) == output(dataset / "clean")


def test_incomplete_source_rolls_back_without_rebuilding(dataset, monkeypatch):
    cell = result("r1", "alpha", "rs-001", 1)
    report.load_all_runs()
    sync = Mock(wraps=result_index._sync)
    monkeypatch.setattr(result_index, "_sync", sync)
    (cell / "score.json").write_text("{")
    assert report.load_all_runs() == direct()
    assert sync.call_count == 1
    write_json(cell / "score.json", {"score": .75})
    assert report.load_all_runs() == direct()


def test_changed_story_replaces_artifact_and_removes_stale_page(dataset, monkeypatch):
    from harness import experience
    monkeypatch.setattr(experience, "STORIES", [dict(next(s for s in experience.STORIES if s["id"] == "maze-memory"), task="rs-001")])
    cell = result("r1", "alpha", "rs-001", 1)
    write_json(cell / "score.json", {"score": 1, "status": "scored", "graded_task_hash": report._task_defs()["rs-001"].content_hash})
    app = cell / "workspace/app.html"
    app.parent.mkdir()
    app.write_text("<p>First</p>")
    report.generate_all()
    artifacts = config.REPORTS_DIR / "assets/artifacts"
    first, = artifacts.glob("*.txt")
    page = config.REPORTS_DIR / "stories/maze-memory.html"
    assert first.name in page.read_text(encoding="utf8")
    app.write_text("<p>Replacement</p>")
    report.generate_all()
    second, = artifacts.glob("*.txt")
    assert second != first and second.name in page.read_text(encoding="utf8")
    note = page.with_name("unrelated.html")
    note.write_text("Keep")
    (cell / "score.json").unlink()
    report.generate_all()
    assert not page.exists() and not second.exists()
    assert note.read_text() == "Keep"


def test_overview_partial_coverage(dataset):
    result("r1", "alpha", "rs-001", 0)
    result("r2", "alpha", "rs-002", 1)
    result("r3", "beta", "rs-001", 1)
    result("r4", "beta", "rs-001", 1)
    cell = result("r5", "beta", "rs-002", 1)
    (cell / "score.json").unlink()
    page = report.generate_all().read_text(encoding="utf8")
    assert '0.500</div><div class="k">Fleet score' in page
    page = (config.REPORTS_DIR / "rankings.html").read_text(encoding="utf8")
    assert 'partial · 1/2 · 50.0%' in page
    assert 'class="mx-row partial" data-all="1.0"' in (config.REPORTS_DIR / "matrix.html").read_text(encoding="utf8")
    for cls in ("pcov", "num lenscov"):
        page = (config.REPORTS_DIR / ("matrix.html" if cls == "pcov" else "rankings.html")).read_text(encoding="utf8")
        label = page.split(f'class="{cls}" data-all="1/2 · 50.0%"')[1].split(">")[0]
        assert 'data-frontier="1/1 · 100.0%"' in label
        assert 'data-easy="0/1 · 0.0%"' in label
        assert 'data-hard="0/0 · —"' in label
    write_json(cell / "score.json", {"status": "scored", "score": 1})
    page = report.generate_all().read_text(encoding="utf8")
    assert '0.750</div><div class="k">Fleet score' in page
    assert 'class="mx-row partial"' not in (config.REPORTS_DIR / "matrix.html").read_text(encoding="utf8")


def test_overview_without_ranked_models(dataset):
    result("r1", "alpha", "rs-001", 1)
    page = report.generate_all().read_text(encoding="utf8")
    assert 'class="k">Fleet score' not in page
    assert 'class="k">Leader' not in page
    page = (config.REPORTS_DIR / "rankings.html").read_text(encoding="utf8")
    assert 'partial · 1/2 · 50.0%' in page


def test_cli_receipts_and_estimates_are_separate_from_charges(dataset, monkeypatch):
    from harness.registry import Model
    from harness import apicost
    name = "codex-cli-example"
    model = Model(name, "codex-cli", "example", pricing_set=True,
                  pricing={"input_per_mtok": 2, "output_per_mtok": 10, "cache_read_per_mtok": .2})
    monkeypatch.setattr(report, "_registry", lambda: {name: model})
    monkeypatch.setattr(apicost, "cli_overhead_for", lambda _: None)
    cell = result("r1", name, "rs-001", 1)
    data = json.loads((cell / "metrics.json").read_bytes())
    attempt = dict(n=1, tokens_in=100000, cache_read_tokens=50000, tokens_out=1000,
                   total_ms=30, identity={"status": "unverified", "requested": "example"})
    data.update(attempts=[attempt], tokens_in=100000, tokens_out=1000, cost_usd=999)
    write_json(cell / "metrics.json", data)
    report.generate_all()
    assert "unverified" in (config.REPORTS_DIR / "matrix.html").read_text(encoding="utf8")
    for filename in ("rankings.html", "runs/r1.html", "models/codex-cli-example.html", "tasks/rs-001.html"):
        page = (config.REPORTS_DIR / filename).read_text(encoding="utf8")
        assert "$0.1200" in page and "$999" not in page, filename
        if filename == "runs/r1.html":
            assert "unverified" in page


def test_overview_navigation_offline(dataset, monkeypatch):
    from playwright.sync_api import sync_playwright
    from harness import registry
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(config.ROOT / ".pw-browsers"))
    models = [registry.Model(m, "openai", m, local=m == "gpu") for m in ("gpu", "paid")]
    monkeypatch.setattr(registry, "load_models", lambda *args, **kw: models)
    monkeypatch.setattr(gguf, "footprint", lambda _: dict(weights_gb=10, kv_fixed_gb=0,
                        kv_per_tok_gb=.0001, native_ctx=131072, quant="Q4"))
    for m in models:
        for i in (1, 2):
            cell = result(m.name + str(i), m.name, f"rs-00{i}", 1)
            metrics = json.loads((cell / "metrics.json").read_bytes())
            metrics.update(cost_source="list" if m.local else "billed", gen_tokens_per_sec=50)
            write_json(cell / "metrics.json", metrics)
            if m.local:
                write_json(cell.parent / "model_meta.json", dict(local=True, gpu=dict(energy_wh=10, vram_peak_mb=10240)))
    out = dataset / "static"
    report.generate_all(out_dir=out, public_nav=True)
    html = (out / "index.html").read_text(encoding="utf8")
    assert "/dashboard" not in html
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--disable-gpu"])
        page = browser.new_page(offline=True)
        page.set_default_timeout(3000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("**/*", lambda r: r.fulfill(path=out / r.request.url.split("/")[-1])
                   if r.request.url.endswith(".html") else r.abort())
        page.goto("http://fixture.invalid/index.html")
        assert page.locator(".decision .pick").count() == 4
        assert not page.locator("#standings").count()
        page.locator('.jump-bar a[href="rankings.html"]').click()
        assert page.locator("#standings").is_visible()
        page.select_option("#rank-by","eff")
        assert "frontier" in page.locator("#rankwhat").inner_text()
        page.fill("#rank-search","paid")
        assert page.locator("#standings tr[data-kind]:visible").count() == 1
        page.fill("#rank-search","")
        assert page.locator("#standings tr[data-kind]:visible").count() == 2
        page.goto("http://fixture.invalid/efficiency.html")
        assert "API receipts" in page.locator("#efficiency").inner_text()
        assert "GPU electricity" in page.locator("#efficiency").inner_text()
        assert page.locator("#efficiency tbody tr").count() == 2
        for width in (390,768,1440):
            page.set_viewport_size(dict(width=width,height=850))
            page.goto("http://fixture.invalid/hardware.html")
            page.locator("#guide-context").wait_for(state="visible")
            page.select_option("#guide-context","3")
            assert "No qualifying fit" in page.locator("#gpu-picks").inner_text()
            page.select_option("#guide-context","0")
            assert page.locator("#gpu-picks a").count() == 4
            assert "Estimated fit" in page.locator("#gpu-evidence").inner_text()
            assert "low confidence" in page.locator("#gpu-evidence").inner_text()
            assert page.locator("#gpu-evidence [data-need]:visible").count() == 1
            assert page.locator("#gpu-evidence [data-evidence]:visible").count() == 1
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors
        browser.close()


def test_paired_gguf_reports_are_linked_and_preserve_scores(dataset, monkeypatch):
    from harness import registry
    from playwright.sync_api import sync_playwright
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(config.ROOT / ".pw-browsers"))
    models = []
    for i, precision in enumerate(("Q4_K_M", "Q6_K")):
        model = registry.Model("tiny-" + precision.lower(), "openai", "tiny@" + precision.lower(),
                               local=True, family="Tiny", quantization=precision, variant_group="tiny")
        models.append(model)
        cell = result(f"r{i}", model.name, "rs-001", .5 + i*.5)
        manifest = cell.parents[1] / "run.json"
        run = json.loads(manifest.read_bytes())
        run.update(env={"gpu":"fixture"}, model_sampling={model.name:{"max_tokens":32768}})
        write_json(manifest, run)
        metrics = json.loads((cell/"metrics.json").read_bytes())
        metrics.update(task_hash=report._task_defs()["rs-001"].content_hash, sampling_used={"top_p":.99},
                       weights=dict(gguf_file=model.name+".gguf", verified=True, variant_group="tiny",
                                    quantization=precision, gguf_bytes=(8+i*2)*10**9),
                       context=dict(loaded=49152), gen_tokens_per_sec=30)
        write_json(cell/"metrics.json", metrics)
        write_json(cell.parent/"model_meta.json", {"local":True, "gpu":{"vram_peak_mb":11000,"energy_wh":1}})
    monkeypatch.setattr(registry, "load_models", lambda *args, **kwargs: models)
    monkeypatch.setattr(report, "_registry", lambda:{m.name:m for m in models})
    original = output(config.RUNS_DIR)
    report.generate_all()
    for filename in ["index.html","compare.html","choose.html","runs/r0.html","models/tiny-q4_k_m.html"]:
        assert "Q4_K_M" in (config.REPORTS_DIR / filename).read_text(encoding="utf8")
    assert "quantizations.html#quant-1" in (config.REPORTS_DIR / "index.html").read_text(encoding="utf8")
    public = dataset / "published"
    report.generate_all(out_dir=public, public_nav=True)
    page_data = (public / "quantizations.html").read_text(encoding="utf8")
    assert 'id="quant-1"' in page_data and str(dataset) not in page_data
    for root in (config.REPORTS_DIR, public):
        for filename in ("quantizations.html", "tasks/rs-001.html", "models/tiny-q4_k_m.html", "runs/r0.html"):
            page_text = (root / filename).read_text(encoding="utf8")
            assert "Tiny · Q4_K_M" in page_text, filename
        assert "Tiny · Q4_K_M vs Tiny · Q6_K" in (root / "quantizations.html").read_text(encoding="utf8")
    assert output(config.RUNS_DIR) == original
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--disable-gpu"])
        page = browser.new_page(offline=True)
        page.set_default_timeout(2500)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("**/*", lambda r: r.fulfill(path=public / r.request.url.split("/")[-1]))
        page.goto("http://fixture.invalid/compare.html")
        assert "largest mean lead" in page.locator("#compare-takeaways").inner_text()
        page.locator("button[data-view=frontier]").click()
        assert "No shared scored tasks" in page.locator("#compare-takeaways").inner_text()
        page.locator("button[data-view=all]").click()
        page.fill("#searchB","Q6_K")
        assert page.locator("#selB option").count() == 1
        page.fill("#searchB","")
        page.goto("http://fixture.invalid/quantizations.html#quant-1")
        for width in (390, 768, 1440):
            page.set_viewport_size({"width":width, "height":850})
            assert page.locator("#quant-1 table").first.is_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors
        browser.close()


def test_precision_viewer_loads_only_selected_trials_and_refreshes_assets(dataset, monkeypatch):
    from playwright.sync_api import sync_playwright
    from harness import registry
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(config.ROOT / ".pw-browsers"))
    models = [registry.Model("local-" + q.lower(), "openai", "local@" + q.lower(), local=True,
                             family="Tiny", quantization=q, variant_group="tiny")
              for q in ("Q4_K_M", "Q6_K", "BF16")]
    monkeypatch.setattr(registry, "load_models", lambda *a, **k: models)
    monkeypatch.setattr(report, "_registry", lambda: {m.name:m for m in models})
    task = "rs-001"
    attack = '</pre><img src=x onerror="window.bad=true">' + "A"*6000 + " last line"
    for i, (idx, score, text) in enumerate([(0,0,"first run"), (0,.5,attack), (1,1,"second model"),
                                            (0,1,"unmatched newer trial"), (2,0,"other context")]):
        m = models[idx]
        cell = result("r" + str(i), m.name, task, score)
        manifest = cell.parents[1] / "run.json"
        run = json.loads(manifest.read_bytes())
        run.update(env={"gpu":"fixture"}, model_sampling={m.name:{"max_tokens":32768}})
        write_json(manifest, run)
        metrics = json.loads((cell/"metrics.json").read_bytes())
        metrics.update(task_hash=report._task_defs()[task].content_hash, sampling_used={},
                       weights=dict(gguf_file=m.name+".gguf", verified=True, variant_group="tiny",
                                    quantization=m.quantization, gguf_bytes=(8+idx*2)*10**9),
                       context=dict(loaded=131072 if i == 3 else 49152 if idx != 2 else 65536))
        write_json(cell/"metrics.json", metrics)
        write_json(cell.parent/"model_meta.json", {"local":True})
        event = dict(event="response", text=text, attempt=1)
        (cell/"transcript.jsonl").write_text(json.dumps(event),encoding="utf8")
    original = output(config.RUNS_DIR)
    report.generate_all()
    public = dataset / "published"
    report.generate_all(out_dir=public, public_nav=True)
    assert original == output(config.RUNS_DIR)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--disable-gpu"])
        for root in (config.REPORTS_DIR, public):
            assert len(list((root/"assets/quant").glob("*.json"))) == 5
            page = browser.new_page(offline=True)
            page.set_default_timeout(3000)
            errors, fetched = [], []
            page.on("pageerror", lambda e: errors.append(str(e)))

            def serve(route):
                name = route.request.url.split(".invalid/")[-1].split("?")[0]
                if name.startswith("assets/quant/"):
                    fetched.append(name)
                path = root / name
                if path.is_file():
                    route.fulfill(path=path)
                else:
                    route.abort()
            page.route("**/*",serve)
            page.goto("http://fixture.invalid/quantizations.html")
            assert not fetched
            assert "+0.7500" in page.locator("#quant-impact").inner_text()
            assert page.locator(".q-stats b").all_text_contents() == ["1","1","1","0"]
            page.locator("#effect-multi").check()
            assert "No tasks" in page.locator("#effect-count").inner_text()
            page.locator("#effect-multi").uncheck()
            page.locator("#quant-impact a[data-pair]").click()
            page.locator("#raw-left pre", has_text="last line").wait_for()
            assert page.locator("#raw-left pre").text_content() == attack
            assert page.locator("#raw-right pre").text_content() == "second model"
            assert len(fetched) == 2 and not page.locator("#raw-output img").count()
            assert page.locator("#raw-left a").get_attribute("href").startswith(
                "https://github.com/" if root == public else "/data/")
            assert page.locator("#raw-left select").input_value() == "r1"
            assert "Matched settings" in page.locator("#raw-match").inner_text()
            page.select_option("#raw-left select","r3")
            assert "Inspection only" in page.locator("#raw-match").inner_text()
            link = page.locator("#raw-link").get_attribute("href")
            page.goto("http://fixture.invalid/compare.html")
            page.goto(link)
            page.locator("#raw-left pre", has_text="unmatched newer trial").wait_for()
            assert "Loaded context differs" in page.locator("#raw-match").inner_text()
            page.select_option("#raw-left select","r0")
            page.locator("#raw-load").click()
            page.locator("#raw-left pre", has_text="first run").wait_for()
            link = page.locator("#raw-link").get_attribute("href")
            page.goto("http://fixture.invalid/compare.html")
            page.goto(link)
            page.locator("#raw-left pre", has_text="first run").wait_for()
            page.select_option("#raw-pair",index=1)
            assert "Loaded context differs" in page.locator("#raw-match").inner_text()
            for width in (390,768,1440):
                page.set_viewport_size({"width":width,"height":850})
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert not errors
            page.close()
        browser.close()
    transcript = cell/"transcript.jsonl"
    transcript.write_text(json.dumps({"event":"response","text":"updated evidence"}),encoding="utf8")
    report.generate_all()
    assets = config.REPORTS_DIR/"assets/quant"
    assert any("updated evidence" in p.read_text() for p in assets.glob("*.json"))
    write_json(cell/"score.json",dict(status="unscored"))
    report.generate_all()
    assert len(list(assets.glob("*.json"))) == 4


def test_profiles_consistent_in_static_and_operator_reports(dataset, monkeypatch):
    from harness import registry
    from playwright.sync_api import sync_playwright
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(config.ROOT / ".pw-browsers"))
    m = registry.Model("tiny", "openai", "tiny@q4", local=True, family="Tiny",
                       quantization="Q4", gguf_bytes=123, gguf_file="example/Tiny-GGUF/tiny-Q4.gguf",
                       temperature=1, sampling_profiles={"coding":{"temperature":.6}},
                       youtube_id="abc_123-xyz", max_tokens=32768)
    monkeypatch.setattr(registry, "load_models", lambda *a, **kw:[m])
    monkeypatch.setattr(report, "_registry", lambda: {m.name:m})
    monkeypatch.setattr(report, "_hardware_fp", lambda *a: dict(
        weights_gb=10, kv_fixed_gb=0, kv_per_tok_gb=.00001, native_ctx=65536, quant="Q4"))
    for i in (1,2):
        cell = result(f"r{i}", "tiny", f"rs-00{i}", 2-i)
        write_json(cell.parent/"model_meta.json", {"local":True})
        metrics = json.loads((cell/"metrics.json").read_bytes())
        metrics.update(status="ok" if i==1 else "error", sampling_used={"temperature":1},
                       attempts=[] if i==1 else [dict(n=1,error_kind="runaway",error="cap")],
                       weights=dict(verified=True, gguf_file=m.gguf_file, gguf_bytes=123, quantization="Q4"))
        write_json(cell/"metrics.json",metrics)
    original = output(config.RUNS_DIR)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--disable-gpu"])
        for public in [False, True]:
            root = dataset / ("public" if public else "operator")
            report.generate_all(out_dir=root, public_nav=public)
            page = browser.new_page(offline=True)
            page.set_default_timeout(3000)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))

            def serve(route):
                name = route.request.url.split(".invalid/")[-1].split("?")[0]
                path = root / name
                if path.is_file():
                    route.fulfill(path=path)
                else:
                    route.abort()
            page.route("**/*",serve)
            page.goto("http://fixture.invalid/models/tiny.html")
            sizes = ["8", "12", "16", "24", "32"]
            def options(selector):
                return page.locator(selector).evaluate("s => Array.from(s.options, o => o.value)")
            assert options("#profile-gpu") == sizes
            assert "48K" in page.locator("#profile-ctx").text_content()
            assert "1/2 scored trials passed" in page.locator("#report-card").inner_text()
            assert "Consistency" in page.locator("#efficiency").inner_text()
            page.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.copied=t}})")
            page.locator("#copy-report").click()
            assert "GPU electricity" in page.evaluate("window.copied")
            stats = page.locator(".profile-stats").inner_text()
            assert "0.500" in stats and "50.0%" in stats and "1.000" in stats
            assert page.locator("a", has_text="Watch review").get_attribute("href").endswith("abc_123-xyz")
            assert page.locator("a[href='/dashboard']").count() == int(not public)
            page.locator("a[href='#performance']").click()
            page.select_option("#profile-gpu", "8")
            assert "Partial offload" in page.locator("#profile-fit").inner_text()
            page.select_option("#profile-gpu", "32")
            assert "Estimated fit" in page.locator("#profile-fit").inner_text()
            page.select_option("#profile-ctx",label="128K")
            assert "Beyond" in page.locator("#profile-fit").inner_text()
            page.locator("a[href='#setup']").click()
            page.locator("#preset").wait_for()
            for i, temp in enumerate((.6,1,1)):
                page.select_option("#preset",str(i))
                assert page.locator(".preset:visible").count() == 1
                page.locator(".preset:visible .snippet-copy").first.click()
                assert json.loads(page.evaluate("window.copied"))["temperature"] == temp
            for w in (390,768,1440):
                page.set_viewport_size(dict(width=w,height=850))
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.goto("http://fixture.invalid/compare.html")
            assert "50.0%" in page.locator("#cmp-head").inner_text()
            assert "Score when completed" in page.locator("#cmp-head").text_content()
            page.goto("http://fixture.invalid/rankings.html")
            assert "1/2" in page.locator("#standings").inner_text()
            assert options("#gpugb") == ["0", *sizes]
            page.goto("http://fixture.invalid/choose.html?where=local&vram=48")
            assert options("select[name=vram]") == ["any", *sizes]
            assert page.locator("select[name=vram]").input_value() == "any"
            assert not errors
            page.close()
        browser.close()
    assert output(config.RUNS_DIR) == original


def test_standalone_report_navigation(dataset, monkeypatch):
    from playwright.sync_api import sync_playwright
    from urllib.parse import urlsplit
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(config.ROOT / ".pw-browsers"))
    result("r1","one","rs-001",1)
    result("r2","one","rs-002",0)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--disable-gpu"])
        for public in (True, False):
            root = dataset / ("static" if public else "operator")
            report.generate_all(out_dir=root, public_nav=public)
            page = browser.new_page(offline=True)
            page.set_default_timeout(3000)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))

            def serve(route):
                path = root / urlsplit(route.request.url).path.lstrip("/")
                if path.is_file():
                    route.fulfill(path=path)
                else:
                    route.abort()
            page.route("**/*", serve)
            for name in sorted(report.REPORT_FILES | {"compare.html"}):
                page.goto("http://fixture.invalid/" + name)
                assert page.locator(".suite-links [aria-current] > span").text_content() == page.locator("h1").text_content(), name
                assert page.locator(".suite-links a[href*='#']").count() == 0
                assert page.locator("#standings").count() == int(name == "rankings.html")
                assert page.locator("#quantizations").count() == int(name == "quantizations.html")
                assert page.locator("#selA").count() == int(name == "compare.html")
                assert page.locator("#history").count() == int(name == "history.html")
                for w in (390, 768, 1440):
                    page.set_viewport_size(dict(width=w,height=850))
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (name,w)
                assert not errors, (name,errors)
            page.goto("http://fixture.invalid/index.html#rankings")
            page.wait_for_url("**/rankings.html#rankings")
            page.goto("http://fixture.invalid/compare.html#quantizations")
            page.wait_for_url("**/quantizations.html#quantizations")
            page.close()
        browser.close()


def test_effort_reports_preserve_old_trials_and_current_defaults(dataset, monkeypatch):
    from harness import registry, profiles
    model = registry.Model("kimi", "openai", "kimi-k3.1-pro", base_url="https://api.moonshot.ai/v1")
    monkeypatch.setattr(report, "_registry", lambda: {"kimi":model})
    monkeypatch.setenv("CLAUDE_EFFORT_LEVEL", "bogus-claude-setting")
    result("r1","kimi","rs-001",1)
    cell = result("r2","kimi","rs-001",0)
    result("r3","kimi","rs-002",1)
    metrics = json.loads((cell/"metrics.json").read_bytes())
    write_json(cell/"metrics.json",dict(metrics, **profiles.effort_record(model)))
    original = output(config.RUNS_DIR)
    for public in (False, True):
        root = dataset / ("public" if public else "private-site")
        report.generate_all(out_dir=root, public_nav=public)
        def page(name):
            return (root/name).read_text(encoding="utf8")
        profile = page("models/kimi.html")
        assert "Inherited · documented default max" in profile
        assert "Mixed" in profile and "Unrecorded" in profile
        assert "bogus-claude-setting" not in profile
        assert "documented default max" not in page("runs/r1.html")
        for name in ("runs/r2.html", "tasks/rs-001.html", "matrix.html", "compare.html",
                     "downloads/results.csv", "downloads/results.json"):
            assert "documented default max" in page(name), name
        cell = json.loads(page("downloads/results.json"))["models"]["kimi"]["cells"]["rs-001"]
        assert cell["score"] == .5 and "Mixed" in cell["effort"]
    assert output(config.RUNS_DIR) == original


def test_lookup_to_rankings_and_compare_on_both_sites(dataset, monkeypatch):
    from urllib.parse import parse_qs, urlsplit
    from playwright.sync_api import sync_playwright
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(config.ROOT / ".pw-browsers"))
    for name in ("alpha","beta","partial"):
        result(name+"1",name,"rs-001",1)
        if name != "partial":
            result(name+"2",name,"rs-002",0)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--disable-gpu"])
        for public in (True,False):
            root = dataset / ("public-nav" if public else "private-nav")
            report.generate_all(out_dir=root,public_nav=public)
            page = browser.new_page(offline=True)
            page.set_default_timeout(3500)
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))

            def serve(route):
                path=root / urlsplit(route.request.url).path.lstrip("/")
                if path.is_file():
                    route.fulfill(path=path)
                else:
                    route.abort()

            page.route("**/*",serve)
            for w,theme in [(390,"dark"),(1440,"light")]:
                page.set_viewport_size(dict(width=w,height=850))
                page.emulate_media(color_scheme=theme)
                page.goto("http://fixture.invalid/index.html")
                assert page.locator(".nav-operator").count() == int(not public)
                assert page.locator(".strip").first.locator("i").count() == 2
                page.fill("#model-lookup","no-such-model")
                assert "No tested models" in page.locator("#lookup-results").inner_text()
                page.fill("#model-lookup","partial")
                assert "1/2 tasks" in page.locator("#lookup-results").inner_text()
                page.press("#model-lookup","ArrowDown")
                page.keyboard.press("Enter")
                page.wait_for_url("**/models/partial.html")
                page.locator(".profile-actions a",has_text="All rankings").click()
                assert page.locator(".pair-check").count()==2
                page.fill("#rank-search","alpha")
                page.locator('.pair-check[value=alpha]').check()
                page.fill("#rank-search","beta")
                page.locator('.pair-check[value=beta]').check()
                assert page.locator("#pair-go").is_visible()
                page.locator("#pair-go").click()
                page.wait_for_url("**/compare.html?**")
                assert {page.input_value("#selA"),page.input_value("#selB")}=={"alpha","beta"}
                assert parse_qs(urlsplit(page.url).query)["a"][0]==page.input_value("#selA")
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                assert not errors
            page.close()
        browser.close()
