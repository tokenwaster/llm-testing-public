from harness import catalog
from harness.adapters import _require_sampling_delivery
from harness.registry import Model
from harness.validate import validate_models

OR = "https://openrouter.ai/api/v1"


def _m(**kw):
    base = dict(name="m", provider="openai", model="acme/m", base_url=OR,
                max_tokens=65536, temperature=0.2, source_file="m.yaml")
    base.update(kw)
    return Model(**base)


def _routes(monkeypatch, params):
    monkeypatch.setattr(catalog, "load", lambda fetch=True: {
        "acme/m": {"context": 100_000, "params": params}})


def test_house_default_sends_only_what_the_route_accepts(monkeypatch):
    _routes(monkeypatch, ["temperature", "top_p", "max_tokens"])
    assert _m().sampling_payload("math") == {"temperature": 0.2, "top_p": 0.95}


def test_house_default_on_a_local_model_sends_both(monkeypatch):
    m = _m(local=True, base_url="http://localhost:1234/v1")
    assert m.sampling_payload() == {"temperature": 0.2, "top_p": 0.95, "top_k": 20}


def test_creator_values_replace_the_house_default(monkeypatch):
    _routes(monkeypatch, ["temperature", "top_p", "top_k"])
    m = _m(temperature=1.0, sampling={"top_p": 1.0}, sampling_source="https://x")
    assert m.sampling_payload() == {"temperature": 1.0, "top_p": 1.0}


def test_a_null_temperature_model_gets_no_house_default(monkeypatch):
    _routes(monkeypatch, ["temperature", "top_p", "top_k"])
    assert _m(temperature=None).sampling_payload() == {}


def test_an_unknown_route_gets_no_house_default(monkeypatch):
    monkeypatch.setattr(catalog, "load", lambda fetch=True: {})
    monkeypatch.setattr(catalog, "_from_endpoints", lambda mid: None)
    assert _m().sampling_payload() == {"temperature": 0.2}


def test_validator_refuses_a_key_no_provider_on_the_route_takes(monkeypatch):
    _routes(monkeypatch, ["temperature", "top_p"])
    p = validate_models([_m(sampling={"top_k": 64}, sampling_source="https://x")])
    assert any("does not accept top_k" in x for x in p)


def test_openrouter_requests_require_their_parameters():
    payload = {"temperature": 1.0, "top_p": 0.95,
               "provider": {"quantizations": ["fp8"]}}
    _require_sampling_delivery(payload, _m())
    assert payload["provider"] == {"quantizations": ["fp8"], "require_parameters": True}


def test_no_sampling_or_no_openrouter_leaves_routing_alone():
    p = {"max_tokens": 10}
    _require_sampling_delivery(p, _m())
    assert "provider" not in p
    p = {"temperature": 1.0}
    _require_sampling_delivery(p, _m(base_url="https://api.moonshot.ai/v1"))
    assert "provider" not in p


def test_drift_ignores_keys_the_route_never_delivered(monkeypatch):
    from harness.runner import _same_delivery
    _routes(monkeypatch, ["temperature", "top_p"])
    m = _m(temperature=1.0, sampling={"top_p": 0.95}, sampling_source="https://x")
    assert _same_delivery(m, {"temperature": 1.0, "top_p": 0.95, "top_k": 64},
                          m.sampling_payload())


def test_drift_still_flags_a_real_change(monkeypatch):
    from harness.runner import _same_delivery
    _routes(monkeypatch, ["temperature", "top_p"])
    m = _m(temperature=1.0, sampling={"top_p": 0.95}, sampling_source="https://x")
    assert not _same_delivery(m, {"temperature": 0.2}, m.sampling_payload())


def test_drift_treats_ignored_sampling_as_current():
    from harness.runner import _same_delivery
    m = _m(temperature=None, sampling_settable_yaml=False,
           sampling_unsettable_reason="provider ignores it")
    assert _same_delivery(m, {"temperature": 1.0, "top_k": 64}, m.sampling_payload())


def test_a_recorded_equivalent_counts_as_current(monkeypatch):
    from harness.runner import _same_delivery
    _routes(monkeypatch, ["temperature"])
    m = _m(temperature=None, sampling_source="https://x",
           sampling_equivalent=[{"temperature": 0.2}])
    assert _same_delivery(m, {"temperature": 0.2}, m.sampling_payload())
    assert not _same_delivery(m, {"temperature": 0.7}, m.sampling_payload())


def test_house_default_skips_a_key_only_a_fringe_endpoint_offers(monkeypatch):
    monkeypatch.setattr(catalog, "load", lambda fetch=True: {"acme/m": {
        "params": ["temperature", "top_p", "top_k"],
        "endpoints": [["temperature", "top_p"]] * 5 + [["temperature", "top_p", "top_k"]]}})
    assert _m().sampling_payload() == {"temperature": 0.2, "top_p": 0.95}


def test_lm_studio_gets_repeat_penalty_under_the_name_it_reads():
    from harness.adapters import _lmstudio_param_names
    local = _m(local=True, base_url="http://localhost:1234/v1")
    p = {"temperature": 1.0, "repetition_penalty": 1.1}
    _lmstudio_param_names(p, local)
    assert p == {"temperature": 1.0, "repeat_penalty": 1.1}
    cloud = {"repetition_penalty": 1.1}
    _lmstudio_param_names(cloud, _m())
    assert cloud == {"repetition_penalty": 1.1}
