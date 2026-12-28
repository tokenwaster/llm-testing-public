from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import pytest

from harness import adapters, ctxfit, discover, gguf, lmstudio, quantization, registry
from harness import runner, standalone, telemetry, validate


@pytest.fixture
def model():
    return registry.Model("fixture", "openai", "tiny@bf16", local=True,
                          base_url="http://localhost:1234/v1", gguf_file="tiny.gguf",
                          gguf_bytes=8, quantization="BF16", runtime="llama.cpp-dory2")


def test_default_route_and_no_fallback(model):
    default = replace(model, runtime="default")
    assert adapters.make_adapter(default)._url() == "http://localhost:1234/v1/chat/completions"
    with pytest.raises(adapters.AdapterError):
        adapters.make_adapter(model)._url()
    for change in (dict(local=False), dict(runtime="typo"), dict(key_env="SECRET"),
                   dict(gguf_file=""), dict(provider="mock")):
        assert validate.validate_models([replace(model, **change)])
    assert validate.validate_models([model]) == []


def test_launch_and_verify(model, tmp_path, monkeypatch):
    path = tmp_path / "tiny.gguf"
    path.write_bytes(b"x" * 8)
    monkeypatch.setattr(gguf, "_MODELS_DIR", tmp_path)
    monkeypatch.setattr(standalone, "SERVER", tmp_path / "llama-server.exe")
    monkeypatch.setattr(gguf, "read_meta", lambda _: {"general.architecture": "dory2"})
    assert not discover.probe_models([model])[model.name]["ok"]
    standalone.SERVER.touch()
    assert discover.probe_models([model])[model.name]["ok"]
    proc = Mock()
    proc.poll.return_value = None
    def spawn(*args, **kwargs):
        kwargs["stdout"].write(b"validate_override: Using metadata override 'dory2.num_loops' = 2\n"
                               b"validate_override: Using metadata override 'dory2.recurrent_kv_cache_mode' = per_loop\n"
                               b"offloaded 53/53 layers to GPU\n")
        return proc
    launch = Mock(side_effect=spawn)
    monkeypatch.setattr(standalone.subprocess, "Popen", launch)
    monkeypatch.setattr(standalone.util, "terminate_tree", Mock())
    props = dict(model_path=str(path), model_alias="abc", total_slots=1, model_ftype="BF16",
                 default_generation_settings={"n_ctx": 65536}, build_info="b1-c7a2009")
    monkeypatch.setattr(httpx, "get", lambda url, **kw: httpx.Response(
        200, request=httpx.Request("GET", url), json=props))
    server = standalone.Server()
    try:
        server.start(model, "abc", 65536, "max")
        args = launch.call_args.args[0]
        assert args[args.index("--model") + 1] == str(path.resolve())
        assert args[args.index("--host") + 1] == "127.0.0.1"
        assert "dory2.num_loops=int:2" in args[args.index("--override-kv") + 1]
        assert server.token not in args
        adapter = adapters.make_adapter(model)
        adapter.runtime = server
        assert adapter._url() == server.url + "/v1/chat/completions"
        assert adapter._headers()["Authorization"] == "Bearer " + server.token
        info = server.verified_info(model, "abc", {})
        assert info["actual"]["loops"] == 2
        assert info["weight_verified"] and info["quantization"] == "BF16"
        assert info["size_bytes"] == 8 and info["instance"] == "abc"
        for k, bad in dict(model_path="wrong", model_alias="wrong", total_slots=2, model_ftype="Q8",
                           build_info="unknown", default_generation_settings={"n_ctx": 4096}).items():
            original = props[k]
            props[k] = bad
            with pytest.raises(quantization.WeightError):
                server.verified_info(model, "abc", {})
            props[k] = original
    finally:
        server.close()
    standalone.util.terminate_tree.assert_called_once_with(proc)


def test_runner_isolates_and_closes_on_failure(model, monkeypatch, tmp_path):
    for name in ("load_model", "unload_all", "lms_exe", "verified_info"):
        monkeypatch.setattr(lmstudio, name, Mock(side_effect=AssertionError(name)))
    monkeypatch.setattr(quantization, "check_pin", lambda _: {})
    monkeypatch.setattr(ctxfit, "plan", lambda *_: {})
    monkeypatch.setattr(runner, "_gpu_vram_mb", lambda: None)
    monkeypatch.setattr(runner, "_load_footprint", lambda *_: None)
    monkeypatch.setattr(telemetry.GpuSampler, "available", lambda: False)
    server = Mock()
    server.start.side_effect = quantization.WeightError("load failed")
    monkeypatch.setattr(standalone, "Server", lambda: server)
    task = SimpleNamespace(tier=1, prompt="example", id="fixture")
    runner.run_model(tmp_path, model, [task])
    server.start.assert_called_once()
    assert server.method_calls[-1][0] == "close"
    assert not list(tmp_path.rglob("score.json"))


def test_dory_cache_only_counts_attention_and_repeats_middle(tmp_path):
    file = tmp_path / "test.gguf"
    file.touch()
    meta = {"general.architecture": "dory2", "dory2.block_count": 4,
            "dory2.attention.head_count_kv": 8, "dory2.attention.key_length": 128,
            "dory2.layer_pattern": "M*-*", "dory2.input_layer_count": 1,
            "dory2.recurrent_layer_count": 2}
    assert gguf._kv_components(file, meta)["per_tok"] == 3 * 8 * 256 * 2


def test_standalone_uses_reported_token_counts_only(model, monkeypatch):
    from contextlib import nullcontext
    adapter = adapters.make_adapter(model)
    adapter.instance_id = "fixture"
    adapter.runtime = SimpleNamespace(url="http://127.0.0.1:12345", token="test")
    lines = [
        'data: {"choices":[{"delta":{"reasoning_content":"long reasoning string"}}]}',
        'data: {"choices":[{"delta":{"content":"ok"},"finish_reason":"stop"}],"usage":{"completion_tokens":4}}',
        'data: [DONE]',
    ]
    monkeypatch.setattr(httpx, "stream", lambda *a, **kw: nullcontext(
        httpx.Response(200, text="\n".join(lines))))
    result = adapter.chat([{"role": "user", "content": "ok"}])
    assert result.tokens_out == 4 and result.reasoning_tokens is None
