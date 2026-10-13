import types

from harness.registry import infer_family
from harness.report import _pearson, discrimination_stats, family_stats


def test_pearson_needs_overlap_and_variance():
    assert _pearson({"a": 1}, {"a": 1}) is None
    ident = {c: float(i) for i, c in enumerate("abcdefghij")}
    assert _pearson(ident, ident) == 1.0
    flat = {c: 1.0 for c in "abcdefghij"}
    assert _pearson(flat, ident) is None


def _run(results):
    return {"run_id": "r", "results": results}


def _res(model, task, score, cat="reasoning", tier=1, lane="answer"):
    return {"model": model, "task": task, "category": cat, "tier": tier,
            "score": {"status": "scored", "score": score},
            "attempts": [], "tokens_out": 10, "model_meta": {"local": True}}


def test_discrimination_flags_dead_and_frontier_tasks():
    tdefs = {
        "easy": types.SimpleNamespace(tier=1, scoring_type="answer", category="reasoning"),
        "hard": types.SimpleNamespace(tier=1, scoring_type="answer", category="reasoning"),
        "split": types.SimpleNamespace(tier=1, scoring_type="answer", category="reasoning"),
    }
    models = [f"m{i}" for i in range(10)]
    results = []
    for i, m in enumerate(models):
        results.append(_res(m, "easy", 1.0))
        results.append(_res(m, "hard", 0.3))
        results.append(_res(m, "split", 1.0 if i < 5 else 0.0))
    d = discrimination_stats([_run(results)], tdefs)
    flags = {r["tid"]: r["flag"] for r in d["rows"]}
    assert flags["easy"] == "dead"
    assert flags["hard"] == "frontier"
    assert d["n_tasks"] == 3
    assert 0.0 <= d["top_spread"] <= 1.0


def test_infer_family_groups_lineages():
    assert infer_family("gemma-4-12b") == "Gemma"
    assert infer_family("claude-cli-opus-4-8") == "Claude"
    assert infer_family("gpt-oss-20b") == "GPT"
    assert infer_family("qwen3.6-27b") == "Qwen"
    assert infer_family("acme-wonder-7b") == "acme-wonder-7b"


def test_family_stats_groups_and_scores():
    tdefs = {t: types.SimpleNamespace(tier=1, scoring_type="answer",
                                      category="reasoning") for t in ("a", "b")}

    def r(model, sa, sb, local):
        mm = {"local": local}
        return [_res(model, "a", sa) | {"model_meta": mm},
                _res(model, "b", sb) | {"model_meta": mm}]

    results = (r("gemma-4-12b", 0.8, 0.9, True)
               + r("gemma-3-4b", 0.2, 0.4, True)
               + r("claude-cli-opus-4-8", 1.0, 1.0, False))
    fams = family_stats([_run(results)], tdefs)
    assert set(fams) == {"Gemma", "Claude"}
    assert len(fams["Gemma"]) == 2
    assert fams["Gemma"][0]["model"] == "gemma-4-12b"
    assert fams["Gemma"][0]["score"] > fams["Gemma"][1]["score"]



def _subset_fixture():
    tdefs = {f"t{i}": types.SimpleNamespace(tier=1, scoring_type="answer",
                                            category="reasoning")
             for i in range(5)}
    res = []
    for i in range(5):
        res.append(_res("whole", f"t{i}", 0.6))
        res.append(_res("floor", f"t{i}", 0.1))
    for i in range(2):
        res.append(_res("skipper", f"t{i}", 1.0))
    return [_run(res)], tdefs


def _find(rows, model):
    return next((r for r in rows if r["model"] == model), None)


def test_a_model_missing_part_of_a_subset_is_not_ranked_in_it():
    runs, tdefs = _subset_fixture()
    d = discrimination_stats(runs, tdefs)
    for key in ("hard_rank", "easy_rank", "frontier_rank"):
        sk = _find(d[key], "skipper")
        if sk is None:
            continue
        assert sk["partial"] is True, f"{key}: an incomplete model was ranked"
        assert sk["rank"] is None, f"{key}: an incomplete model kept a rank"
        assert sk["cover"] == "2/5"


