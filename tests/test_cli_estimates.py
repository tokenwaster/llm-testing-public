import pytest

from harness import apicost, report
from harness.registry import Model


def model(provider="codex-cli"):
    return Model("test", provider, "test", pricing_set=True, pricing={
        "input_per_mtok": 2, "output_per_mtok": 10,
        "cache_read_per_mtok": .2, "cache_write_per_mtok": 2.5,
        "long_min_tokens": 200001, "long_input_per_mtok": 4,
        "long_output_per_mtok": 15, "long_cache_read_per_mtok": .4,
        "long_cache_write_per_mtok": 5})


@pytest.mark.parametrize("provider", ["codex-cli", "claude-cli"])
def test_cli_cache_attempts_and_repeats(provider):
    first = dict(tokens_in=100000, cache_read_tokens=60000, cache_write_tokens=20000,
                 tokens_out=500, over_cap_tokens=1000, reasoning_tokens=100)
    second = dict(tokens_in=150000, tokens_out=1000)
    row = dict(attempts=[first, second], cost_usd=999)
    estimate = apicost.cli_usage_estimate([row], model(provider))
    assert estimate["usd"] == pytest.approx(.04 + .012 + .05 + .01 + .30 + .01)
    row["n_runs"] = 2
    assert apicost.cli_usage_estimate([row], model(provider))["usd"] == pytest.approx(.211)


def test_long_rate_and_missing_evidence():
    m = model()
    a = dict(tokens_in=300000, tokens_out=1000)
    bad = dict(tokens_in=10, cache_read_tokens=50, tokens_out=1)
    partial = apicost.cli_usage_estimate([a, bad, {}], m)
    assert partial["usd"] == pytest.approx(1.215)
    assert partial["missing"] == 2
    assert "partial" in report._estimate_label(partial)
    assert apicost.cli_usage_estimate([bad], m) is None
    m.pricing_set = False
    assert apicost.cli_usage_estimate([a], m) is None
    assert apicost.cli_usage_estimate([a], model("anthropic")) is None


def test_estimate_is_separate_from_billing(monkeypatch):
    m = model()
    monkeypatch.setattr(report, "_model_of", lambda rows: m)
    monkeypatch.setattr(report, "_scaffold_total", lambda rows: 0)
    row = dict(model="test", task="example", status="ok", score={"status": "scored", "score": 1},
               tokens_in=100000, tokens_out=1000, attempts=[dict(tokens_in=100000, tokens_out=1000)],
               cost_usd=2, wall_ms=1000, n_attempts=1, n_retries=0, turns=1)
    summary = report._summarize([row])
    assert summary["cli_label"] == "API est. $0.2100"
    assert summary["cost_val"] is None and summary["api_cost_val"] is None
    assert summary["score_per_dollar"] == "—"
    assert report._task_cost(row) == summary["cli_label"]
