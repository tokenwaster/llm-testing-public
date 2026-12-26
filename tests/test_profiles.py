import copy
import json

import pytest

from harness import config, profiles, registry, report


def trial(task, score, status="ok", **extra):
    return dict(task=task, model="sample", run_id="r", status=status, category="coding-python",
                score={"status": "scored", "score": score}, **extra)


def test_completion_weights_tasks_equally_and_keeps_all_scored_failures():
    rows = [trial("a", 1, attempts=[{"error_kind":"timeout"}, {}]),
            trial("a", 0), trial("b", 1, "max_turns"),
            trial("c", 0, "error", attempts=[{"error_kind":"runaway"}]),
            trial("d", 1, "unknown"), dict(task="e", score={"status":"unscored"})]
    before = copy.deepcopy(rows)
    result = profiles.completion(rows)
    assert rows == before
    assert result["rate"] == .75 and result["total"] == 4
    assert result["tasks"] == 2 and result["score"] == .75
    assert result["runaway"] == result["unscored"] == result["unknown"] == 1
    assert profiles.completion([])["rate"] is None
    failed = profiles.completion([trial("a", 0, "error")])
    assert failed["rate"] == 0 and failed["score"] is None


def test_field_notes_require_coverage_and_show_completion_gap():
    rows = [trial(str(i), int(i<8), "ok" if i<8 else "error", tier=1, task_hash="a",
                  attempts=[] if i<8 else [dict(error_kind="runaway")]) for i in range(10)]
    td = report.collect_task_data([dict(run_id="r", results=rows)])
    from types import SimpleNamespace
    defs = {e["task"]:SimpleNamespace(content_hash="a", category="coding-python") for e in rows}
    summary = {"sample":{"completion":profiles.completion(rows), "local":True}}
    model = registry.Model("sample", "openai", "demo", local=True, youtube_id="abc_123-xyz")
    def notes():
        return report._field_notes(td, defs, summary, {}, {"sample":model}, ["r"], [])
    note, = notes()
    assert note["kind"] == "Completion gap" and "8 of 10" in note["title"]
    assert "1.000" in note["body"] and "0.800" in note["body"]
    assert note["video"].endswith("abc_123-xyz")
    defs["missing"] = SimpleNamespace(content_hash="v", category="math")
    assert notes()[0]["kind"] == "Early results"


def test_presets_follow_workload_and_exclude_credentials(monkeypatch):
    m = registry.Model("sample", "openai", "sample@q4_k_m", local=True, temperature=1,
                       sampling={"top_k":20,"repetition_penalty":1.1},
                       sampling_profiles={"coding":{"temperature":.6}}, max_tokens=32768,
                       gguf_file="Maker/Model-GGUF/model-Q4_K_M.gguf", gguf_bytes=123,
                       quantization="Q4_K_M", key_env="SAMPLE_KEY", extra={"secret":"hidden"})
    monkeypatch.setenv("SAMPLE_KEY", "never-copy-me")
    row = trial("test", 1, sampling_used=m.sampling_payload("coding-python"))
    result = profiles.setup(m,[row],{},True)
    assert not result["verified"] and not result["revision"]
    coding, reasoning, general = result["commands"]
    assert json.loads(coding["sampling"])["temperature"] == .6
    assert json.loads(reasoning["sampling"])["temperature"] == 1
    assert json.loads(general["api"])["repeat_penalty"] == 1.1
    assert "repetition_penalty" not in coding["api"]
    assert "--temp 0.6" in coding["command"] and "--repeat-penalty 1.1" in coding["command"]
    assert "1/1" in coding["caption"]
    assert all(s not in str(result) for s in ("never-copy-me","SAMPLE_KEY","hidden"))
    assert profiles.setup(m, [row], {}, False) is None
    assert not profiles.gguf_link("../bad/f.gguf")
    assert not profiles.gguf_link('demo/foo/malicious";.gguf')
    assert not profiles.video(registry.Model("x","openai","x",youtube_id="javascript:alert(1)"))
    row["weights"] = dict(verified=True, gguf_file=m.gguf_file, gguf_bytes=124, quantization="Q4_K_M")
    conflict = profiles.setup(m,[row],{},True)
    assert conflict["conflict"] and not conflict["commands"]
    row["weights"]["gguf_bytes"] = 123
    assert profiles.setup(m,[row],{},True)["verified"]


