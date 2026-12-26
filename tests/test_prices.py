import httpx
import yaml

from harness import config, interfaces, prices, registry


def endpoint(**kwargs):
    return dict({"tag": "host/fp8", "status": 0, "context_length": 131072,
                 "max_completion_tokens": 65536,
                 "supported_parameters": ["max_tokens", "temperature", "tools", "top_p"],
                 "pricing": {"prompt": "0.000002", "completion": "0.000005",
                             "input_cache_read": "0.0000004"}}, **kwargs)


def test_require_one_complete_standard_route():
    m = registry.Model("demo", "openai", "test/demo", max_tokens=65536,
                       temperature=1, sampling={"top_p": .95})
    bad = [endpoint(max_completion_tokens=32768), endpoint(max_completion_tokens=None),
           endpoint(context_length=65536), endpoint(status=-1), endpoint(service_tier="flex"),
           endpoint(service_tier="priority"), endpoint(pricing={"prompt": "0.000001"}),
           endpoint(supported_parameters=["temperature", "max_tokens", "tools"])]
    assert prices.quote(m, bad) is None
    assert prices.quote(m, bad + [endpoint()]) == ("host/fp8", {
        "input_per_mtok": 2, "output_per_mtok": 5, "cache_read_per_mtok": .4})
    m.pricing_endpoint = "retired"
    assert prices.quote(m, [endpoint()]) is None


def test_registration_and_refresh_do_not_use_the_32k_rate(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    routes = [endpoint(max_completion_tokens=32768, tag="cheap",
                       pricing={"prompt": "0", "completion": "0"}), endpoint()]
    def get(url, **kwargs):
        assert url.endswith("/test/demo/endpoints")
        return httpx.Response(200, request=httpx.Request("GET", url),
                              json={"data": {"id": "test/demo", "endpoints": routes}})
    monkeypatch.setattr(httpx, "get", get)
    monkeypatch.setattr(httpx.Client, "get", lambda self, url: get(url))
    path = interfaces.add_api_model(interfaces.PRESETS["openrouter"], "test/demo")
    before = path.read_bytes()
    assert yaml.safe_load(before)["pricing_endpoint"] == "host/fp8"
    routes[1]["pricing"]["completion"] = "0.000006"
    assert prices.refresh()["changed"][0]["new"] == (2, 6, .4, None)
    assert before == path.read_bytes()
    prices.refresh(apply=True)
    assert yaml.safe_load(path.read_bytes())["pricing"]["output_per_mtok"] == 6
    assert not prices.refresh()["changed"]
    routes.pop()
    assert prices.refresh(apply=True)["missing"]
    assert yaml.safe_load(path.read_bytes())["pricing"]["output_per_mtok"] == 6


def test_no_cross_provider_lookup(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    (tmp_path / "direct.yaml").write_text("name: direct\nprovider: openai\nmodel: test/demo\n"
                                         "base_url: https://api.moonshot.ai/v1\n")
    assert prices.refresh(apply=True)["checked"] == 0


def test_long_prompt_rate_changes_at_threshold_including_caches():
    model = registry.Model("demo", "openai", "test/demo", max_tokens=65536)
    e = endpoint()
    e["pricing"]["overrides"] = [{"min_prompt_tokens": 100001, "prompt": "0.000004",
                                  "completion": "0.000010", "input_cache_read": "0.000001"}]
    _, model.pricing = prices.quote(model, [e])
    assert abs(model.cost_usd(100000, 1000, 50000) - .125) < 1e-9
    assert abs(model.cost_usd(100001, 1000, 50000) - .260004) < 1e-9
    assert "long_min_tokens" not in prices.merged_rates(model, {"input_per_mtok": 1})


def test_unknown_price_is_not_a_free_model(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    monkeypatch.setattr(httpx, "get", lambda *a, **k: httpx.Response(
        404, request=httpx.Request("GET", a[0])))
    interfaces.add_api_model(interfaces.PRESETS["openrouter"], "test/missing")
    model, = registry.load_models(tmp_path)
    assert not model.pricing_set and model.cost_usd(100, 200) is None


def test_direct_openai_registration_uses_matching_rates_and_completion_cap(tmp_path, monkeypatch):
    from harness.adapters import OpenAICompatAdapter
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    (tmp_path / "reference.yaml").write_text(
        "name: codex-reference\nprovider: codex-cli\nmodel: gpt-test\n"
        "pricing: {input_per_mtok: 2, output_per_mtok: 10, cache_read_per_mtok: 0.1}\n")
    path = interfaces.add_api_model(interfaces.PRESETS["openai"], "gpt-test")
    data = yaml.safe_load(path.read_bytes())
    assert data["pricing"]["cache_read_per_mtok"] == .1 and data["temperature"] is None
    model = next(m for m in registry.load_models(tmp_path) if m.name == data["name"])
    adapter = OpenAICompatAdapter(model)
    monkeypatch.setattr(adapter, "_chat_stream", lambda payload, timeout: payload)
    payload = adapter.chat([{"role":"user", "content":"fixture"}])
    assert payload["max_completion_tokens"] == 65536
    assert "max_tokens" not in payload and "temperature" not in payload
    unknown = interfaces.add_api_model(interfaces.PRESETS["openai"], "gpt-other")
    assert "pricing" not in yaml.safe_load(unknown.read_bytes())
