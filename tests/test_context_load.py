
from harness import lmstudio
from harness.runner import (_bucket_offload, context_buckets, _ctx_bucket,
                            load_plan)

_SMALL_FP = {"weights_gb": 5.0, "kv_fixed_gb": 0.1, "kv_per_tok_gb": 4e-05}
_BIG_FP = {"weights_gb": 18.7, "kv_fixed_gb": 1.68, "kv_per_tok_gb": 8.2e-05}


def test_load_plan_coalesces_a_small_model_to_one_load():
    m = _M()
    tasks = [_T("short", 200), _T("mid", 40000), _T("long", 128000)]
    plan = load_plan(m, tasks, _SMALL_FP, 32607)
    assert len(plan) == 1
    ctx, off, g = plan[0]
    assert off == "max" and len(g) == 3


def test_load_plan_keeps_overflow_separate_on_a_big_model():
    m = _M()
    tasks = [_T("short", 200), _T("big", 180000)]
    plan = load_plan(m, tasks, _BIG_FP, 32607)
    by_off = {off: g for _c, off, g in plan}
    assert set(by_off) == {"max", "auto"}
    assert [t.id for t in by_off["max"]] == ["short"]
    assert [t.id for t in by_off["auto"]] == ["big"]


def test_load_plan_all_auto_and_uncoalesced_when_unmeasurable():
    m = _M()
    tasks = [_T("a", 200), _T("b", 120000)]
    plan = load_plan(m, tasks, None, None)
    assert all(off == "auto" for _c, off, _g in plan)

_FP = {"weights_gb": 18.7, "kv_fixed_gb": 1.68, "kv_per_tok_gb": 8.192e-05}


def test_offload_is_max_when_it_fits():
    assert _bucket_offload(_FP, 49152, 32607) == "max"


def test_offload_is_auto_when_it_overflows():
    assert _bucket_offload(_FP, 212992, 32607) == "auto"


def test_offload_defaults_to_auto_when_unmeasurable():
    assert _bucket_offload(_FP, 49152, None) == "auto"
    assert _bucket_offload(None, 49152, 32607) == "auto"


class _M:
    def __init__(self, max_tokens=32768, context_length=0):
        self.max_tokens = max_tokens
        self.context_length = context_length


class _T:
    def __init__(self, tid, prompt_tokens):
        self.id = tid
        self.prompt = "x" * (prompt_tokens * 3)



def test_short_tasks_share_one_small_bucket():
    m = _M()
    tasks = [_T(f"t{i}", 200) for i in range(10)]
    buckets = context_buckets(m, tasks)
    assert len(buckets) == 1
    ctx, group = buckets[0]
    assert len(group) == 10
    assert ctx == 49152


def test_a_long_context_task_gets_its_own_larger_bucket():
    m = _M()
    tasks = [_T("short", 200), _T("long", 128000)]
    buckets = context_buckets(m, tasks)
    assert len(buckets) == 2
    assert buckets[0][0] < buckets[1][0]
    assert buckets[0][1][0].id == "short"
    assert buckets[1][1][0].id == "long"
    assert buckets[1][0] > 160000


def test_every_task_lands_in_exactly_one_bucket():
    m = _M()
    tasks = [_T(f"t{i}", n) for i, n in enumerate([200, 300, 16000, 32000, 64000, 128000])]
    ids = [t.id for _c, g in context_buckets(m, tasks) for t in g]
    assert sorted(ids) == sorted(t.id for t in tasks)
    assert len(ids) == len(set(ids))


def test_yaml_context_cap_bounds_every_bucket():
    m = _M(context_length=65536)
    tasks = [_T("huge", 200000)]
    ctx, _g = context_buckets(m, tasks)[0]
    assert ctx == 65536


def test_bucket_rounds_up_to_16k_chunks():
    assert _ctx_bucket(1) == 16384
    assert _ctx_bucket(16384) == 16384
    assert _ctx_bucket(16385) == 32768
    assert _ctx_bucket(50000) == 65536



def test_load_model_forces_full_gpu_offload(monkeypatch):
    captured = {}

    class _Res:
        timed_out = False
        returncode = 0
        stdout = stderr = ""

    monkeypatch.setattr(lmstudio, "lms_exe", lambda: "lms.exe")
    def _fake(cmd, *a, **k):
        captured["cmd"] = cmd
        return _Res()
    monkeypatch.setattr(lmstudio, "run_capped", _fake)
    lmstudio.load_model("some/model", context_length=49152)
    cmd = captured["cmd"]
    assert cmd[cmd.index("--parallel") + 1] == "1"
    assert "--gpu" in cmd and cmd[cmd.index("--gpu") + 1] == "max"
    assert "--context-length" in cmd and cmd[cmd.index("--context-length") + 1] == "49152"


