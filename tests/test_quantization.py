import json
from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import pytest

from harness import config, discover, gguf, lmstudio, quantization as q, registry, report, runner
from harness.util import write_json


@pytest.fixture
def weights(tmp_path, monkeypatch):
    root = tmp_path / "weights"
    repo = root / "example" / "tiny-GGUF"
    repo.mkdir(parents=True)
    models = tmp_path / "models"
    models.mkdir()
    monkeypatch.setattr(config, "MODELS_DIR", models)
    monkeypatch.setattr(config, "RUNS_DIR", tmp_path / "runs")
    monkeypatch.setattr(gguf, "_MODELS_DIR", root)
    monkeypatch.setattr(gguf, "_file_index", None)
    entries = []
    for quant, size in (("Q4_K_M", 40), ("Q6_K", 60)):
        file = repo / ("tiny-" + quant + ".gguf")
        file.write_bytes(b"x" * size)
        entries.append(dict(domain="llm", defaultIdentifier="tiny@" + quant.lower(),
                            autoIdentifiers=["tiny", "example/tiny@" + quant.lower()],
                            entryPoint=dict(absPath=str(file), sizeBytes=size), quant=dict(name=quant),
                            sizeBytes=size + 5))
    write_json(tmp_path / ".internal/model-index-cache.json", dict(models=entries))
    monkeypatch.setattr(discover.httpx, "get", lambda *a, **kw: httpx.Response(
        200, json={"data": [{"id": "tiny"}, {"id": "tiny@q4_k_m"}]}))
    assert len(discover.add_lmstudio()) == 2
    return registry.load_models(models)


def test_sync_pins_individual_files_and_deduplicates_aliases(weights):
    a, b = weights
    assert a.variant_group == b.variant_group and a.family_name == b.family_name
    assert (a.quantization, b.quantization) == ("Q4_K_M", "Q6_K")
    assert gguf.find_gguf("tiny", exact=True) is None
    assert gguf.find_gguf("example/tiny@q6_k", exact=True) == q.pinned_path(b)
    assert a.weight_id != b.weight_id and not discover.add_lmstudio()
    assert q.check_pin(a)["gguf_bytes"] == 40
    q.pinned_path(a).write_bytes(b"replaced")
    with pytest.raises(q.WeightError):
        q.check_pin(a)


@pytest.mark.parametrize("file_type,quant", [(39, "NVFP4"), (19, "IQ2_XXS")])
def test_nemotron_unknown_lms_quant_requires_exact_file(weights, monkeypatch, file_type, quant):
    import dataclasses
    file = gguf._MODELS_DIR / "example/tiny-GGUF/novel.gguf"
    file.write_bytes(b"fixture")
    relative = file.relative_to(gguf._MODELS_DIR).as_posix()
    item = dict(domain="llm", defaultIdentifier="novel", indexedModelIdentifier=relative,
                autoIdentifiers=["novel@?"], entryPoint=dict(absPath=str(file), sizeBytes=7))
    write_json(gguf._MODELS_DIR.parent / ".internal/model-index-cache.json", dict(models=[item]))
    meta = {"general.architecture": "nemotron_h_moe", "general.file_type": file_type}
    monkeypatch.setattr(gguf, "read_meta", lambda _: meta)
    created, remaining = discover._sync_variants([{"id": "novel"}], weights,
        discover.LMSTUDIO_DEFAULT_URL, "LMSTUDIO_API_KEY", lambda _: None)
    assert len(created) == 1 and not remaining
    model = next(m for m in registry.load_models(config.MODELS_DIR) if m.gguf_file == relative)
    assert model.model == relative and model.quantization == quant
    pin = q.check_pin(model)
    with pytest.raises(q.WeightError):
        q.check_pin(dataclasses.replace(model, model="novel"))
    pin["exact_file"] = True
    info = dict(identifier="test", modelKey="novel", indexedModelIdentifier=relative, sizeBytes=7)
    assert lmstudio._instance_row(info, "test", pin)["quantization"] == quant
    with pytest.raises(q.WeightError):
        lmstudio._instance_row(dict(info, indexedModelIdentifier="novel"), "test", pin)
    meta["general.file_type"] = 999
    with pytest.raises(q.WeightError):
        q.check_pin(model)


