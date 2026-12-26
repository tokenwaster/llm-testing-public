import pytest

from harness import config, discover
from harness.registry import load_models


@pytest.mark.parametrize('model_id, rates', [
    ('claude-haiku-5-5', (0.10, 0.50)),
    ('claude-sonnet-5-6', (2.0, 10.0)),
    ('claude-sonnet-5-5', (2.0, 10.0)),
    ('claude-opus-5-6', (4.0, 20.0)),
    ('claude-opus-5-5', (4.0, 20.0)),
    ('claude-haiku-4-5-20251001', (1.0, 5.0)),
    ('claude-sonnet-4-6', (3.0, 15.0)),
    ('claude-opus-4-8', (5.0, 25.0)),
    ('claude-fable-5-2', (8.0, 40.0)),
    ('claude-fable-5', (10.0, 50.0)),
])
def test_claude_registration_uses_pinned_model_pricing(tmp_path, monkeypatch, model_id, rates):
    monkeypatch.setattr(config, 'MODELS_DIR', tmp_path)
    monkeypatch.setattr(discover, 'resolve_claude_alias', lambda alias: model_id)
    alias = model_id if model_id == 'claude-fable-5-2' else model_id.split('-')[1]
    path = discover.add_claude(alias, progress=lambda _: None)
    model = load_models(tmp_path)[0]
    assert model.model == model_id
    assert model.pricing == dict(zip(('input_per_mtok', 'output_per_mtok'), rates))
    assert model.max_tokens == config.CLOUD_MAX_TOKENS
    assert model.temperature is None
    original = path.read_bytes()
    assert discover.add_claude(model_id, progress=lambda _: None) is None
    assert path.read_bytes() == original


def _local_catalog(tmp_path, monkeypatch, ids):
    from harness import gguf
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    monkeypatch.setattr(gguf, "_MODELS_DIR", tmp_path / "weights")
    monkeypatch.setattr(gguf, "_file_index", None)
    monkeypatch.setattr(discover.httpx, "get", lambda *a, **kw: discover.httpx.Response(
        200, json={"data": [{"id": k} for k in ids]}))


def test_sync_keeps_cloud_and_local_separate(tmp_path, monkeypatch):
    from harness import interfaces
    _local_catalog(tmp_path, monkeypatch, ["meta/muse-glimmer-1.5"] * 2)
    iface = {"name": "remote", "base_url": "https://remote.invalid/v1"}
    cloud = interfaces.add_api_model(iface, "meta/muse-glimmer-1.5", 1, 2)
    previous = cloud.read_bytes()
    local, = discover.add_lmstudio()
    assert local.stem == "muse-glimmer-1.5-local"
    assert not discover.add_lmstudio("http://127.0.0.1:1234/v1/")
    assert cloud.read_bytes() == previous
    assert {m.local for m in load_models(tmp_path)} == {True, False}


def test_reverse_registration_and_other_endpoints(tmp_path, monkeypatch):
    from harness import interfaces
    _local_catalog(tmp_path, monkeypatch, ["acme/model"])
    original, = discover.add_lmstudio()
    iface = {"name": "remote", "base_url": "https://remote.invalid/v1"}
    cloud = interfaces.add_api_model(iface, "acme/model", 1, 2)
    assert cloud.stem == "model-cloud"
    assert interfaces.add_api_model(iface, "acme/model", 1, 2) is None
    second = interfaces.add_api_model(dict(iface, base_url="https://other.invalid/v1"),
                                      "acme/model", 1, 2)
    assert second.stem == "model-cloud-2"
    assert original.stem == "model"
    assert len(load_models(tmp_path)) == 3


def test_sync_handles_aliases_custom_names_and_disabled_models(tmp_path, monkeypatch):
    from harness import gguf
    _local_catalog(tmp_path, monkeypatch, ["one/shared", "alias", "two/shared", "other"])
    weights = {"one/shared": "first", "alias": "first", "two/shared": "second"}
    monkeypatch.setattr(gguf, "find_gguf", lambda mid, exact: weights.get(mid))
    (tmp_path / "existing.yaml").write_text(
        "name: shared-local\nprovider: openai\nmodel: other\nlocal: true\nenabled: false\n")
    assert [p.stem for p in discover.add_lmstudio()] == ["shared", "shared-local-2"]
    assert not discover.add_lmstudio()
    assert len(load_models(tmp_path, include_disabled=True)) == 3


def test_muse_labels_do_not_rename_report_links():
    from harness import report
    from harness.experience import model_name
    assert model_name("muse-glimmer") == "Muse Glimmer (Original)"
    assert model_name("muse-glimmer-1.5-local") == "Muse Glimmer 1.5 (Local)"
    assert model_name("muse-glimmer-1.5") == "Muse Glimmer 1.5 (OpenRouter)"
    assert 'href="models/muse-glimmer.html"' in report._mlink("muse-glimmer")
