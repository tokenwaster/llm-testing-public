from harness.registry import Model
from harness.validate import validate_models


def _m(**kw):
    base = dict(name="m", provider="openai", model="x", base_url="http://x",
                source_file="m.yaml", temperature=0.2,
                max_tokens=65536)
    base.update(kw)
    return Model(**base)


def _has(problems, *fragments):
    return any(all(f in p for f in fragments) for p in problems)


def test_catches_an_inert_temperature_on_the_claude_cli():
    p = validate_models([_m(provider="claude-cli", temperature=0.2)])
    assert _has(p, "temperature=0.2", "never sent")


def test_a_null_temperature_on_claude_cli_is_fine():
    assert validate_models([_m(provider="claude-cli", temperature=None)]) == []


def test_catches_sampling_set_where_it_cannot_be_sent():
    p = validate_models([_m(provider="claude-cli", temperature=None,
                            sampling={"top_p": 0.9})])
    assert _has(p, "exposes no sampling flags")


def test_catches_a_typo_in_a_sampling_key():
    p = validate_models([_m(sampling={"tempreture": 0.5},
                            sampling_source="https://x")])
    assert _has(p, "unknown sampling key", "tempreture")


def test_catches_an_out_of_range_value():
    p = validate_models([_m(sampling={"top_p": 1.7}, sampling_source="https://x")])
    assert _has(p, "top_p=1.7", "outside the accepted range")


def test_catches_a_non_integer_top_k():
    p = validate_models([_m(sampling={"top_k": 20.5}, sampling_source="https://x")])
    assert _has(p, "top_k", "integer")


def test_catches_a_profile_no_category_maps_to():
    p = validate_models([_m(sampling_profiles={"creative": {"temperature": 1.5}},
                            sampling_source="https://x")])
    assert _has(p, "creative", "never used")


def test_catches_sampling_without_provenance():
    p = validate_models([_m(sampling={"top_p": 0.9})])
    assert _has(p, "sampling_source is empty")


def test_catches_a_non_url_source():
    p = validate_models([_m(sampling={"top_p": 0.9}, sampling_source="the docs")])
    assert _has(p, "must be a URL")


def test_catches_a_zero_max_tokens():
    p = validate_models([_m(max_tokens=0)])
    assert _has(p, "max_tokens must be a positive integer")


def test_catches_a_duplicate_model_name():
    p = validate_models([_m(source_file="a.yaml"), _m(source_file="b.yaml")])
    assert _has(p, "duplicate model name")


def test_the_live_registry_is_clean():
    assert validate_models() == []



def test_a_model_can_declare_itself_unsettable_on_a_settable_transport():
    assert _m().sampling_settable is True
    assert _m(sampling_settable_yaml=False).sampling_settable is False
    assert _m(provider="claude-cli").sampling_settable is False


def test_a_declared_temperature_on_an_unsettable_model_is_a_problem():
    p = validate_models([_m(sampling_settable_yaml=False, temperature=0.2,
                            sampling_unsettable_reason="takes no sampling")])
    assert _has(p, "temperature=0.2", "takes no sampling", "temperature: null")


def test_sampling_and_profiles_on_an_unsettable_model_are_problems():
    p = validate_models([_m(sampling_settable_yaml=False, temperature=None,
                            sampling_unsettable_reason="takes no sampling",
                            sampling={"top_p": 0.9},
                            sampling_profiles={"coding": {"temperature": 0.0}})])
    assert _has(p, "sampling", "never sent")
    assert _has(p, "sampling_profiles", "never sent")


def test_an_unsettable_claim_needs_a_source():
    p = validate_models([_m(sampling_settable_yaml=False, temperature=None)])
    assert _has(p, "sampling_settable: false", "needs a source")
    ok = validate_models([_m(sampling_settable_yaml=False, temperature=None,
                             sampling_unsettable_reason="reasoning model")])
    assert not _has(ok, "needs a source")


def test_the_reason_is_attributable_not_generic():
    m = _m(sampling_settable_yaml=False, temperature=None,
           sampling_unsettable_reason="takes no temperature or top_p")
    assert m.unsettable_reason == "takes no temperature or top_p"
    assert "Claude CLI" in _m(provider="claude-cli",
                              temperature=None).unsettable_reason
    assert _m().unsettable_reason == ""


def test_nothing_is_transmitted_for_an_unsettable_model():
    m = _m(sampling_settable_yaml=False, temperature=None,
           sampling={"top_p": 0.9})
    assert m.sampling_payload("reasoning") == {}


def test_the_yaml_key_is_the_friendly_name(tmp_path):
    from harness.registry import load_models
    (tmp_path / "x.yaml").write_text(
        "name: x\nprovider: openai\nmodel: x\nbase_url: http://x\n"
        "temperature: null\nsampling_settable: false\n"
        "sampling_unsettable_reason: reasoning model\n", encoding="utf-8")
    m = load_models(tmp_path, include_disabled=True)[0]
    assert m.sampling_settable is False
    assert m.unsettable_reason == "reasoning model"