def test_reject_historical_substitution(weights):
    a, b = weights
    path = config.RUNS_DIR / "old" / a.name / "model_meta.json"
    write_json(path, {"local": True, "model_info": {"quantization": b.quantization}})
    before = path.read_bytes()
    with pytest.raises(q.WeightError, match="history"):
        q.check_pin(a)
    assert path.read_bytes() == before


def test_standalone_rerun_reads_verified_weight_receipt(weights):
    a, b = weights
    path = config.RUNS_DIR / "prior" / a.name / "model_meta.json"
    receipt = dict(q.pin_fields(q.check_pin(a)), verified=True)
    saved = dict(local=True, model_info={"runtime": "llama.cpp-dory2"}, weights=receipt)
    write_json(path, saved)
    before = path.read_bytes()
    assert q.check_pin(a)["quantization"] == a.quantization
    assert path.read_bytes() == before
    for change in ({"verified": False}, {"gguf_file": ""}, {"gguf_bytes": 0},
                   {"quantization": b.quantization}, {"gguf_file": b.gguf_file},
                   {"gguf_bytes": b.gguf_bytes}):
        write_json(path, dict(saved, weights={**receipt, **change}))
        with pytest.raises(q.WeightError):
            q.check_pin(a)
    write_json(path, dict(saved, model_info={"quantization": b.quantization}))
    with pytest.raises(q.WeightError, match="Conflicting precision"):
        q.check_pin(a)


def runtime(monkeypatch, model, *, size=45, quant="Q4_K_M", instance="selected", key=None):
    def get(url, **kwargs):
        assert url.endswith("/api/v1/models")
        return httpx.Response(200, request=httpx.Request("GET", url), json={"models": [{
            "key": key or model.model, "size_bytes": size, "quantization": {"name": quant},
            "loaded_instances": [{"id": instance}]}]})
    monkeypatch.setattr(lmstudio.httpx, "get", get)


@pytest.mark.parametrize("wrong", [dict(size=41), dict(quant="Q6_K"), dict(instance="unrelated"),
                                   dict(key="different-model"), dict(quant=None)])
def test_verify_specific_loaded_instance(weights, monkeypatch, wrong):
    model = weights[0]
    runtime(monkeypatch, model)
    assert lmstudio.verified_info(model, "selected")["weight_verified"]
    runtime(monkeypatch, model, **wrong)
    with pytest.raises(q.WeightError):
        lmstudio.verified_info(model, "selected")


def test_unverified_load_never_scores(weights, tmp_path, monkeypatch):
    from harness import ctxfit, telemetry
    model = weights[0]
    rd = tmp_path / "test"
    write_json(rd / "run.json", {"run_id": "test", "models": [model.name]})
    task = SimpleNamespace(id="sample", tier=1)
    monkeypatch.setattr(telemetry.GpuSampler, "available", lambda: False)
    monkeypatch.setattr(lmstudio, "lms_exe", lambda: "fake")
    monkeypatch.setattr(runner, "_gpu_vram_mb", lambda: None)
    monkeypatch.setattr(runner, "_load_footprint", lambda *a: None)
    monkeypatch.setattr(ctxfit, "plan", lambda *a: {})
    monkeypatch.setattr(runner, "load_plan", lambda *a: [(4096, "max", [task])])
    loader = Mock(return_value=10)
    monkeypatch.setattr(lmstudio, "load_model", loader)
    monkeypatch.setattr(lmstudio, "verified_info", Mock(side_effect=q.WeightError("wrong file")))
    spy = Mock(side_effect=AssertionError("must not call a model"))
    monkeypatch.setattr(runner.TaskRunner, "warm_up", spy)
    runner.run_model(rd, model, [task], manage_memory=False)
    assert loader.call_args.args[0] == model.model != model.gguf_file
    assert loader.call_args.kwargs["pin"]["gguf_file"] == model.gguf_file
    assert loader.call_args.kwargs["identifier"].startswith("suite-")
    spy.assert_not_called()
    assert not list(rd.rglob("score.json"))
    assert json.loads((rd/"run.json").read_bytes())["stopped_reason"] == "weight_mismatch"