def test_auto_offload_omits_the_gpu_flag(monkeypatch):
    captured = {}

    class _Res:
        timed_out = False
        returncode = 0
        stdout = stderr = ""

    monkeypatch.setattr(lmstudio, "lms_exe", lambda: "lms.exe")

    def _fake(cmd, *a, **k):
        captured["cmd"] = cmd
        return _Res()
    monkeypatch.setattr(lmstudio, "run_capped", _fake)
    lmstudio.load_model("some/model", context_length=212992, gpu_offload="auto")
    assert captured["cmd"][captured["cmd"].index("--parallel") + 1] == "1"
    assert "--gpu" not in captured["cmd"], "auto must omit --gpu, not pass 'auto'"
    assert "--context-length" in captured["cmd"]


def test_gpu_offload_is_overridable(monkeypatch):
    captured = {}

    class _Res:
        timed_out = False
        returncode = 0
        stdout = stderr = ""

    monkeypatch.setattr(lmstudio, "lms_exe", lambda: "lms.exe")
    def _fake(cmd, *a, **k):
        captured["cmd"] = cmd
        return _Res()
    monkeypatch.setattr(lmstudio, "run_capped", _fake)
    lmstudio.load_model("some/model", gpu_offload="0.5")
    assert captured["cmd"][captured["cmd"].index("--gpu") + 1] == "0.5"

def test_gpu_budget_converts_mib_to_decimal_gb_before_reserving_ten_percent():
    fp = dict(weights_gb=30.0, kv_fixed_gb=0, kv_per_tok_gb=0)
    assert _bucket_offload(fp, 229376, 32607) == "max"
    assert _bucket_offload(dict(fp, weights_gb=31.0), 229376, 32607) == "auto"


def test_cache_layouts(tmp_path):
    from harness.gguf import _kv_components
    path = tmp_path / "model.gguf"
    path.touch()

    def estimate(arch, layers, heads, **fields):
        data = {"block_count": layers, "attention.head_count_kv": heads,
                "attention.key_length": 256, **fields}
        meta = {"general.architecture": arch, **{arch + "." + k: v for k, v in data.items()}}
        result = _kv_components(path, meta)
        return result["per_tok"], result["fixed"]

    assert estimate("qwen35moe", 40, 2, full_attention_interval=4) == (20480, 0)
    assert estimate("qwen3next", 48, 2) == (24576, 0)
    assert estimate("qwen35", 65, 4, nextn_predict_layers=1) == (65536, 0)
    assert estimate("qwen35", 4, 2, **{
        "ssm.inner_size": 4096, "ssm.state_size": 128, "ssm.group_count": 16,
        "ssm.conv_kernel": 4,
    }) == (2048, 3 * 4 * (4096 * 128 + 3 * 8192))
    assert estimate("llama", 40, 2) == (81920, 0)
    assert estimate("gemma4", 4, [8, 1, 8, 1], **{
        "attention.sliding_window": 1024, "attention.shared_kv_layers": 2,
        "attention.sliding_window_pattern": [True, False, True, False],
        "attention.key_length_swa": 128, "attention.value_length_swa": 128,
    }) == (1024, 4 * 1024**2)
    assert estimate("lfm3", 4, [0, 4, 0, 4], **{
        "attention.sliding_window": 256,
        "attention.sliding_window_pattern": [False, True, False, False],
    }) == (4096, 1024**2)


def test_gguf_resolution_uses_repo_and_rejects_ambiguous_variants(tmp_path, monkeypatch):
    from harness import gguf
    monkeypatch.setattr(gguf, "_MODELS_DIR", tmp_path)
    monkeypatch.setattr(gguf, "_file_index", None)
    for name in ("Gemma-4-26B-A4B-it", "Gemma-4-26B-A4B-it-QAT"):
        folder = tmp_path / (name + "-GGUF")
        folder.mkdir()
        (folder / (name + "-Q4_0.gguf")).touch()
    assert "QAT" in gguf.find_gguf("google/gemma-4-26b-a4b-qat").name
    assert "QAT" not in gguf.find_gguf("google/gemma-4-26b-a4b").name
    assert gguf.find_gguf("gemma-4-26b") is None
