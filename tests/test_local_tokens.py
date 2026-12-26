import pytest

from harness import config, ctxfit, gguf, local_tokens, registry, report, runner, tasks
from harness.util import write_json


@pytest.fixture
def local(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "PRIVATE_DIR", tmp_path / "private")
    monkeypatch.setattr(config, "RUNS_DIR", tmp_path / "runs")
    monkeypatch.setattr(gguf, "_MODELS_DIR", tmp_path)
    lib = tmp_path / "llama.dll"
    lib.write_bytes(b"test")
    monkeypatch.setattr(local_tokens, "_library", lambda: lib)
    file = tmp_path / "a.gguf"
    file.write_bytes(b"test")
    m = registry.Model("q4", "openai", "sample@q4", local=True, gguf_file=file.name,
                       gguf_bytes=4, context_length=262144, variant_group="sample", max_tokens=32768)
    t = tasks.Task("ctx-008-recall-128k", "long-context", 1, "Needle", tmp_path,
                   "needle " * 8000, {"type": "answer"}, content_hash="current")
    monkeypatch.setattr(tasks, "load_tasks", lambda: [t])
    monkeypatch.setattr(registry, "load_models", lambda **kwargs: [m])
    return m, t


def test_initial_prompt_and_cache_key(local, monkeypatch):
    m, t = local
    sent = []

    def worker(path, requests, thinking):
        sent.append((path, requests, thinking))
        return {k: [178768, False] for k in requests}

    monkeypatch.setattr(local_tokens, "_run", worker)
    assert not local_tokens.counts(m, [t], compute=False)
    counts = local_tokens.counts(m, [t], compute=True)
    assert counts[t.id] == (178768, "GGUF tokenizer")
    request = next(iter(sent[0][1].values()))
    assert request["messages"] == [{"role": "system", "content": runner.SYSTEM_PROMPT},
                                   {"role": "user", "content": t.prompt + config.ANSWER_INSTRUCTION}]
    assert not request["tools"]
    assert local_tokens.counts(m, [t], compute=False) == counts
    assert local_tokens.counts(m, [t], compute=True) == counts and len(sent) == 1
    assert "needle" not in next(config.PRIVATE_DIR.rglob("*.json")).read_text()
    m.thinking_off = True
    assert not local_tokens.counts(m, [t], compute=False)
    m.thinking_off = False
    t.prompt += "changed"
    assert not local_tokens.counts(m, [t], compute=False)
    t.prompt = t.prompt.removesuffix("changed")
    m.gguf_bytes = 12
    assert not local_tokens.counts(m, [t], compute=True)


def test_first_run_uses_calculated_count_instead_of_largest_peer(local, monkeypatch):
    from dataclasses import replace
    m, t = local
    sibling = replace(m, name="q6")
    monkeypatch.setattr(registry, "load_models", lambda **kwargs: [m, sibling])
    ev = dict(obs={"other": {t.id: 224785}}, proven={}, meta_max={}, chars={t.id: len(t.prompt)},
              rejected={}, pairs={}, peers={})
    monkeypatch.setattr(ctxfit, "_evidence", lambda *a: ev)
    monkeypatch.setattr(local_tokens, "_run", lambda path, requests, thinking:
                        {k: [178768, False] for k in requests})
    fit = ctxfit.plan([m], [t])[m.name]
    row = fit["tasks"][t.id]
    assert row["source"] == "Tokenizer-calculated"
    assert row["input"] == 178768 and row["need"] == 211536 and row["verdict"] == "fits"
    assert runner.context_buckets(m, [t], fit)[0][0] == 212992
    assert row["source"] in runner._start_ctx(fit, t.id)
    ev["obs"][m.name] = {t.id: 178766}
    row = ctxfit.plan([m], [t])[m.name]["tasks"][t.id]
    assert row["source"] == "Measured" and row["input"] == 178766


def test_stale_and_multiturn_evidence(local):
    m, t = local
    folder = config.RUNS_DIR / "old" / m.name
    write_json(folder / "model_meta.json", {"local": True})
    write_json(folder / t.id / "metrics.json", {"turns": 1, "task_hash": "old",
                                               "attempts": [{"tokens_in": 999}]})
    write_json(folder / "agent/metrics.json", {"turns": 2, "task_hash": "current",
                                              "attempts": [{"tokens_in": 788}, {"tokens_in": 9000}]})
    ev = ctxfit._evidence({t.id: 50, "agent": 5}, {}, {t.id: "current", "agent": "current"})
    assert ev["obs"] == {m.name: {"agent": 788}}


def test_uncountable_file_falls_back_and_cloud_never_starts_worker(local, monkeypatch):
    m, t = local
    monkeypatch.setattr(local_tokens, "_run", lambda *a: (_ for _ in ()).throw(OSError("missing")))
    write_json(config.RUNS_DIR / "old/peer" / t.id / "metrics.json",
               {"turns": 1, "task_hash": t.content_hash, "attempts": [{"tokens_in": 70000}]})
    row = ctxfit.plan([m], [t])[m.name]["tasks"][t.id]
    assert row["source"] == "Conservative fallback" and row["input"] == 70000
    m.local = False
    monkeypatch.setattr(local_tokens, "_run", lambda *a: pytest.fail("unexpected worker"))
    assert not local_tokens.counts(m, [t], compute=True)


def test_worker_rejects_unknown_abi_and_malformed_counts(local):
    assert local_tokens._worker({}) == {}
    for bad in (None, [-1, False], [True, True], [178768], [1, "no"]):
        assert not local_tokens._valid(bad)


def test_agent_schema_and_generation_markers(local):
    m, t = local
    r = runner.initial_request(t, True)
    assert r["messages"][0]["content"] == runner.AGENT_SYSTEM_PROMPT
    assert r["messages"][1]["content"] == t.prompt
    assert r["tools"][0]["function"] == runner.TOOL_DEFS[0]
    base = "{{ messages[0].content }}{% generation %}{{ messages[1].content }}{% endgeneration %}"
    text, extra = local_tokens._format(local_tokens._template(base), r, "", "", True)
    assert text.endswith(t.prompt) and "list_files" in extra
    with pytest.raises(ValueError):
        local_tokens._format(local_tokens._template("bad"), r, "", "", True)


def test_context_receipt_and_legacy_id(local):
    _, t = local
    assert tasks.display_id(t.id) == "CTX-008" and t.id.endswith("128k")
    note = report._context_note(dict(basis="largest comparable prompt", predicted_input=224785,
                                    actual_input=178768))
    assert "Conservative fallback" in note and "178,768 actual" in note
    assert report._context_note(None) == ""