def test_mixed_history_separated_without_editing_files(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "STAGING_DIR", tmp_path / "empty")
    for n, quant in enumerate(["Q4_K_M", "Q6_K"]):
        base = tmp_path / str(n)
        write_json(base/"run.json", {"models": ["same"]})
        write_json(base/"same/model_meta.json", dict(local=True, model_info=dict(quantization=quant)))
        write_json(base/"same/task/metrics.json", dict(task="task", model="same", tier=1, category="c"))
        write_json(base/"same/task/score.json", dict(status="scored", score=n))
    before = [p.read_bytes() for p in tmp_path.rglob("*.json")]
    runs = report.load_all_runs(tmp_path)
    td = report.collect_task_data(runs)["task"]["agg"]
    assert {m:e["score"]["score"] for m,e in td.items()} == {
        "same--recorded-q4_k_m": 0, "same--recorded-q6_k": 1}
    assert [p.read_bytes() for p in tmp_path.rglob("*.json")] == before


def test_paired_metrics_exclude_unmatched_settings(weights):
    runs = []
    defs = {tid:SimpleNamespace(content_hash="v1") for tid in ("one", "two")}
    for i, m in enumerate(weights):
        manifest = dict(model_sampling={m.name:dict(max_tokens=100)}, env={"gpu":"GPU"}, mode="serial")
        results = [dict(task=t, tier=1, category="code", task_hash="v1", model=m.name, context={"loaded": 65536},
                        sampling_used={"temperature": i if t=="two" else .2},
                        model_meta=dict(local=True, gpu=dict(energy_wh=10, vram_peak_mb=4096)),
                        weights=dict(verified=True, quantization=m.quantization,
                                     gguf_file=m.gguf_file, variant_group=m.variant_group, gguf_bytes=m.gguf_bytes),
                        score=dict(status="scored", score=.5+i*.5), attempts=[], wall_ms=10,
                        reasoning_tokens=30, gen_tokens_per_sec=20) for t in defs]
        runs.append(dict(run_id=str(i), manifest=manifest, results=results))
    pairs = q.comparisons(report.collect_task_data(runs), defs, runs, ["one"])
    pair, = pairs
    assert pair["count"] == pair["front"] == 1 and pair["delta"] == .5
    assert pair["size_delta"] == .5 and pair["left"]["peak"] == 4
    assert pair["left"]["energy"] == 5 and pair["right"]["reasoning"] == 30
    assert pair["right"]["sigma"] is None
    runs[0]["results"][0]["weights"]["verified"] = False
    assert not q.comparisons(report.collect_task_data(runs), defs, runs, [])


def test_pinned_instance_receipt_and_mid_task_change(weights, tmp_path, monkeypatch):
    from harness.adapters import ChatResult, OpenAICompatAdapter
    model = weights[0]
    adapter = OpenAICompatAdapter(model)
    adapter.instance_id = "unique"
    fake = Mock(return_value=ChatResult("ANSWER: 4", 10, tokens_in=12, tokens_out=4))
    monkeypatch.setattr(adapter, "_chat_stream", fake)
    tr = runner.TaskRunner(tmp_path, model, adapter)
    tr.weight_pin = q.check_pin(model)
    tr.weights = dict(q.pin_fields(tr.weight_pin), verified=True, instance="unique")
    task = SimpleNamespace(id="sample", setup_dir=None, tier=1, scoring_type="answer",
                           category="math", content_hash="v1", max_retries=0, timeout_s=10,
                           prompt="What is two plus two?", scoring={"answer":"4","match":"exact"})
    runtime(monkeypatch, model, instance="unique")
    meta = tr.warm_up(model_info=lmstudio.verified_info(model, "unique"))
    assert meta["weights"]["quantization"] == "Q4_K_M"
    metrics = tr.run_task(task)
    assert fake.call_args.args[0]["model"] == "unique"
    assert metrics["weights"]["gguf_file"] == model.gguf_file
    task.id = "wrong"
    runtime(monkeypatch, model, instance="unique", quant="Q6_K")
    with pytest.raises(runner.RequestRejected, match="Q6_K"):
        tr.run_task(task)
    assert not (tmp_path/model.name/"wrong/score.json").exists()