def test_revision_depends_on_filename_and_size():
    for file, source in profiles._SOURCES.items():
        assert len(source["revision"]) == 40
        assert source["revision"] in profiles.gguf_link(file,source["bytes"])
        assert source["revision"] not in profiles.gguf_link(file,source["bytes"]+1)


def test_summary_with_equal_categories_has_no_artificial_weakness():
    cats = [dict(name=n, label=n, score=1, count=2, example="t") for n in ("A","B")]
    assert profiles.highlights(cats, [1]*4, 4) == ("Full credit across every category", [])
    cats[1]["score"] = .25
    title, facts = profiles.highlights(cats, [1]*4, 10)
    assert "Partial" in title and facts[0]["category"] == "A" and facts[1]["value"] == .25
    assert profiles.highlights([], [], 58)[1] == []


def test_efficiency_splits_trials_from_task_means_and_counts_retries():
    from types import SimpleNamespace
    defs = {k: SimpleNamespace(category=c, content_hash="v1")
            for k, c in [("a", "agentic"), ("ctx-001-128k", "long-context")]}
    def row(tid, score, cost, outputs, **kw):
        return trial(tid, score, task_hash="v1", tokens_in=10, tokens_out=sum(outputs),
                     cost_usd=cost, cost_source="list", wall_ms=500,
                     attempts=[dict(tokens_out=v) for v in outputs], **kw)
    rows = [row("a", 1, 1, [100, 40, 95], turns=2, n_retries=1),
            row("a", 0, 2, [100], turns=1, n_retries=0),
            row("ctx-001-128k", .8, 3, [25])]
    rows[0]["attempts"][0]["error"] = "length"
    rows[1]["attempts"][0]["reasoning_tokens"] = 100
    rows.append(dict(rows[0], score={"status": "pending"}))
    before = copy.deepcopy(rows)
    ef = profiles.efficiency(rows, {"r":{"model_sampling":{"sample":{"max_tokens":100}}}},
                             {"a":"hard"}, defs, {})
    assert rows == before
    assert ef["score"] == .65 and ef["passed"] == 2 and ef["n"] == 3
    assert ef["total"]["cost"] == 6 and ef["share"] == pytest.approx(1/3)
    assert ef["per"]["cost"] == 3 and ef["lost"]["tokens"] == 110
    assert ef["agent"] == dict(passed=1, n=2, turns=2, retries=1, ms=1000, cost=3, tokens=355)
    assert ef["repeated"] == ef["flips"] == ef["recovered"] == 1
    assert ef["lengths"] == [dict(label="128K", n=1, score=.8, passed=1)]
    assert ef["levels"][-1]["score"] == .5
    u = ef["usage"]
    assert [n for _, n in u["bands"]] == [0, 2, 0, 0, 1, 2]
    assert u["near_pass"] == u["reasoning"] == 1 and u["exhausted_fail"] == 2


def test_missing_evidence_and_zero_passes_do_not_create_free_results():
    from types import SimpleNamespace
    defs = {"a": SimpleNamespace(category="agentic", content_hash="new")}
    rows = [trial("a", 0, task_hash="old", attempts=[dict(tokens_out=100)])] * 2
    ef = profiles.efficiency(rows, {}, {}, defs, {})
    assert not ef["repeated"] and not ef["passed"]
    assert ef["usage"]["missing"] == 2 and not ef["usage"]["known"]
    assert ef["total"]["cost"] is ef["share"] is ef["agent"]["turns"] is None
    assert all(value is None for value in ef["per"].values())
    assert profiles.efficiency([], {}, {}, defs, {}) is None


def test_local_energy_and_cli_equivalent_never_use_api_receipts(monkeypatch):
    from types import SimpleNamespace
    defs = {"a": SimpleNamespace(category="code")}
    rows = [trial("a", 1, cost_usd=500, _energy_wh=30)]
    monkeypatch.setattr(report, "_energy_usd", lambda wh: wh / 1000)
    ef = profiles.efficiency(rows, {}, {}, defs, dict(local=True, peak_mib=10240))
    assert ef["per_gib"] == .1 and ef["per_wh"] == 30 and ef["per"]["cost"] == .03
    monkeypatch.setattr(report, "_is_subscription", lambda _: True)
    monkeypatch.setattr(report, "_cli_estimate", lambda _: dict(usd=.12, missing=0))
    ef = profiles.efficiency(rows, {}, {}, defs, {})
    assert ef["basis"] == "CLI API estimate" and ef["total"]["cost"] == .12
    monkeypatch.setattr(report, "_cli_estimate", lambda _: dict(usd=.12, missing=1))
    assert profiles.efficiency(rows, {}, {}, defs, {})["total"]["cost"] is None