def test_the_ranked_rows_all_completed_the_subset():
    runs, tdefs = _subset_fixture()
    d = discrimination_stats(runs, tdefs)
    for key, sub in (("hard_rank", "hard_subset"), ("easy_rank", "easy_subset"),
                     ("frontier_rank", "frontier_subset")):
        n = len(d[sub])
        ranked = [r for r in d[key] if not r["partial"]]
        assert all(r["n"] == n for r in ranked), \
            f"{key}: a ranked row did not complete all {n} tasks"


def test_partial_rows_sort_below_every_ranked_one():
    runs, tdefs = _subset_fixture()
    d = discrimination_stats(runs, tdefs)
    for key in ("hard_rank", "easy_rank", "frontier_rank"):
        flags = [r["partial"] for r in d[key]]
        assert flags == sorted(flags), f"{key}: a partial row came first"


def test_an_unranked_model_reports_no_rank_move():
    runs, tdefs = _subset_fixture()
    d = discrimination_stats(runs, tdefs)
    for key in ("hard_rank", "easy_rank", "frontier_rank"):
        for r in d[key]:
            if r["partial"]:
                assert r["delta"] is None

def test_marked_frontier_models_define_the_frontier_tasks(monkeypatch):
    from harness import report
    marked = {"f1", "f2", "f3"}
    local = {"l1"}
    monkeypatch.setattr(report, "_registry", lambda: {
        n: types.SimpleNamespace(frontier=n in marked, local=n in local)
        for n in ("f1", "f2", "f3", "o1", "o2", "o3", "l1")})
    tdefs = {t: types.SimpleNamespace(tier=1, scoring_type="answer",
                                      category="reasoning")
             for t in ("one_frontier_fails", "cloud_split", "cloud_aces",
                       "only_local_fails", "all_perfect")}
    scores = {
        "one_frontier_fails": {"f1": 1.0, "f2": 1.0, "f3": 0.5, "o1": 1.0, "o2": 1.0, "o3": 1.0, "l1": 1.0},
        "cloud_split":        {"f1": 1.0, "f2": 0.9, "f3": 1.0, "o1": 0.2, "o2": 0.9, "o3": 1.0, "l1": 1.0},
        "cloud_aces":         {"f1": 1.0, "f2": 1.0, "f3": 1.0, "o1": 1.0, "o2": 0.9, "o3": 1.0, "l1": 1.0},
        "only_local_fails":   {"f1": 1.0, "f2": 1.0, "f3": 1.0, "o1": 1.0, "o2": 1.0, "o3": 1.0, "l1": 0.0},
        "all_perfect":        {m: 1.0 for m in ("f1", "f2", "f3", "o1", "o2", "o3", "l1")},
    }
    results = [_res(m, t, s) for t, row in scores.items() for m, s in row.items()]
    d = discrimination_stats([_run(results)], tdefs)
    flags = {r["tid"]: r["flag"] for r in d["rows"]}
    assert flags == {"one_frontier_fails": "frontier",
                     "cloud_split": "discriminator",
                     "cloud_aces": "ceiling",
                     "only_local_fails": "ceiling",
                     "all_perfect": "dead"}
    assert d["cohort_mode"] == "marked" and set(d["top_models"]) == marked
    assert d["frontier_subset"] == ["one_frontier_fails"]


def test_without_marked_models_the_ranked_cohort_still_applies(monkeypatch):
    from harness import report
    monkeypatch.setattr(report, "_registry", lambda: {})
    tdefs = {"t": types.SimpleNamespace(tier=1, scoring_type="answer",
                                        category="reasoning")}
    d = discrimination_stats([_run([_res(f"m{i}", "t", 1.0) for i in range(6)])], tdefs)
    assert d["cohort_mode"] == "ranked"