def test_compare_page_and_field_note(weights, tmp_path, monkeypatch):
    from harness import experience
    monkeypatch.setattr(report, "_model_prefs", lambda: ({}, set()))
    monkeypatch.setattr(report, "_registry", lambda: {m.name:m for m in weights})
    monkeypatch.setattr(report, "_EQUIV_MODELS", {m.name:m for m in weights})
    monkeypatch.setattr(report, "_RUNS_BASE", tmp_path)
    monkeypatch.setattr(report, "task_tiers", lambda *args: {"one":"frontier"})
    monkeypatch.setattr(report, "discrimination_stats", lambda *args: {"frontier_subset":["one"]})
    defs = {"one": SimpleNamespace(content_hash="v1", category="math", title="One", scoring_type="answer")}
    runs = []
    for i, m in enumerate(weights):
        pin = q.pin_fields(q.check_pin(m))
        manifest = dict(model_sampling={m.name:dict(max_tokens=100)}, env={"gpu":"GPU"},
                        mode="serial", started="2026-12-20", suite_version="0.7.40")
        row = dict(task="one", category="math", tier=1, model=m.name, task_hash="v1",
                   status="ok", tokens_in=4, tokens_out=2, n_attempts=1, n_retries=0,
                   model_meta=dict(local=True, gpu=dict(energy_wh=1, vram_peak_mb=1024)),
                   context=dict(loaded=4096), weights=dict(**pin, verified=True),
                   score=dict(status="scored", score=i), attempts=[], sampling_used={}, wall_ms=1000)
        runs.append(dict(run_id=str(i),manifest=manifest,results=[row]))
    page = report.build_compare_page(runs, defs, quant_only=True)
    assert 'id="quant-1"' in page and "Q4_K_M" in page and "Q6_K" in page
    assert "1 matched task" in page and "+50.0%" in page
    assert "Score per GiB" in page and "1.0000" in page
    assert str(tmp_path) not in page
    td = report.collect_task_data(runs)
    pairs = q.comparisons(td, defs, runs, ["one"])
    notes = report._field_notes(td, defs, {m.name:dict(local=True) for m in weights},
                                {}, {m.name:m for m in weights}, ["0","1"], ["one"], pairs)
    assert notes[0]["kind"] == "Weight precision"
    assert notes[0]["href"] == "quantizations.html#quant-1"
    data = experience.dataset(runs, defs)
    assert "GGUF" in data["models"][weights[0].name]["name"]


def test_same_scores_can_still_show_reasoning_or_repetition_differences():
    a = dict(loops=0, samples=3, reasoning=100, energy=3)
    b = dict(loops=1, samples=3, reasoning=200, energy=4)
    pair = dict(left=a, right=b, changes=[dict(delta=0)])
    assert "Repetition" in q.finding(pair)
    b["loops"] = 0
    assert "Reasoning" in q.finding(pair)
    b["reasoning"] = None
    assert "GPU energy" in q.finding(pair)