def test_request_override_and_failure_receipt_use_observed_values():
    from types import SimpleNamespace
    defs = {"a": SimpleNamespace(category="code", content_hash="v")}
    rows = [trial("a", 0, cost_usd=3, cost_source="billed", task_hash="v", tier=1,
                  model_meta={}, n_retries=1, wall_ms=500, tokens_in=20, tokens_out=80,
                  attempts=[dict(tokens_out=50, max_tokens_used=50, error="length"),
                            dict(tokens_out=30, cost_usd=1)])]
    ef = profiles.efficiency(rows, {"r":{"model_sampling":{"sample":{"max_tokens":100}}}},
                             {}, defs, {})
    assert ef["usage"]["exhausted"] == 1
    assert ef["basis"] == "API recorded cost"
    assert ef["breakdown"] == [dict(task="a", count=1, cost=3, ms=500, tokens=100)]
    data = report.collect_task_data([dict(run_id="r", results=rows)])
    notes = report._field_notes(data, defs, {"sample":{"efficiency":ef}}, {}, {}, ["r"], [])
    assert notes[0]["kind"] == "Cost of failure"
    assert "$3.00 of $3.00" in notes[0]["receipt"]
    assert notes[0]["href"] == "models/sample.html#efficiency"


def test_reasoning_defaults_are_route_specific_and_read_only():
    cases = [
        ("openai", "kimi-k3.1-pro", "https://api.moonshot.ai/v1/", "max"),
        ("anthropic", "claude-fable-5-2", "https://api.anthropic.com", "high"),
        ("claude-cli", "claude-fable-5-2", None, "medium"),
        ("claude-cli", "claude-opus-4-7", None, "xhigh"),
        ("openai", "gpt-6.3-astra", "https://api.openai.com/v1", "medium"),
        ("codex-cli", "gpt-6.3-astra", None, None),
    ]
    for provider, mid, url, default in cases:
        model = registry.Model("fixture", provider, mid, base_url=url)
        before = copy.deepcopy(model)
        policy = profiles.effort_policy(model)
        assert policy["default"] == default and policy["requested"] == "inherited"
        record = profiles.effort_record(model)
        assert record.get("effort_default") == default
        assert bool(policy["source"]) == bool(default)
        assert "Inherited" in profiles.recorded_effort(record)
        assert model == before
    other = registry.Model("kimi-k3.1-pro", "openai", "kimi-k3.1-pro", base_url="https://openrouter.ai/api/v1")
    assert profiles.effort_record(other) == {}
    other.local = True
    assert profiles.effort_policy(other) is None


def test_effort_history_distinguishes_inherited_explicit_and_missing():
    model = registry.Model("fixture", "codex-cli", "gpt-6.3-astra", effort="high")
    record = profiles.effort_record(model)
    assert profiles.recorded_effort(record) == "Explicit · high"
    assert profiles.recorded_effort({"effort_used": None}) == "Unrecorded"
    assert profiles.recorded_effort({"effort_used": "inherited"}) == "Inherited · level unknown"
    mixed = profiles.effort_summary([record, record, {}, {"effort_used":"inherited"}])
    assert "Mixed" in mixed and "high (2)" in mixed and "Unrecorded (1)" in mixed
    api = registry.Model("kimi", "openai", "kimi-k3.1-pro", base_url="https://api.moonshot.ai/v1",
                         extra={"reasoning_effort":"low"})
    assert profiles.recorded_effort(profiles.effort_record(api)) == "Explicit · low"
    assert "effort_default" not in profiles.effort_record(api)


def test_inherited_moonshot_label_does_not_change_request(monkeypatch):
    from harness import adapters
    model = registry.Model("kimi", "openai", "kimi-k3.1-pro", temperature=None,
                           max_tokens=65536, base_url="https://api.moonshot.ai/v1")
    adapter = adapters.OpenAICompatAdapter(model)
    monkeypatch.setattr(adapter, "_chat_stream", lambda payload, timeout: payload)
    messages = [{"role": "user", "content": "offline"}]
    before = adapter.chat(messages)
    record = profiles.effort_record(model)
    assert record["effort_default"] == "max" and record["effort_request"] == "inherited"
    assert "reasoning_effort" not in before and before == adapter.chat(messages)
    assert before["max_completion_tokens"] == 65536
