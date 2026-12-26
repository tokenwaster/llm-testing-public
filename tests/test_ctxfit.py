from types import SimpleNamespace

from harness import ctxfit
from harness.registry import Model
from harness.runner import _context_str, _record_context, context_buckets


def _m(name="m", **kw):
    base = dict(name=name, provider="openai", model="x/y", base_url="http://x",
                max_tokens=32768)
    base.update(kw)
    return Model(**base)


def _ev(obs, chars):
    return {"obs": obs, "proven": {}, "meta_max": {}, "chars": chars,
            "pairs": {}, "peers": {}}


def test_verdicts():
    assert ctxfit.verdict(150_000, 180_000, 131_072) == "too-big"
    assert ctxfit.verdict(100_000, 140_000, 131_072) == "no-room"
    assert ctxfit.verdict(90_000, 125_000, 131_072) == "tight"
    assert ctxfit.verdict(20_000, 50_000, 131_072) == "fits"
    assert ctxfit.verdict(20_000, 50_000, 0) == "unknown"
    assert ctxfit.verdict(20_000, 50_000, 0, proven=90_000) == "fits"


def test_a_models_own_measurement_wins():
    ev = _ev({"m": {"t": 1234}}, {"t": 9999})
    assert ctxfit.predict_input(_m(), "t", 9999, ev, {}) == (1234, "observed")


def test_an_unseen_task_is_scaled_from_models_that_share_its_tokenizer_ratio():
    shared = {f"s{i}": n for i, n in enumerate([1_000, 5_000, 20_000, 60_000])}
    other = dict(shared, big=150_000)
    mine = {t: v * 2 + 500 for t, v in shared.items()}
    ev = _ev({"m": mine, "o": other}, {})
    est, basis = ctxfit.predict_input(_m(), "big", 0, ev, {})
    assert est == 300_500 and basis.startswith("scaled from 1")


def test_a_cli_count_summed_over_internal_steps_is_not_trusted():
    shared = {f"s{i}": n for i, n in enumerate([1_000, 5_000, 20_000, 60_000])}
    ev = _ev({"m": dict(shared, big=400_000), "o": dict(shared, big=40_000)}, {})
    est, basis = ctxfit.predict_input(_m(), "big", 0, ev, {})
    assert est == 40_000 and basis.startswith("scaled")


def test_no_evidence_falls_back_to_chars_over_three():
    est, basis = ctxfit.predict_input(_m(), "t", 30_000, _ev({}, {"t": 30_000}), {})
    assert basis == "chars/3" and est == 1024 + 10_000


def test_cli_ids_map_onto_the_catalog():
    assert ctxfit._catalog_id(_m(provider="claude-cli", model="claude-haiku-5-5")) \
        == "anthropic/claude-haiku-5.5"
    assert ctxfit._catalog_id(_m(provider="claude-cli",
                                 model="claude-haiku-4-5-20251001")) \
        == "anthropic/claude-haiku-4.5"
    assert ctxfit._catalog_id(_m(provider="codex-cli", model="gpt-6.1-sol")) \
        == "openai/gpt-6.1-sol"
    assert ctxfit._catalog_id(_m(base_url="https://openrouter.ai/api/v1",
                                 model="x-ai/grok-4.7")) == "x-ai/grok-4.7"


def test_local_max_prefers_what_lm_studio_reported():
    m = _m(local=True)
    ev = _ev({}, {})
    ev["meta_max"] = {"m": 131_072}
    assert ctxfit.model_max_context(m, ev, {}) == (131_072, "LM Studio")
    assert ctxfit.model_max_context(_m(context_length=65_536), ev, {})[0] == 65_536


def test_buckets_use_the_prediction_and_clamp_to_the_model_max():
    task = SimpleNamespace(id="big", prompt="x" * 10)
    fit = {"max_context": 131_072,
           "tasks": {"big": {"need": 220_000, "input": 188_000}}}
    ctx, group = context_buckets(_m(), [task], fit)[0]
    assert ctx == 131_072 and group == [task]


