from types import SimpleNamespace

import pytest

from harness import adapters, config, interfaces, profiles, registry


@pytest.mark.parametrize("listed", [False, True])
def test_moonshot_flash_registration_and_payload(tmp_path, monkeypatch, listed):
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    key = "kimi-k3.2-flash"
    router = tmp_path / (key + ".yaml")
    original = ("name: " + key + "\nprovider: openai\nmodel: moonshotai/" + key +
                "\nbase_url: https://openrouter.ai/api/v1\n")
    router.write_text(original)
    iface = dict(interfaces.PRESETS["kimi"], name="kimi")
    monkeypatch.setattr(interfaces, "list_remote_models", lambda _: [{"id": key}] if listed else [])
    path = interfaces.add_api_model(iface, key)
    assert path.stem == key + "-moonshot"
    assert interfaces.add_api_model(iface, key) is None
    assert router.read_text() == original
    model = next(m for m in registry.load_models(tmp_path, True) if m.name == path.stem)
    assert model.enabled is listed and model.family_name == "Kimi"
    assert model.context_length == 1048576 and model.sampling_payload() == {}
    assert model.cost_usd(1000000, 1000000, 500000) == pytest.approx(1.353)
    assert profiles.effort_policy(model)["default"] == "max"
    adapter = adapters.make_adapter(model)
    msg = dict(role="assistant", content=None, reasoning_content="fixture",
               tool_calls=[dict(id="1", function=dict(name="read", arguments="{}"))])
    sent = []
    def post(payload, timeout):
        sent.append(payload)
        return SimpleNamespace(json=lambda: {"choices": [{"message": msg}]})
    monkeypatch.setattr(adapter, "_post", post)
    result = adapter.chat([], tools=[dict(name="read", description="read", parameters={})])
    assert result.continuation == msg
    assert sent[0]["max_completion_tokens"] == 65536
    assert not {"temperature", "top_p", "provider", "max_tokens", "reasoning_effort"} & sent[0].keys()
