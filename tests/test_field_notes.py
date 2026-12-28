from types import SimpleNamespace

from harness import report


def test_closing_notes_respect_coverage_frontier_flag_and_exact_pass_boundary():
    spark = "muse-spark-1.3"
    ledger = "ctx-014-cascade-ledger-128k"
    tasks = dict.fromkeys([ledger, *(f"task-{i}" for i in range(57))], 1)
    rows = {spark: {**tasks, ledger: .8}, "peer": {**tasks, ledger: 0},
            "partial": {ledger: 1}}
    registry = {m: SimpleNamespace(enabled=True, frontier=True) for m in rows}

    def notes_by_kind():
        result = {}
        report._closing_notes(rows, tasks, registry,
                              lambda kind, models, weight, title, body, *args, **kw:
                              result.update({kind: (title, body)}))
        return result

    result = notes_by_kind()
    assert "0.800" in result["Frontier entry"][1]
    assert "57 tasks" in result["Frontier coverage"][0]
    assert "1 of 2" in result["Ledger challenge"][1]
    rows[spark][ledger] = .79999
    assert "Frontier entry" not in notes_by_kind()
    rows[spark][ledger] = .8
    registry[spark].frontier = False
    assert "Frontier coverage" not in notes_by_kind()
    assert "Frontier entry" not in notes_by_kind()


def notes(rows, *, aliases=None, local=(), size=12, estimates=None):
    tasks = {f"task-{i:03}": SimpleNamespace(category="code" if i < 6 else "math",
                                            content_hash="v1", title=f"Puzzle {i}")
             for i in range(size)}
    runs = []
    for rid, models in enumerate(rows):
        results = []
        for m, values in models.items():
            for tid, value in zip(tasks, values):
                extra = value if isinstance(value, dict) else {"score": value}
                results.append(dict(model=m, task=tid, category=tasks[tid].category,
                                    score={"status": "scored", "score": extra["score"]},
                                    tier=1, task_hash=extra.get("hash", "v1"),
                                    status=extra.get("status", "ok"),
                                    attempts=extra.get("attempts", []),
                                    n_retries=extra.get("retries", 0)))
        runs.append(dict(run_id=str(rid), results=results))
    visible = sorted({m for row in rows for m in row} - {"hidden"})
    summaries = {m: {"local": m in local, "tps_val": 30} for m in visible}
    for m, label in (estimates or {}).items():
        summaries[m]["cli_label"] = label
    registry = {m: SimpleNamespace(compare_key=(aliases or {}).get(m, "")) for m in visible}
    families = {m: "Family" if m in ("local", "cloud") else m for m in visible}
    return report._field_notes(report.collect_task_data(runs), tasks, summaries,
                               families, registry, [r["run_id"] for r in runs], list(tasks)[:3])


def test_variety_and_unique_models_across_pages():
    models = {f"model-{i}": [1] * 12 for i in range(9)}
    models.update({"uneven": [1]*6 + [0]*6, "almost": [1]*11 + [0],
                   "partial": [1]*5, "hidden": [1]*12})
    result = notes([models])
    assert len(result) >= 6
    assert len({n["kind"] for n in result}) == len(result)
    names = [m for note in result for m in note["models"]]
    assert len(set(names)) == len(names) and "hidden" not in names
    assert next(n for n in result if "partial" in n["models"])["kind"] == "Early results"
    assert result == notes([dict(reversed(list(models.items())))])


def test_no_repeat_for_one_model_or_two_transports():
    assert len(notes([{"one": [1]*12}])) == 1
    assert len(notes([{"api": [1]*12, "cli": [1]*12}], aliases={"api": "x", "cli": "x"})) == 1
    assert not notes([{"hidden": [1]*12}])


def test_comparison_reserves_both_models_and_reports_local_lead():
    result = notes([{"cloud": [.4]*12, "local": [.7]*12}], local=["local"])
    assert len(result) == 1
    assert result[0]["models"] == ("local", "cloud")
    assert result[0]["href"] == "family.html?family=Family"
    assert "0.300" in result[0]["title"]


def test_variability_requires_three_recent_scores_on_the_same_version():
    rows = [{"m": [v]} for v in (0, 1, .5)]
    assert notes(rows)[0]["kind"] == "Repeatability"
    assert not notes(rows[:2] + [{"m": [{"score": .5, "hash": "old"}]}])
    assert not notes(rows + [{}]*8)
    assert not notes([{"m": [1]}]*3)


