from types import SimpleNamespace

from harness import gguf, lmstudio, report, runner, vram
from harness.util import read_json, write_json


FP = dict(weights_gb=10, kv_fixed_gb=0, kv_per_tok_gb=.00001, arch="sample",
          gguf_bytes=10_000_000_000, quant="Q4", native_ctx=131072)


def trial(placement="full", **changes):
    actual = dict(context_length=32768, parallel=1, offload_kv_cache_to_gpu=True,
                  gpu_layers=40 if placement == "full" else 25, total_layers=40,
                  placement=placement, runtime_build="123", flash_attention=True,
                  eval_batch_size=256)
    actual.update(changes)
    group = dict(ctx=32768, gpu="max", actual=actual, background_mib=1500,
                 telemetry=dict(n_samples=10, vram_peak_mb=15000, vram_avg_mb=14900))
    meta = dict(local=True, unloaded_others=True, preload_ms=100, gguf_bytes=FP["gguf_bytes"],
                parallel_predictions=1, model_info=dict(weight_verified=True, arch="sample",
                quantization="Q4"), context_groups=[group])
    row = dict(model="m", task="t", task_hash="hash", status="ok", n_retries=0,
               weights=dict(verified=True, gguf_file="a.gguf", quantization="Q4",
                            gguf_bytes=FP["gguf_bytes"]), sampling_used={}, model_meta=meta,
               hardware=group, effective_tokens_per_sec=40 if placement == "full" else 20)
    return dict(run_id="one", results=[row], manifest=dict(finished=True, mode="serial",
                env=dict(gpu="card, 24576 MiB, driver"), model_sampling={"m": dict(max_tokens=100)}))


def calibrated(run):
    gpu, capacity, history = report._hardware_history([run])
    return vram.calibrated(SimpleNamespace(name="m"), FP, gpu, capacity, list, history.get)


def test_background_is_replaced_once_and_only_exact_evidence_verifies():
    fp = calibrated(trial())
    e = vram.estimate(fp, 32768)
    assert e["status"] == "Verified fit"
    assert e["predicted_mib"] == e["peak_mib"] == 15000
    assert e["required_mib"] == 16024
    refreshed = runner._vram_estimate(fp, 32768, 24576, 2000)
    assert refreshed["predicted_mib"] == 15500
    assert vram.estimate(fp, 65536)["status"] == "Estimated fit"
    assert vram.estimate(fp, 32768, 32000)["status"] == "Estimated fit"
    assert vram.estimate(fp, 32768, 12000)["spill_mib"] == 3000
    assert vram.required_gib(fp, 262144) is None
    assert vram.estimate(fp, 262144)["status"] == "Insufficient context"


def test_no_false_full_offload_or_parallel_evidence():
    for run in [trial("partial"), trial(parallel=2), trial(context_length=8192),
                trial(offload_kv_cache_to_gpu=False)]:
        assert not calibrated(run)["points"]
    assert vram.estimate(calibrated(trial("unknown")), 32768)["status"] == "Estimated fit"
    run = trial()
    run["manifest"]["finished"] = False
    assert not calibrated(run).get("points")


def test_sibling_borrows_only_overhead(monkeypatch):
    sibling = SimpleNamespace(name="m", local=True, weight_id="a", variant_group="group",
                              quantization="Q4", gguf_bytes=FP["gguf_bytes"])
    target = SimpleNamespace(name="other", variant_group="group", context_length=65536)
    other = dict(FP, quant="Q8", gguf_bytes=20_000_000_000, weights_gb=20)
    monkeypatch.setattr(gguf, "footprint", lambda _: FP)
    gpu, capacity, history = report._hardware_history([trial()])
    def check():
        return vram.calibrated(target, other, gpu, capacity, lambda: [sibling],
                               lambda name: history.get(name, []))
    e = vram.estimate(check(), 32768)
    assert e["basis"] == "related quant" and e["peak_mib"] is None
    assert e["predicted_mib"] == round(15000 + 10e9 / 2**20)
    assert e["status"] == "Partial offload expected"
    assert vram.required_gib(check(), 131072) is None
    other["kv_fixed_gb"] = 1
    assert not check()["points"]
    other["kv_fixed_gb"] = 0
    sibling.variant_group = "other"
    assert not check()["points"]