def test_file_size_can_include_a_projector_but_not_a_different_alias(weights, monkeypatch):
    model = weights[0]
    runtime(monkeypatch, model, size=40)
    assert lmstudio.verified_info(model, "selected")["size_bytes"] == 40
    runtime(monkeypatch, model, key=weights[1].model)
    with pytest.raises(q.WeightError):
        lmstudio.verified_info(model, "selected")


def test_different_load_conditions_never_pair(weights):
    a, b = weights
    assert a.variant_group == b.variant_group
    assert q.group_key("example/tiny-GGUF/tiny-QAT-Q4_K_M.gguf", "Q4_K_M") != a.variant_group
    assert q.group_key("different/tiny-GGUF/tiny-Q6_K.gguf", "Q6_K") != b.variant_group


def test_missing_gguf_never_falls_back_to_another_precision(weights):
    model = weights[1]
    q.pinned_path(model).unlink()
    with pytest.raises(q.WeightError, match="missing"):
        q.check_pin(model)
    assert q.pinned_path(weights[0]).is_file()


def test_variant_alias_cannot_follow_new_default(weights):
    from dataclasses import replace
    base = weights[0]
    assert base.quantization in q.display_name(base)
    assert base.quantization in q.display_name(replace(base, name="legacy"))
    with pytest.raises(q.WeightError, match="ambiguous"):
        q.check_pin(replace(base, model="tiny"))


def test_pinned_request_requires_verified_instance(weights):
    from harness.adapters import OpenAICompatAdapter, AdapterError
    adapter = OpenAICompatAdapter(weights[0])
    with pytest.raises(AdapterError, match="verified loaded instance"):
        adapter.chat([{"role": "user", "content": "fixture"}])


def test_context_plan_matches_even_when_variants_selected_separately(weights, monkeypatch):
    from harness import ctxfit, tasks
    a, b = weights
    task = SimpleNamespace(id="one", prompt="x" * 10)
    monkeypatch.setattr(tasks, "load_tasks", lambda: [task])
    monkeypatch.setattr(registry, "load_models", lambda **kwargs: weights)
    monkeypatch.setattr(ctxfit, "_evidence", lambda *args: dict(
        meta_max={a.name:262144,b.name:262144}, proven={},
        obs={a.name: {"one": 171386}, b.name: {"one": 186196}}))
    for m in weights:
        plan = ctxfit.plan([m], [task])[m.name]
        assert plan["tasks"]["one"]["need"] == 186196 + 32768
        assert runner.context_buckets(m, [task], plan)[0][0] == 229376


