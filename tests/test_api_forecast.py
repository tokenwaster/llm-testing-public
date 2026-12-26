from types import SimpleNamespace

import pytest

from harness import budget, registry, report, runner, tasks


def api(name, route="direct", **kw):
    return registry.Model(name, "openai", name, base_url=route, max_tokens=65536,
                          pricing_set=True, pricing=dict(input_per_mtok=2, output_per_mtok=10,
                                                        cache_read_per_mtok=.2), **kw)


def trial(name, output=1000, tid="a", **kw):
    return dict(model=name, task=tid, task_hash="v1", run_id="run",
                tokens_in=1000, tokens_out=output, **kw)


def estimate(monkeypatch, rows, peers, selected=("a",), repeat=1, sampling=None):
    defs = {t: SimpleNamespace(id=t, content_hash="v1", max_retries=1,
                               category="code" if t != "math" else "math")
            for t in ("a", "b", "c", "math")}
    data = {}
    for r in rows:
        data.setdefault(r["task"], {"history": []})["history"].append(r)
    monkeypatch.setattr(tasks, "load_tasks", lambda: list(defs.values()))
    monkeypatch.setattr(registry, "load_models", lambda **kw: peers)
    sampling = {**{r["model"]: {"max_tokens": 65536} for r in rows}, **(sampling or {})}
    monkeypatch.setattr(report, "load_all_runs", lambda: [
        dict(run_id="run", manifest=dict(model_sampling=sampling))])
    monkeypatch.setattr(report, "collect_task_data", lambda _: data)
    return budget.estimate([api("target")], [defs[k] for k in selected], repeat)


def test_same_route_revision_and_budget_only(monkeypatch):
    peers = [api("a"), api("b"), api("local", local=True), api("other", "gateway"),
             api("limited"), api("unknown"), registry.Model("cli", "codex-cli", "cli")]
    rows = [trial(m.name, 60000) for m in peers[2:]]
    rows += [trial("a"), trial("a"), trial("b", 3000), trial("b", None),
             dict(trial("target", 61000), task_hash="old")]
    est = estimate(monkeypatch, rows, peers, repeat=3, sampling={"limited": {"max_tokens": 32768}, "unknown": {}})
    row = est["rows"][0]
    assert row["per_sweep"] == .022 and row["high_peer"] == .032
    assert row["modelled"] == 1 and not row["fallback"] and not est["unpriced_cells"]
    assert est["billable"] == .066
    assert row["retry_scenario"] == dict(task="a", cost=1.31472, extra=1.29272)
    record = runner._forecast_record({"estimate": est}, 3)
    assert record["models"][0]["retry_scenario"] == row["retry_scenario"]


def test_cross_route_fallback_and_unavailable(monkeypatch):
    peers = [api(m, "gateway") for m in "xyz"]
    rows = [trial("x"), trial("y", 2000), trial("z", 50000), trial("x", None, "b")]
    est = estimate(monkeypatch, rows, peers, ("a", "b"), 2)
    row = est["rows"][0]
    assert row["fallback"] == 1 and row["per_sweep"] == .022
    assert est["unpriced_cells"] == 2 and row["per_task"]["b"]["cost"] is None


def test_retries_cache_and_receipts(monkeypatch):
    attempts = [dict(tokens_in=1000, tokens_out=1000, cache_read_tokens=500)] * 2
    rows = [trial("target", attempts=attempts, cost_source="list", cost_usd=99),
            trial("target", tid="b", cost_source="billed", cost_usd=.3)]
    row = estimate(monkeypatch, rows, [], ("a", "b"))["rows"][0]
    assert row["priced"] == 2 and row["total"] == pytest.approx(.3222)


def test_previous_category_overlap_calibrates_unseen_tasks(monkeypatch):
    rows = [trial("peer", tid=t) for t in ("a", "b", "c", "math")]
    rows += [trial("target", 2000, t) for t in ("a", "b")]
    cells = estimate(monkeypatch, rows, [api("peer")], ("c", "math"))["rows"][0]["per_task"]
    assert cells["c"]["cost"] == .017
    assert cells["math"]["cost"] == .012


def test_accuracy_excludes_live_and_partial_and_compares_one_cycle():
    model = dict(model="m", total=6, tasks=2)
    fc = dict(models=[model], billable=6, cycles=3)
    run = dict(manifest=dict(cost_forecast=fc, finished=True, tasks=["a", "b"]),
               run_id="r", results=[dict(model="m", cost_usd=1, cost_source=s)
                                    for s in ("list", "billed")])
    result = report.forecast_accuracy([run])
    assert result["summary"]["median_err_pct"] == 0
    assert not result["rows"][0]["models"][0]["receipted"]
    run["results"].pop()
    assert report.forecast_accuracy([run])["summary"] is None
    run["manifest"]["finished"] = None
    assert not report.forecast_accuracy([run])["rows"]


def test_forecast_warning_only_on_crossing():
    assert not runner._forecast_warning(0, 1, 1)
    assert "exceeded" in runner._forecast_warning(1, 1.1, 1)
    assert not runner._forecast_warning(1.1, 2, 1)
    assert not runner._forecast_warning(0, 1, 0)