def test_retry_and_budget_evidence_are_distinct():
    retry = {"score": 1, "retries": 1, "attempts": [{"error": "timeout"}, {}]}
    budget = {"score": 0, "status": "error", "attempts": [
        {"tokens_out": 120, "reasoning_tokens": 120, "stop_reason": "length"}]}
    rows = [{"a": [retry], "b": [1, budget]}]
    assert {n["kind"] for n in notes(rows)} == {"Retry recovery", "Reasoning budget"}
    budget["attempts"][0]["stop_reason"] = "stop"
    assert len(notes(rows)) == 1


def test_field_note_names_the_scope_of_the_cli_estimate():
    note, = notes([{"alpha": [1] * 6}], estimates={"alpha": "API est. $0.1234"})
    assert "API est. $0.1234 / run (6 tasks)" in note["costs"][0]


def test_pages_and_portrait_links(monkeypatch):
    from playwright.sync_api import sync_playwright
    from harness import config

    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(config.ROOT / ".pw-browsers"))
    template = report.INDEX_TEMPLATE
    block = template[template.index("{% if lab_notes %}"):template.index("{% if activity %}")]
    style = template[template.index("<style>"):template.index("</style>")+8]
    cards = [dict(kind=f"Note {i}", title=f"Test {i}", receipt="0.900", body="<example>",
                  caveat="fixture", costs=["Example · API est. $1.23 / run (58 tasks)"], href="family.html") for i in range(7)]
    html = report._compiled(style+"<body><main>"+block+"</main></body>").render(
        css=report.BASE_CSS, lab_notes=cards)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--disable-gpu"])
        page = browser.new_page(offline=True)
        page.set_default_timeout(2500)
        page.route("**/*", lambda route: route.fulfill(body=html, content_type="text/html"))
        page.goto("http://fixture.invalid/")
        for width in (390, 768, 1440):
            page.set_viewport_size({"width": width, "height": 850})
            assert page.locator(".lab-note:visible").count() == 3
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not page.locator("example").count()
        page.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.text=t}})")
        page.locator(".copy-finding").first.click()
        brief = page.evaluate("window.text")
        assert "Test 0" in brief and "0.900" in brief and "fixture" in brief and "family.html" in brief
        page.locator("#notes-next").click()
        assert page.locator(".lab-note:visible h3").first.inner_text() == "Test 3"
        page.locator("#notes-prev").click()
        page.locator("#notes-prev").click()
        assert page.locator(".lab-note:visible").count() == 1
        page.get_by_text("Portrait receipt", exact=True).last.click()
        assert page.locator(".lab-note:visible h3").all_inner_texts() == ["Test 6"]
        browser.close()


def test_visible_group_has_distinct_families_when_available():
    models = {"cloud": [1]*12, "local": [1]*12, "second": [1]*12, "third": [1]*12}
    result = notes([models], local=["local"])
    first_page = {m for note in result[:3] for m in note["models"]}
    assert len(first_page) == 3
    assert not {"local", "cloud"} <= first_page


def test_no_claim_for_an_unscored_task():
    assert notes([{"no-score": [None]*12}]) == []
    result = notes([{"partial": [1]*6 + [None]*6}])
    assert [n["kind"] for n in result] == ["Early results"]
    assert "6 of 12" in result[0]["title"]


def test_flint_time_cost_uses_final_attempts_within_one_run():
    model = "flint-v1.1-free"
    ids = ["ctx-014-example", "web-001-example", "web-002-maze", "web-003-sand"]
    defs = {tid: SimpleNamespace(content_hash="v1", title=tid, category="apps") for tid in ids}
    rows = []
    for i, tid in enumerate(ids):
        attempts = [dict(error_kind="think_timeout", stream={"stalled": False},
                         error="91,590 chars of reasoning and 0 of answer")]
        if i == 3:
            attempts.insert(0, dict(error_kind="api", error="HTTP 502"))
        rows.append(dict(model=model, task=tid, category="apps", tier=1, started=str(i),
                         task_hash="v1", status="error", wall_ms=1500000 if i == 2 else 600000,
                         attempts=attempts, score={"status": "scored", "score": 0}))
    def find(runs):
        data = report.collect_task_data([dict(run_id=str(i), results=r) for i, r in enumerate(runs)])
        notes = report._field_notes(data, defs, {model: {}}, {}, {}, ["0", "1"], [])
        return [n for n in notes if n["kind"] == "Time cost"]

    note, = find([rows])
    assert note["title"] == "55 minutes on the free route"
    assert "4 consecutive" in note["body"] and "91,590" in note["receipt"]
    assert note["href"] == "runs/0.html"
    assert not find([rows[:2], rows[2:]])
    rows[1]["attempts"][0]["stream"]["stalled"] = True
    assert not find([rows])
    rows[1]["attempts"][0]["stream"]["stalled"] = False
    rows[1]["score"]["score"] = 1
    assert not find([rows])
    rows[1]["score"]["score"] = 0
    rows[1]["attempts"][0]["error"] = "200 chars of reasoning and 1 of answer"
    assert not find([rows])


