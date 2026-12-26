from harness import runner
from harness.telemetry import GpuSampler
from harness.util import read_json, write_json

FP = dict(weights_gb=22, kv_fixed_gb=0, kv_per_tok_gb=.00004,
          gguf_bytes=22_000_000_000, arch="gemma4", quant="Q4_K_M", native_ctx=262144)


def record(root, name="run", **changes):
    rd = root / name
    write_json(rd / "run.json", dict(mode="serial", finished="done",
                                     env={"gpu": "RTX 5090, 32607 MiB, 621.47"}))
    meta = dict(local=True, unloaded_others=True, preload_ms=123,
                model_info=dict(arch="gemma4", quantization="Q4_K_M"),
                context_groups=[dict(ctx=81920, gpu="max")],
                gpu=dict(vram_peak_mb=31230, vram_avg_mb=30180, n_samples=50))
    meta.update(changes)
    write_json(rd / "model" / "model_meta.json", meta)


def history(root):
    return runner._vram_history("model", FP, "RTX 5090", 32607, root)


def test_measured_memory_changes_placement_without_changing_context(tmp_path):
    record(tmp_path)
    calibrated = dict(FP, observations=history(tmp_path))
    assert runner._bucket_offload(FP, 98304, 32607) == "max"
    assert runner._bucket_offload(calibrated, 98304, 32607) == "auto"
    assert runner._vram_estimate(calibrated, 81920, 32607)["basis"] == "same context"
    assert runner._vram_estimate(calibrated, 98304, 32607)["basis"] == "same model"
    assert runner._bucket_offload(calibrated, 4096, 32607) == "max"


def test_no_cross_model_or_ambiguous_peaks(tmp_path):
    record(tmp_path, "wrong-quant", model_info=dict(arch="gemma4", quantization="Q8_0"))
    record(tmp_path, "auto", context_groups=[dict(ctx=81920, gpu="auto")])
    record(tmp_path, "mixed", context_groups=[dict(ctx=81920, gpu="max"), dict(ctx=229376, gpu="auto")])
    record(tmp_path, "short", gpu=dict(vram_peak_mb=30000, vram_avg_mb=29000, n_samples=1))
    record(tmp_path, "spike", gpu=dict(vram_peak_mb=31961, vram_avg_mb=9412, n_samples=329))
    record(tmp_path, "changed", gguf_bytes=1000)
    record(tmp_path, "failed", warmup_error="timeout")
    record(tmp_path, "active")
    write_json(tmp_path / "active/run.json", dict(mode="serial", finished=None,
                                                   env={"gpu": "RTX 5090, 32607 MiB, 621.47"}))
    assert not history(tmp_path)
    record(tmp_path, "good")
    assert not runner._vram_history("model", FP, "other", 32607, tmp_path)
    assert not runner._vram_history("model", FP, "RTX 5090", 24000, tmp_path)
    assert len(history(tmp_path)) == 1


def test_per_group_data_replaces_legacy_and_deduplicates_repeated_cycles(tmp_path):
    record(tmp_path, "legacy")
    for trial in ("one", "two"):
        record(tmp_path, trial, timestamp="shared", parallel_predictions=1,
               context_groups=[dict(ctx=49152, gpu="max", telemetry=dict(
                   vram_peak_mb=26000, vram_avg_mb=25000, n_samples=10)),
                   dict(ctx=229376, gpu="auto")])
    points = history(tmp_path)
    assert len(points) == 1 and points[0][0] == 49152
    assert round(points[0][1] + runner._footprint_mib(FP, 49152)) == 26000


def test_sampler_splits_and_records_estimates(tmp_path):
    sampler = GpuSampler()
    sampler._samples.append((31000, 100))
    start = sampler.mark()
    assert sampler.window(start) is None
    sampler._samples.extend([(21000, 200), (23000, 300)])
    assert sampler.window(start) == dict(vram_peak_mb=23000, vram_avg_mb=22000, n_samples=2)
    path = tmp_path / "model_meta.json"
    write_json(path, {"local": True})
    runner._stamp_load_plan(path, [(49152, "max", [1])], FP, 32607)
    meta = read_json(path)
    assert meta["parallel_predictions"] == 1
    assert meta["context_groups"][0]["estimate"]["basis"] == "GGUF"
    assert meta["gguf_bytes"] == FP["gguf_bytes"]


def test_run_advice_and_planner_agree_on_largest_bucket(tmp_path, monkeypatch):
    from types import SimpleNamespace
    record(tmp_path)
    fp = dict(FP, observations=history(tmp_path))
    monkeypatch.setattr(runner, "_gpu_vram_mb", lambda: 32607)
    monkeypatch.setattr(runner, "_load_footprint", lambda *args: fp)
    model = SimpleNamespace(context_length=0, max_tokens=32768)
    task = SimpleNamespace(id="long", prompt="x")
    fit = dict(max_context=262144, tasks={"long": {"need": 90000}})
    budget, estimate = runner.gpu_budget(model, dict(largest_need=90000, max_context=262144))
    ctx, placement, _ = runner.load_plan(model, [task], fp, 32607, fit)[0]
    assert ctx == estimate["ctx"] == 98304
    assert placement == estimate["offload"] == "auto"
    assert budget == (32607 - estimate["reserve_mib"]) * 1024**2
