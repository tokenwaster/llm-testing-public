"""Count initial chat requests in a short-lived, CPU-only vocabulary worker."""
import ctypes as ct
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import sys


_ENGINE = "llama.cpp-win-x86_64-avx2-2.89.0"
_DLL_SHA = "3bf6768bed474437be5e497dc646857e2f78377224fbbf59bec43f9758e2b030"
_CACHE_VERSION = 1


def _library():
    return Path.home() / ".lmstudio" / "extensions" / "backends" / _ENGINE / "llama.dll"


class _Params(ct.Structure):
    _fields_ = [
        ("devices", ct.c_void_p), ("tensor_buft_overrides", ct.c_void_p),
        ("n_gpu_layers", ct.c_int32), ("split_mode", ct.c_int32),
        ("load_mode", ct.c_int32), ("lazy_mode", ct.c_int32), ("main_gpu", ct.c_int32),
        ("tensor_split", ct.c_void_p), ("progress_callback", ct.c_void_p),
        ("progress_callback_user_data", ct.c_void_p), ("kv_overrides", ct.c_void_p),
        ("vocab_only", ct.c_bool), ("check_tensors", ct.c_bool), ("use_extra_bufts", ct.c_bool),
        ("no_host", ct.c_bool), ("no_alloc", ct.c_bool), ("load_mtp", ct.c_bool),
    ]


def _template(source):
    from jinja2.sandbox import ImmutableSandboxedEnvironment

    def reject(message):
        raise ValueError(message)

    env = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True,
                                       extensions=["jinja2.ext.loopcontrols"])
    env.globals.update(raise_exception=reject, strftime_now=datetime.now().strftime)
    env.filters["tojson"] = lambda obj, **kw: json.dumps(obj, **{"ensure_ascii": False, **kw})
    source = re.sub(r"{%(-?)\s*(end)?generation\s*(-?)%}",
                    lambda m: "{%" + m[1] + (" endif " if m[2] else " if true ") + m[3] + "%}", source)
    return env.from_string(source)


def _format(template, request, bos, eos, thinking):
    args = dict(messages=request["messages"], bos_token=bos, eos_token=eos,
                enable_thinking=thinking, add_generation_prompt=True)
    if request["tools"]:
        args["tools"] = request["tools"]
    text = template.render(**args)
    if not text or any(m["content"].strip() not in text for m in request["messages"]):
        raise ValueError("Template omitted the user prompt")
    if request["tools"] and any(t["function"]["name"] not in text for t in request["tools"]):
        return text, json.dumps(request["tools"], ensure_ascii=False)
    return text, ""


def _worker(payload):
    lib = _library()
    if (ct.sizeof(_Params) != 80 or _Params.vocab_only.offset != 72
            or hashlib.sha256(lib.read_bytes()).hexdigest() != _DLL_SHA):
        return {}
    with os.add_dll_directory(str(lib.parent)):
        dll = ct.CDLL(str(lib))

    def bind(name, result, *args):
        f = getattr(dll, "llama_" + name)
        f.argtypes, f.restype = args, result
        return f

    ptr, string, integer = ct.c_void_p, ct.c_char_p, ct.c_int32
    params = bind("model_default_params", _Params)()
    params.n_gpu_layers = 0
    params.vocab_only = True
    model = bind("model_load_from_file", ptr, string, _Params)(os.fsencode(payload["path"]), params)
    if not model:
        return {}
    try:
        vocab = bind("model_get_vocab", ptr, ptr)(model)
        source = bind("model_chat_template", string, ptr, string)(model, None)
        if not vocab or not source:
            return {}
        template = _template(source.decode())
        token_text = bind("vocab_get_text", string, ptr, integer)
        tokenize = bind("tokenize", integer, ptr, string, integer, ptr, integer, ct.c_bool, ct.c_bool)

        def special(name):
            token = bind("vocab_" + name, integer, ptr)(vocab)
            return token_text(vocab, token).decode() if token >= 0 else ""

        def count(text, add):
            raw = text.encode()
            n = -tokenize(vocab, raw, len(raw), None, 0, add, True)
            if not 0 < n <= len(raw) + 2:
                raise ValueError("Invalid token count")
            return n

        bos, eos = special("bos"), special("eos")
        result = {}
        for key, request in payload["requests"].items():
            try:
                text, extra = _format(template, request, bos, eos, payload["thinking"])
                n = count(text, not (bos and text.startswith(bos)))
                result[key] = [n + (count(extra, False) if extra else 0), bool(extra)]
            except Exception:
                continue
        return result
    finally:
        bind("model_free", None, ptr)(model)


def _run(path, requests, thinking):
    from .util import run_capped
    payload = dict(path=str(path), requests=requests, thinking=thinking)
    proc = run_capped([sys.executable, "-I", "-B", str(Path(__file__).resolve())], 180,
                      input_bytes=json.dumps(payload, ensure_ascii=False).encode(), output_limit=1024 * 1024)
    if proc.returncode or proc.timed_out:
        return {}
    return json.loads(proc.stdout)


def _digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False).encode()).hexdigest()


def counts(model, tasks, *, compute):
    """Cache numerical counts only. No prompt text, credentials or weights are persisted."""
    from . import config, quantization, runner
    from .util import read_json, write_json
    if not model.local or not tasks or not getattr(model, "gguf_file", None):
        return {}
    try:
        path = quantization.pinned_path(model)
        lib = _library()
        stat = path.stat()
        engine = lib.stat()
        thinking = not model.thinking_off
        fingerprint = _digest([_CACHE_VERSION, _DLL_SHA, engine.st_mtime_ns, str(path),
                               stat.st_size, stat.st_mtime_ns, thinking, datetime.now().date().isoformat()])
        cache = config.PRIVATE_DIR / "cache" / "tokens" / (fingerprint + ".json")
        saved = read_json(cache, {})
        if not isinstance(saved, dict):
            saved = {}
        keys, pending = {}, {}
        for task in tasks:
            agent = getattr(task, "tier", 1) >= 2 and model.supports_tools
            request = runner.initial_request(task, agent)
            key = _digest(request)
            keys[task.id] = key
            if not _valid(saved.get(key)):
                pending[key] = request
        if pending and compute:
            fresh = _run(path, pending, thinking)
            if isinstance(fresh, dict):
                saved.update({k: v for k, v in fresh.items() if k in pending and _valid(v)})
                try:
                    write_json(cache, saved)
                except OSError:
                    pass
        return {tid: (saved[k][0], "GGUF tokenizer" if not saved[k][1] else
                      "GGUF tokenizer + tool schema estimate")
                for tid, k in keys.items() if _valid(saved.get(k))}
    except (OSError, ValueError, TypeError, AttributeError, OverflowError):
        return {}


def _valid(value):
    return (isinstance(value, list) and len(value) == 2 and type(value[0]) is int
            and 0 < value[0] < 100_000_000 and type(value[1]) is bool)


if __name__ == "__main__":
    if sys.platform == "win32":
        ct.windll.kernel32.SetErrorMode(0x8003)
        ct.windll.kernel32.SetPriorityClass(ct.windll.kernel32.GetCurrentProcess(), 0x40)
    print(json.dumps(_worker(json.loads(sys.stdin.buffer.read()))))