def test_pinned_load_uses_actual_instance_settings(weights, tmp_path, monkeypatch):
    from harness import ctxfit, telemetry
    model = weights[0]
    rd = tmp_path / "synthetic"
    task = SimpleNamespace(id="sample", tier=1)
    monkeypatch.setattr(lmstudio, "SERVER_LOG_DIR", tmp_path / "logs")
    monkeypatch.setattr(lmstudio, "lms_exe", lambda: "fake")
    monkeypatch.setattr(lmstudio, "unload_all", lambda **kw: True)
    monkeypatch.setattr(runner, "_gpu_vram_mb", lambda: 24576)
    monkeypatch.setattr(runner, "_load_footprint", lambda *a: dict(
        weights_gb=20, kv_per_tok_gb=0, kv_fixed_gb=0, gguf_bytes=model.gguf_bytes))
    monkeypatch.setattr(ctxfit, "plan", lambda *a: {})
    monkeypatch.setattr(runner, "load_plan", lambda *a: [(65536, "max", [task])])
    monkeypatch.setattr(telemetry, "available_ram_mib", lambda: 10000)
    sampler = Mock()
    sampler.baseline.return_value = 7500
    sampler.stop.return_value = dict(vram_peak_mb=22000, power_avg_w=20, energy_wh=1)
    sampler.window.return_value = dict(vram_peak_mb=22000, vram_avg_mb=21000, n_samples=10)
    monkeypatch.setattr(telemetry, "GpuSampler", Mock(return_value=sampler))
    def load(path, **kwargs):
        assert kwargs["gpu_offload"] == "auto"
        instances = [dict(id="other", config=dict(context_length=10)),
                     dict(id=kwargs["identifier"], config=dict(context_length=49152, parallel=1,
                          flash_attention=True, offload_kv_cache_to_gpu=True, secret="excluded"))]
        monkeypatch.setattr(lmstudio.httpx, "get", lambda *a, **kw: httpx.Response(
            200, request=httpx.Request("GET", "https://fixture.invalid"),
            json=dict(models=[dict(key=model.model, size_bytes=45, quantization={"name": model.quantization},
                                   loaded_instances=instances)])))
        return 10
    monkeypatch.setattr(lmstudio, "load_model", load)
    monkeypatch.setattr(runner, "make_adapter", lambda _: Mock())
    def fake_task(self, task):
        row = dict(status="ok", wall_ms=100, tokens_in=2, tokens_out=3, n_retries=0)
        self.task_window = sampler.window(0)
        write_json(rd / model.name / task.id / "metrics.json", row)
        return row
    monkeypatch.setattr(runner.TaskRunner, "run_task", fake_task)
    runner.run_model(rd, model, [task])
    group = json.loads((rd/model.name/"model_meta.json").read_bytes())["context_groups"][0]
    hw = json.loads((rd/model.name/task.id/"metrics.json").read_bytes())["hardware"]
    assert hw["actual"]["context_length"] == 49152
    assert hw["actual"]["placement"] == "unknown"
    assert hw["requested_ctx"] == 65536 and hw["requested_gpu"] == group["gpu"] == "auto"
    assert hw["background_mib"] == 7500 and "secret" not in hw["actual"]
    assert hw["load_id"] == group["load_id"]
    assert hw["telemetry"]["vram_peak_mb"] == 22000


def _receipt(model, instance="suite-test"):
    return dict(identifier=instance, modelKey=model.model,
                indexedModelIdentifier=model.model, quantization={"name": model.quantization},
                sizeBytes=model.gguf_bytes, contextLength=4096, parallel=1)


@pytest.mark.parametrize("gpu", ["max", "auto"])
def test_sdk_variant_selection_and_private_token(weights, monkeypatch, gpu):
    model = weights[1]
    model.key_env = "LM_TEST_TOKEN"
    monkeypatch.setenv(model.key_env, "test-private-token")
    pin = q.check_pin(model)
    monkeypatch.setattr(lmstudio, "_variant_sdk", lambda: ("node", "sdk.cjs"))

    def run(cmd, timeout, **kw):
        assert cmd[0] == "node" and cmd[-1] == "sdk.cjs"
        assert model.api_key not in str(cmd)
        request = json.loads(kw["input_bytes"])
        assert request["token"] == model.api_key
        assert request["key"] == model.model and request["key"].endswith("@q6_k")
        assert request["id"] == "suite-test"
        assert request["config"]["contextLength"] == 4096
        assert request["config"]["maxParallelPredictions"] == 1
        assert request["config"].get("gpu") == ({"ratio": "max"} if gpu == "max" else None)
        return SimpleNamespace(returncode=0, timed_out=False, stdout=json.dumps(_receipt(model)))

    monkeypatch.setattr(lmstudio, "run_capped", run)
    lmstudio.load_model(model.model, context_length=4096, gpu_offload=gpu,
                        identifier="suite-test", model=model, pin=pin)
    assert pin["sdk_instance"] == "suite-test"


