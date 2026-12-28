from dataclasses import replace
from types import SimpleNamespace

import pytest

from harness import adapters, budget, registry, runner, tools


AG = "ag-008-collections-fix"


@pytest.fixture
def ultra():
    return next(m for m in registry.load_models(include_disabled=True)
                if m.name == "nemotron-3-ultra-550b-a55b-free")


def test_ultra_pins_paid_provider_for_every_task(ultra, monkeypatch):
    from harness import tasks
    payloads = []
    monkeypatch.setattr(adapters.OpenAICompatAdapter, "_chat_plain",
                        lambda self, payload, timeout: payloads.append(payload))
    monkeypatch.setattr(adapters.OpenAICompatAdapter, "_chat_stream",
                        lambda self, payload, timeout: payloads.append(payload))
    for task in tasks.load_tasks():
        route = ultra.for_task(task.id)
        assert route is ultra
        adapter = adapters.make_adapter(route)
        adapter.task_category = task.category
        adapter.chat([], tools=tools.TOOL_DEFS if task.tier >= 2 else None)
        paid = payloads[-1]
        assert paid["model"] == "nvidia/nemotron-3-ultra-550b-a55b"
        assert paid["provider"] == {"only": ["kt/nvfp4"], "allow_fallbacks": False,
                                    "require_parameters": True}
        assert paid["max_tokens"] == 65536
        assert paid["temperature"] == 1 and paid["top_p"] == .95
    assert payloads and not ultra.paid_task
    assert ultra.for_task("future-task").model == paid["model"]


def test_paid_forecast_reprices_legacy_free_trials(ultra, monkeypatch):
    from harness import report, tasks
    defs = [SimpleNamespace(id=k, category="agentic", max_retries=1)
            for k in (AG, "ag-007-regression-hunt")]
    peer = replace(ultra, name="peer", legacy_route="")
    history = [dict(model=peer.name, run_id="past", tokens_in=10000, tokens_out=1000)]
    monkeypatch.setattr(tasks, "load_tasks", lambda: defs)
    monkeypatch.setattr(registry, "load_models", lambda **kw: [ultra, peer])
    monkeypatch.setattr(report, "load_all_runs", lambda: [
        dict(run_id="past", manifest=dict(model_sampling={"peer": {"max_tokens": 65536}}))])
    monkeypatch.setattr(report, "collect_task_data", lambda _: {t.id: {"history": history} for t in defs})
    row = budget.estimate([ultra], defs)["rows"][0]
    assert row["per_task"][AG]["cost"] == pytest.approx(.0045)
    assert row["per_task"][defs[1].id]["cost"] == pytest.approx(.0045)
    assert row["retry_scenario"]["task"] == AG
    assert "kt/nvfp4" in row["paid_route"]
    assert "kt/nvfp4" in budget.estimate([ultra], defs[1:])["rows"][0]["paid_route"]
    free_receipt = dict(history[0], model=ultra.name, cost_source="billed", cost_usd=0)
    history[:] = [free_receipt]
    sampling = {"past": {ultra.name: {"max_tokens": 65536}}}
    td = {AG: {"history": history}}
    cells, _, _ = budget._api_forecast(ultra, {AG: defs[0]}, td, {ultra.name: ultra}, sampling, {AG: defs[0]})
    assert cells[AG]["cost"] == pytest.approx(.0045)
    assert cells[AG]["basis"] == "projected" and free_receipt["cost_usd"] == 0
    assert budget._quote(ultra, dict(free_receipt, route_model=ultra.model, cost_usd=.008), 1) == .008


def test_paid_receipt_uses_same_history_key(tmp_path, monkeypatch, ultra):
    def fake_agent(self, task, folder, workspace, attempts):
        assert self.adapter.model.model == "nvidia/nemotron-3-ultra-550b-a55b"
        attempts.append(dict(tokens_in=10000, tokens_out=1000, served_by="KT"))
        return 1, "", "ok"
    monkeypatch.setattr(runner.TaskRunner, "_run_agentic", fake_agent)
    monkeypatch.setattr(runner.TaskRunner, "_score", lambda *args: {"score": 1, "status": "scored"})
    task = SimpleNamespace(id=AG, category="agentic", tier=2, setup_dir=None, content_hash="fixture")
    worker = runner.TaskRunner(tmp_path, ultra, adapters.make_adapter(ultra))
    metrics = worker.run_task(task)
    assert metrics["model"] == ultra.name
    assert metrics["served_by"] == ["KT"] and metrics["pricing_endpoint"] == "kt/nvfp4"
    assert metrics["cost_usd"] == pytest.approx(.0045)
    assert (tmp_path / ultra.name / AG / "score.json").is_file()
    assert metrics["route_model"] == ultra.model and not ultra.model.endswith(":free")