def test_log_evidence_must_be_new_unique_and_match_file(tmp_path, monkeypatch):
    monkeypatch.setattr(lmstudio, "SERVER_LOG_DIR", tmp_path)
    log = tmp_path / "month" / "a.log"
    log.parent.mkdir()
    log.write_text("offloaded 40/40 layers to GPU\\n")
    offsets = lmstudio.log_offsets()
    assert not lmstudio.load_evidence(offsets, tmp_path / "a.gguf")
    path = tmp_path / "a.gguf"
    text = f"load_model: loading model '{path}'\\noffloaded 20/40 layers to GPU\\n"
    with log.open("a") as f:
        f.write(text)
    assert lmstudio.load_evidence(offsets, path)["placement"] == "partial"
    assert not lmstudio.load_evidence(offsets, tmp_path / "other.gguf")
    with log.open("a") as f:
        f.write(text)
    assert not lmstudio.load_evidence(offsets, path)


def test_matching_placement_speed_only():
    assert "-50.0%" in vram.placement_speed([trial(), trial("partial")])["m"]
    for changes in [dict(runtime_build=None), dict(context_length=8192), dict(parallel=2),
                    dict(flash_attention=False), dict(eval_batch_size=128)]:
        assert not vram.placement_speed([trial(), trial("partial", **changes)])
    other = trial("partial")
    other["results"][0]["task_hash"] = "changed"
    assert not vram.placement_speed([trial(), other])


def test_task_context_and_missing_samples_do_not_invent_observations(tmp_path):
    path = tmp_path / "metrics.json"
    write_json(path, {"status": "ok"})
    m = dict(hardware=dict(actual={}, requested_ctx=65536, requested_gpu="max", telemetry=None))
    fit = dict(tasks={"t": dict(input=1, need=2, basis="test", verdict="ok")})
    runner._record_context(tmp_path, m, fit, "t", 65536)
    saved = read_json(path)
    assert saved["context"]["loaded"] is None
    assert "no task VRAM sample" in report._hardware_text(saved["hardware"])
    m["hardware"]["actual"]["context_length"] = 32768
    runner._record_context(tmp_path, m, fit, "t", 65536)
    assert read_json(path)["context"]["loaded"] == 32768


def test_gpu_guide_and_run_page_use_same_policy(monkeypatch):
    fp = calibrated(trial())
    monkeypatch.setattr(runner, "_gpu_vram_mb", lambda: 24576)
    monkeypatch.setattr(runner, "_load_footprint", lambda *a: fp)
    row = report._hardware_row("m", fp)
    assert not row["eligible"] and not row["linked"]
    ctx = dict(largest_need=30000, max_context=131072)
    _, est = runner.gpu_budget(SimpleNamespace(context_length=0), ctx)
    assert row["windows"][report.GUIDE_WINDOWS.index(32)] == est["required_mib"] / 1024
    assert row["evidence"][report.GUIDE_WINDOWS.index(32)] == est
    ctx["too_big"] = ["long"]
    assert runner.gpu_budget(SimpleNamespace(context_length=0), ctx)[1]["status"] == "Insufficient context"


def test_weight_identity_and_headroom_are_conservative():
    run = trial()
    meta = run["results"][0]["model_meta"]
    meta["weights"] = dict(gguf_file="other.gguf")
    assert not vram.observations(dict(FP, file="a.gguf"), "card", 24576,
                                 [("one", run["manifest"], meta)])
    e = vram.estimate(calibrated(trial()), 32768, 15500)
    assert e["spill_mib"] == 0 and e["ram_mib"] == 524
    assert e["offload"] == "auto"