def test_nondefault_variant_missing_in_grouped_inventory(weights, monkeypatch):
    model = weights[1]
    pin = dict(q.check_pin(model), sdk_instance="suite-test")
    runtime(monkeypatch, weights[0], instance="other")
    monkeypatch.setattr(lmstudio, "lms_exe", lambda: "lms")
    rows = [_receipt(weights[0], "other"), _receipt(model)]
    def ps(cmd, timeout):
        assert cmd == ["lms", "ps", "--json"]
        return SimpleNamespace(returncode=0, stdout=json.dumps(rows))
    monkeypatch.setattr(lmstudio, "run_capped", ps)
    info = lmstudio.verified_info(model, "suite-test", pin)
    assert info["actual"] == {"parallel": 1, "context_length": 4096}
    assert info["weight_verified"] and info["quantization"] == "Q6_K"
    for bad in [dict(identifier="unexpected"), dict(sizeBytes=41),
                dict(indexedModelIdentifier="different.gguf"), dict(modelKey=weights[0].model),
                dict(quantization={"name": "Q4_K_M"}), dict(deviceIdentifier="remote")]:
        rows[1] = {**_receipt(model), **bad}
        with pytest.raises(q.WeightError):
            lmstudio.verified_info(model, "suite-test", pin)
    rows[:] = [_receipt(model), _receipt(model)]
    with pytest.raises(q.WeightError):
        lmstudio.verified_info(model, "suite-test", pin)


def test_sdk_wrong_precision_never_falls_back(weights, monkeypatch):
    model = weights[1]
    pin = q.check_pin(model)
    monkeypatch.setattr(lmstudio, "_variant_sdk", lambda: ("node", "sdk.cjs"))
    wrong = _receipt(weights[0])
    run = Mock(return_value=SimpleNamespace(returncode=0, timed_out=False, stdout=json.dumps(wrong)))
    monkeypatch.setattr(lmstudio, "run_capped", run)
    with pytest.raises(q.WeightError):
        lmstudio.load_model(model.model, identifier="suite-test", model=model, pin=pin)
    assert run.call_count == 1 and "sdk_instance" not in pin


def test_cli_fallback_never_uses_filename_or_unqualified_key(weights, monkeypatch):
    model = weights[0]
    pin = q.check_pin(model)
    monkeypatch.setattr(lmstudio, "_variant_sdk", lambda: None)
    monkeypatch.setattr(lmstudio, "lms_exe", lambda: "lms")
    run = Mock(return_value=SimpleNamespace(returncode=1, timed_out=False,
                                            stderr="Model not found", stdout=""))
    monkeypatch.setattr(lmstudio, "run_capped", run)
    for invalid in (model.gguf_file, "tiny"):
        with pytest.raises(q.WeightError):
            lmstudio.load_model(invalid, identifier="suite-test", model=model, pin=pin)
    assert lmstudio.load_model(model.model, identifier="suite-test", model=model, pin=pin) is None
    assert run.call_count == 1
    assert run.call_args.args[0][:3] == ["lms", "load", model.model]


def test_sync_does_not_register_a_filename_as_a_load_key(weights, monkeypatch):
    catalog = q.catalog()
    for entry in catalog.values():
        entry["aliases"] = {"tiny", entry["gguf_file"]}
    monkeypatch.setattr(q, "catalog", lambda: catalog)
    log = []
    created, _ = discover._sync_variants([dict(id="tiny")], [], weights[0].base_url, None, log.append)
    assert not created and len(log) == 2
    assert all("no unique LM Studio key" in line for line in log)


def test_task_gains_weight_models_equally_and_order_by_precision():
    def pair(group, lo, hi, change):
        return dict(group=group, key=group+hi, left=dict(quant=lo), right=dict(quant=hi),
                    changes=[dict(task="x", delta=change), dict(task="tie", delta=0)])
    rows = q.task_effects([pair("a", "Q4_K_M", "Q6_K", .2), pair("a", "Q6_K", "Q8_0", .4),
                           pair("a", "Q4_K_M", "Q8_0", .6), pair("b", "BF16", "Q8_0", .1),
                           pair("c", "Q4_K_M", "Q4_0", 1), pair("d", "custom", "Q8_0", 1)])
    assert [r["task"] for r in rows] == ["x", "tie"]
    assert rows[0]["delta"] == pytest.approx(.15)
    assert (rows[0]["models"], rows[0]["pairs"], rows[0]["up"], rows[0]["down"]) == (2, 4, 1, 1)
    assert rows[1]["flat"] == 2


