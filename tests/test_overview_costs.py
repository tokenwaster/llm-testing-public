import pytest

from harness import report


def test_overview_efficiency_keeps_missing_cost_out_of_comparisons():
    def row(cost, local=False, basis="as-run", score=.95):
        return dict(local=local, cost_basis=basis, avg_score_val=score, cost_val=cost, tps_val=40)
    fleet = {"cli": row(None, basis="subscription", score=1), "unknown": row(None),
             "promo": row(0), "paid": row(2), "dearer": row(4),
             "local": row(.10, True, score=1), "missing": row(None, True)}
    assert report._efficiency(fleet, fleet) == {"paid": True, "dearer": False, "local": True}


def run(rid, wh, tasks, group=None, peak=10000):
    return dict(run_id=rid, manifest=dict(cycle_group=group), results=[
        dict(model="local", task=t, category="test", tier=1, score=dict(status="scored", score=1),
             status="ok", attempts=[], tokens_in=12, tokens_out=3, wall_ms=elapsed,
             cost_usd=0, n_retries=0, n_attempts=1,
             model_meta=dict(local=True, gpu=dict(energy_wh=wh, vram_peak_mb=peak)))
        for t, elapsed in tasks.items()])


def summary(runs):
    return report._summarize([t["agg"]["local"] for t in report.collect_task_data(runs).values()])


def test_energy_sums_segments_once_and_keeps_the_highest_peak(monkeypatch):
    monkeypatch.setattr(report, "_power_cfg", lambda: {"cost_per_kwh": .13})
    data = [run("a", 600, {"one": 2, "two": 1}, peak=30000), run("b", 100, {"three": 1})]
    s = summary(data)
    assert s["energy_wh_val"] == 700 and s["cost_val"] == pytest.approx(.091)
    assert s["energy_cost"] == "$0.091" and s["peak_mib"] == 30000
    data.append(run("c", 200, {"one": 1}))
    assert summary(data)["energy_wh_val"] == 600
    data.append(run("d", None, {"four": 1}))
    assert summary(data)["cost_val"] is None and summary(data)["cost"] == "—"


def test_repeated_cycles_share_a_single_meter_reading():
    runs = [run("a", 200, {"one": 2}, "same"), run("b", 200, {"one": 3}, "same")]
    assert summary(runs)["energy_wh_val"] == 100
    assert report._gpu_shares(runs) == {("a", "local", "one"): 80, ("b", "local", "one"): 120}


def test_unknown_cost_on_a_repeat_is_not_a_free_result():
    s = report._aggregate([dict(run_id="a", score={}, cost_usd=1),
                           dict(run_id="b", score={}, cost_usd=None)])
    assert s["cost_usd"] is None