def test_the_result_records_prediction_next_to_what_was_sent(tmp_path):
    from harness.util import read_json, write_json
    write_json(tmp_path / "metrics.json", {"turns": 1})
    m = {"turns": 1, "attempts": [{"tokens_in": 188_599}]}
    fit = {"max_context": 131_072, "max_source": "LM Studio",
           "tasks": {"t": {"input": 188_314, "need": 221_082,
                           "basis": "scaled from 12 model(s)", "verdict": "too-big"}}}
    _record_context(tmp_path, m, fit, "t", 212_992)
    c = read_json(tmp_path / "metrics.json")["context"]
    assert c["predicted_input"] == 188_314 and c["actual_input"] == 188_599
    assert c["loaded"] == 212_992 and c["model_max"] == 131_072
    s = _context_str(c)
    assert "188,599 actual" in s and "max 131,072" in s and "[too-big]" in s


def test_plan_runs_against_the_live_tree(monkeypatch):
    monkeypatch.setattr(ctxfit, "_catalog", lambda: {})
    from harness.registry import load_models
    from harness.tasks import load_tasks
    models = load_models(include_disabled=True)[:3]
    tasks = load_tasks()[:5]
    p = ctxfit.plan(models, tasks)
    for m in models:
        assert set(p[m.name]["tasks"]) == {t.id for t in tasks}


def test_task_selection_does_not_change_calibration(tmp_path, monkeypatch):
    from harness import config, tasks
    from harness.util import write_json
    monkeypatch.setattr(config, "RUNS_DIR", tmp_path)
    suite = [SimpleNamespace(id=str(i), prompt="x" * size)
             for i, size in enumerate([1000, 5000, 20000, 60000, 150000])]
    monkeypatch.setattr(tasks, "load_tasks", lambda: suite)
    for task in suite:
        for model in ("peer", "m"):
            if model == "m" and task is suite[-1]:
                continue
            folder = tmp_path / "run" / model / task.id
            folder.mkdir(parents=True)
            tokens = len(task.prompt) * (2 if model == "m" else 1)
            write_json(folder / "metrics.json", {"turns": 1, "status": "ok",
                                                 "attempts": [{"tokens_in": tokens}]})
    for selected in (suite[-1:], suite[:1] + suite[-1:], suite):
        plan = ctxfit.plan([_m(local=True, context_length=400000)], selected)["m"]
        assert plan["tasks"]["4"]["input"] == 300000
        assert set(plan["tasks"]) == {t.id for t in selected}


def test_short_web_examples_cannot_predict_tiny_long_context():
    peer = dict(a=1000, b=2000, c=3000, d=5000, big=183302)
    mine = dict(a=480, b=485, c=490, d=500)
    ev = _ev({"m": mine, "peer": peer}, {k: 3 * v for k, v in mine.items()})
    estimate, basis = ctxfit.predict_input(_m(local=True), "big", 513322, ev, {})
    assert basis == "largest comparable prompt" and estimate == 183302


def test_cleared_rejection_is_prompt_specific_and_never_a_pass(tmp_path, monkeypatch):
    from harness import config
    from harness.util import write_json
    monkeypatch.setattr(config, "ROOT", tmp_path)
    monkeypatch.setattr(config, "RUNS_DIR", tmp_path / "runs")
    monkeypatch.setattr(config, "PRIVATE_DIR", tmp_path / "private")
    folder = config.PRIVATE_DIR / "cleared" / "fix" / "run" / "m" / "big"
    folder.mkdir(parents=True)
    write_json(folder.parents[2] / "MANIFEST.json", {"entries": []})
    error = "request (188637 tokens) exceeds the available context size (180224 tokens)"
    write_json(folder / "metrics.json", {"turns": 1, "attempts": [{"error": error}]})
    (folder / "transcript.jsonl").write_text('{"messages":[{"content":"abc"}]}')
    ev = ctxfit._evidence({"big": 3}, {"big": "abc"})
    assert ev["proven"] == {} and ev["obs"] == {}
    assert ctxfit.predict_input(_m(local=True), "big", 3, ev, {})[0] == 188637
    assert not ctxfit._evidence({"big": 3}, {"big": "xyz"})["rejected"]
    assert ctxfit.rejected_input([{"error": "maximum context length is 131072 tokens. "
                                 "requested 195349 tokens (129813 of text input, 65536 in the output)"}]) == 129813
    assert ctxfit.rejected_input([{"error": "Provider returned error: Input length (147868) "
                                 "exceeds model's maximum context length (131072)."}]) == 147868