def test_muse_and_ornith_require_verified_full_local_results():
    muse, old, new = "muse-glimmer-1.5-local", "ornith-1.0-9b-q4_k_m", "ornith-1.5-9b-q8_0"
    defs = {tid: SimpleNamespace(content_hash="v1", category="code", title=tid)
            for tid in ("web-001", "web-002")}
    results = []
    for m, q, values in [(muse, "Q4_K", [1, .9]), (old, "Q4_K_M", [1, .5]),
                         (new, "Q8_0", [1, .4])]:
        for tid, value in zip(defs, values):
            results.append(dict(model=m, model_meta={"local": True}, task=tid, task_hash="v1",
                                weights=dict(verified=True, quantization=q), tier=1, category="code",
                                score=dict(status="scored", score=value), n_retries=0))

    def findings():
        td = report.collect_task_data([dict(run_id="r", results=results)])
        sums = {m: dict(local=True) for m in (muse, old, new)}
        return {n["kind"]: n for n in report._field_notes(
            td, defs, sums, {m: m for m in sums}, {}, ["r"], [])}

    active = findings()
    assert "0.950" in active["Local leader"]["receipt"]
    assert "1 of 2" in active["Ornith generations"]["body"]
    results[0]["weights"]["verified"] = False
    results[-1]["task_hash"] = "old"
    assert {"Local leader", "Ornith generations"}.isdisjoint(findings())
    results.pop()
    assert "Ornith generations" not in findings()


def test_precision_notes_follow_reviewed_scores_and_matched_sweeps():
    from copy import deepcopy
    from harness import quantization as q

    defs = {tid: SimpleNamespace(content_hash="v", category="code", title=tid)
            for tid in ["web-001-a", "rs-001-b", "rs-002-c"]}
    runs = []

    def sweep(model, quant, size, ctx, scores, peak):
        group = model.split("-")[0]
        manifest = dict(model_sampling={model: dict(max_tokens=32768)},
                        env={"gpu":"GPU"}, mode="serial", suite_version="0.7.54")
        weights = dict(gguf_file=model+".gguf", gguf_bytes=size, variant_group=group,
                       quantization=quant, verified=True)
        results = [dict(model=model, task=tid, task_hash="v", category="code",
                        score=dict(status="scored", score=value), status="ok",
                        model_meta=dict(local=True, gpu=dict(vram_peak_mb=peak)),
                        context=dict(loaded=ctx), sampling_used={}, weights=weights,
                        tier=1, attempts=[], wall_ms=1, n_retries=0)
                   for tid, value in zip(defs, scores)]
        runs.append(dict(run_id=str(len(runs)), results=results, manifest=manifest))
        return results

    l, b = "lfm3-1.7b-", "bienenelfe-mini-"
    sweep(l+"q4_k_m", "Q4_K_M", 100, 1000, [0,1,1], 1000)
    old = sweep(l+"bf16", "BF16", 300, 2000, [0,1,1], 1300)
    new = sweep(l+"bf16", "BF16", 300, 1000, [.6,1,1], 1200)
    sweep(b+"q4_k_m", "Q4_K_M", 100, 2000, [.9,1,1], 1300)
    sweep(b+"q4_k_m", "Q4_K_M", 100, 1000, [.6,1,1], 1100)
    sweep(b+"q6_k", "Q6_K", 200, 1000, [.9,1,1], 1500)

    def findings(hidden=()):
        data = report.collect_task_data(runs)
        pairs = q.comparisons(data, defs, runs, [], hidden)
        sums = {e["model"]:dict(local=True) for r in runs for e in r["results"]
                if e["model"] not in hidden}
        registry = {m:SimpleNamespace(variant_group=m.split("-")[0]) for m in sums}
        notes = report._field_notes(data, defs, sums, {}, registry, [r["run_id"] for r in runs], [], pairs)
        return {n["kind"]: n for n in notes}

    before = deepcopy(runs)
    notes = findings()
    assert runs == before
    assert "100%" in notes["Web app partial credit"]["body"]
    assert "2/3" in notes["Web app partial credit"]["receipt"]
    assert "1.07 → 1.46 GiB" in notes["Memory tradeoff"]["receipt"]
    assert notes["Sweep variation"]["href"] == "quantizations.html#sweep-variation"
    assert "Memory tradeoff" not in findings({b+"q6_k"})
    old[0]["sampling_used"] = {"temperature": .1}
    assert "Sweep variation" not in findings()
    new[0]["score"]["score"] = .9
    assert "Web app partial credit" not in findings()
    runs[-1]["results"].pop()
    assert "Memory tradeoff" not in findings()
