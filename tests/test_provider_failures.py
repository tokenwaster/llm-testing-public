import json
from unittest.mock import Mock

import pytest

from harness import adapters, budget, registry, report, runner, tasks


def test_lightning_is_paid_for_all_tasks(monkeypatch):
    model = next(m for m in registry.load_models() if m.name == "nemotron-3.5-lightning-free")
    adapter = adapters.make_adapter(model)
    monkeypatch.setattr(adapter, "_chat_stream", lambda payload, timeout: payload)
    monkeypatch.setattr(adapter, "_chat_plain", lambda payload, timeout: payload)
    for task in tasks.load_tasks():
        assert model.for_task(task.id) is model
        adapter.task_category = task.category
        payload = adapter.chat([], tools=runner.TOOL_DEFS if task.tier >= 2 else None)
        assert payload["model"] == "nvidia/nemotron-3.5-lightning"
        assert payload["provider"] == {"only": ["coreweave/bf16"], "allow_fallbacks": False,
                                      "require_parameters": True}
        assert payload["max_tokens"] == 65536
    old = dict(model=model.name, cost_source="billed", cost_usd=0, tokens_in=10000, tokens_out=1000)
    assert budget._quote(model, old, 1, default_route=model.legacy_route) == pytest.approx(.00066)


def failed_finish():
    with pytest.raises(adapters.AdapterError) as exc:
        adapters._reject_degenerate(adapters.ChatResult("partial", 2000, tokens_out=25342,
                                                       stop_reason="error"), False)
    return exc.value


@pytest.mark.parametrize("failure", [
    lambda: adapters._classify_stream_error({"code": 502, "message": "Upstream error from Nvidia: Internal server error"}),
    lambda: adapters._classify_http(503, "Unavailable"),
    failed_finish,
])
def test_confirmed_outage_keeps_evidence_without_score(tmp_path, monkeypatch, failure):
    model = registry.Model("fixture", "openai", "fixture")
    task = tasks.Task("fixture-task", "math", 1, "fixture", tmp_path, "hi",
                      scoring={"type": "answer", "answer": "ok"}, max_retries=1)
    (tmp_path / "run.json").write_text('{"run_id":"fixture"}')
    adapter = Mock()
    adapter.chat.side_effect = failure()
    worker = runner.TaskRunner(tmp_path, model, adapter)
    monkeypatch.setattr(runner.time, "sleep", lambda *_: None)
    metrics = worker.run_task(task)
    folder = tmp_path / model.name / task.id
    assert adapter.chat.call_count == 2
    assert metrics["failure_mode"] == "provider_failure"
    assert not (folder / "score.json").exists()
    assert (folder / "transcript.jsonl").exists()
    assert report.availability([metrics])["endpoint_failures"] == 2
    assert json.loads((tmp_path / "run.json").read_bytes())["dropped_unscored"][0]["reason"] == "provider_failure"


def test_endpoint_flag_cannot_erase_a_model_outcome():
    outage = dict(error="upstream", error_kind="api", provider_failure=True)
    assert runner.provider_failure_only([outage, dict(error="DNS", error_kind="connect")])
    for outcome in [dict(tokens_out=80), dict(error="format", error_kind="format"),
                    dict(error="length", error_kind="runaway", tokens_out=65536),
                    dict(error="deadline", error_kind="think_timeout"),
                    dict(error="loop", error_kind="repetition_loop"),
                    dict(error="unknown", error_kind="api")]:
        assert not runner.provider_failure_only([outage, outcome])
        assert not runner.provider_failure_only([outcome, outage])