def test_raw_output_preserves_turns_and_scrubs_public_secrets(tmp_path):
    path = tmp_path / "transcript.jsonl"
    secret = "sk-" + "z" * 40
    path.write_text("\n".join(json.dumps(r) for r in [
        dict(event="request", messages=[{"content": "private prompt"}]),
        dict(event="response", text="", attempt=1, tool_calls=[dict(name="read_file", args={"path":"a"})]),
        dict(event="tool_result", output="private result"),
        dict(event="response", text=secret, attempt=2),
        dict(event="response", text="", attempt=3)]), encoding="utf8")
    assert q.output_events(path, False)[1]["text"] == secret
    events = q.output_events(path, True)
    assert len(events) == 3 and "read_file" in events[0]["text"]
    assert secret not in str(events) and "private" not in str(events)
    assert events[-1]["text"] == "" and events[-1]["attempt"] == 3
    assert q.output_events(tmp_path / "missing", True) == []


def test_historical_trials_match_by_settings_and_leave_scores_intact(weights):
    from copy import deepcopy

    a, b = weights
    runs = []
    defs = {"task": SimpleNamespace(content_hash="rev")}

    def trial(model, context, score, *, temp=.2, gpu="GPU", speed=10):
        manifest = dict(model_sampling={model.name: dict(max_tokens=32768)}, env={"gpu":gpu},
                        mode="serial", suite_version="0.7.44")
        row = dict(model=model.name, task="task", task_hash="rev", tier=1, category="math",
                   weights=dict(**q.pin_fields(q.check_pin(model)), verified=True),
                   model_meta=dict(local=True, gpu=dict(vram_peak_mb=1024, energy_wh=1)),
                   sampling_used={"temperature": temp}, context={"loaded":context},
                   score=dict(status="scored", score=score), wall_ms=1000,
                   attempts=[dict(tokens_out=speed, total_ms=1000)])
        runs.append(dict(run_id=str(len(runs)), manifest=manifest, results=[row]))

    trial(a, 262144, 1, speed=100)
    trial(b, 196608, .75)
    assert not q.comparisons(report.collect_task_data(runs), defs, runs, [])
    trial(a, 196608, 0)
    trial(a, 196608, .5)
    trial(a, 196608, 1, temp=.9)
    trial(b, 196608, 0, gpu="other")
    trial(a, None, 1)
    original = deepcopy(runs)
    data = report.collect_task_data(runs)
    before = deepcopy(data)
    views = []
    pair, = q.comparisons(data, defs, runs, ["task"], views=views)
    assert pair["count"] == pair["front"] == 1
    assert pair["left"]["samples"] == 2 and pair["right"]["samples"] == 1
    assert pair["left"]["speed"] == 10 and pair["left"]["sigma"] == .25
    assert pair["left"]["mean"] == .25 and pair["delta"] == .5
    assert pair["changes"][0]["delta"] == .5
    task = views[0]["tasks"]["task"]
    assert task["matched"] and len(task["left"]) == 5
    assert {row["run"] for row in task["left"] if row["eligible"]} == {"2", "3"}
    assert {row["run"] for row in task["right"] if row["eligible"]} == {"1"}
    assert data == before and runs == original

    trial(b, 262144, 0)
    trial(b, 262144, .5)
    for history in (runs, list(reversed(runs))):
        pair, = q.comparisons(report.collect_task_data(history), defs, history, [])
        assert pair["count"] == 1
        assert pair["left"]["mean"] == .625
        assert pair["right"]["mean"] == .5
        assert pair["delta"] == -.125
        assert pair["left"]["samples"] == pair["right"]["samples"] == 3
        assert pair["left"]["speed"] == 55 and pair["left"]["repeated"] == 1
        assert pair["changes"][0]["delta"] == pair["delta"]
        assert q.task_effects([pair])[0]["delta"] == pair["delta"]