def test_effort_is_rejected_on_a_transport_that_cannot_send_it():
    p = validate_models([_m(effort="high")])
    assert _has(p, "effort='high'", "claude-cli", "never receive")


def test_an_unknown_effort_level_is_rejected():
    p = validate_models([_m(provider="claude-cli", temperature=None,
                            effort="ultra")])
    assert _has(p, "not a level the CLI accepts")


def test_a_valid_effort_level_on_the_claude_cli_is_clean():
    p = validate_models([_m(provider="claude-cli", temperature=None,
                            effort="xhigh")])
    assert not _has(p, "effort")


def test_effort_is_only_settable_on_the_claude_cli():
    assert _m(provider="claude-cli", temperature=None).effort_settable is True
    assert _m().effort_settable is False


def test_an_unset_effort_reads_as_inherited_not_as_a_level():
    assert _m(provider="claude-cli", temperature=None).effort_as_tested == "inherited"
    assert _m(provider="claude-cli", temperature=None,
              effort="max").effort_as_tested == "max"
    assert _m().effort_as_tested == ""


def test_catches_a_cloud_model_below_the_cloud_budget():
    p = validate_models([_m(max_tokens=32768)])
    assert _has(p, "max_tokens=32,768", "below the cloud budget")


def test_a_recorded_provider_cap_allows_a_lower_cloud_budget():
    assert validate_models([_m(max_tokens=32768,
                               max_tokens_cap_source="https://x")]) == []


def test_a_local_model_keeps_its_smaller_budget():
    assert validate_models([_m(local=True, max_tokens=32768)]) == []


def test_new_api_model_yaml_gets_the_cloud_budget(tmp_path, monkeypatch):
    from harness import config, interfaces
    from harness.registry import load_models
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    monkeypatch.setattr(interfaces, "_endpoint_limits", lambda mid: (None, True))
    iface = {"name": "openrouter", "kind": "openai",
             "base_url": "https://openrouter.ai/api/v1", "key_env": "K"}
    interfaces.add_api_model(iface, "acme/big", in_price=1, out_price=2,
                             progress=lambda m: None)
    m = load_models(tmp_path, include_disabled=True)[0]
    assert m.max_tokens == 65536 and not m.max_tokens_cap_source and m.temperature == 0.2


def test_new_api_model_yaml_records_a_lower_provider_cap(tmp_path, monkeypatch):
    from harness import config, interfaces
    from harness.registry import load_models
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    monkeypatch.setattr(interfaces, "_endpoint_limits", lambda mid: (32768, True))
    iface = {"name": "openrouter", "kind": "openai",
             "base_url": "https://openrouter.ai/api/v1", "key_env": "K"}
    interfaces.add_api_model(iface, "acme/small", in_price=1, out_price=2,
                             progress=lambda m: None)
    m = load_models(tmp_path, include_disabled=True)[0]
    assert m.max_tokens == 32768
    assert "acme/small/endpoints" in m.max_tokens_cap_source


def test_registration_omits_unsupported_temperature_but_allows_top_p(tmp_path, monkeypatch):
    from harness import config, interfaces
    from harness.registry import load_models
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    endpoints = [{"max_completion_tokens": 262144, "supported_parameters": ["top_p"]}]
    monkeypatch.setattr(interfaces.httpx, "get", lambda *a, **kw: interfaces.httpx.Response(
        200, request=interfaces.httpx.Request("GET", a[0]), json={"data": {"endpoints": endpoints}}))
    interfaces.add_api_model(interfaces.PRESETS["openrouter"], "mistralai/mistral-5-nano",
                             in_price=0.042, out_price=0.12)
    model, = load_models(tmp_path)
    assert model.temperature is None and model.sampling_settable
    assert model.sampling_payload() == {}


def test_registration_uses_sampling_only_from_routes_that_fit_the_budget(tmp_path, monkeypatch):
    from harness import config, interfaces
    from harness.registry import load_models

    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    endpoints = [
        {"max_completion_tokens": 32768, "supported_parameters": ["temperature"]},
        {"max_completion_tokens": 131072, "supported_parameters": ["top_p"]},
    ]
    monkeypatch.setattr(interfaces.httpx, "get", lambda url, **kw: interfaces.httpx.Response(
        200, request=interfaces.httpx.Request("GET", url), json={"data": {"endpoints": endpoints}}))
    interfaces.add_api_model(interfaces.PRESETS["openrouter"], "acme/mixed",
                             in_price=1, out_price=2)
    model, = load_models(tmp_path)
    assert model.max_tokens == 65536
    assert not model.max_tokens_cap_source
    assert model.temperature is None

    endpoints.append({"max_completion_tokens": 65536, "supported_parameters": ["temperature"]})
    assert interfaces._endpoint_limits("acme/mixed") == (65536, True)
    endpoints[1]["max_completion_tokens"] = 64000
    endpoints.pop()
    assert interfaces._endpoint_limits("acme/mixed") == (64000, False)
