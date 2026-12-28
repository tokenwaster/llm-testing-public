"""Private, per-load llama.cpp server for the Dory2 GGUF."""
import os
from pathlib import Path
import re
import secrets
import socket
import subprocess
import tempfile
import time

import httpx

from . import config, gguf, util
from .quantization import WeightError, pinned_path

REVISION = "c7a2009584dce855eb7dece379010e89f1ceb521"
SERVER = config.ROOT / "private" / "runtimes" / "dory2" / "llama-server.exe"


def configuration_error(model):
    if model.runtime != "llama.cpp-dory2":
        return f"Unknown runtime {model.runtime!r}"
    if not (model.local and model.provider == "openai" and model.gguf_file
            and model.gguf_bytes and model.quantization and not model.key_env):
        return "Dory2 requires a pinned local OpenAI-compatible GGUF without API credentials"


def _check(model):
    error = configuration_error(model)
    if error:
        raise WeightError(error)
    path = pinned_path(model)
    if gguf.read_meta(path).get("general.architecture") != "dory2":
        raise WeightError("Expected a Dory2 GGUF")
    if not SERVER.is_file():
        raise WeightError("Missing private/runtimes/dory2/llama-server.exe")
    return path


def availability(model):
    try:
        _check(model)
    except (OSError, WeightError) as exc:
        return {"status": "unavailable", "ok": False, "detail": str(exc)}
    return {"status": "downloaded", "ok": True,
            "detail": "Standalone llama.cpp · Dory2 · 2 loops · loads on demand"}


class Server:
    def __init__(self):
        self.proc = self.log = None
        self.evidence = {}

    def close(self):
        if self.proc:
            util.terminate_tree(self.proc)
            try:
                self.proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=5)
            self.proc = None
        if self.log:
            self.log.close()
            self.log = None

    def start(self, model, identifier, ctx, gpu, cancel=None):
        self.close()
        self.path = _check(model)
        self.ctx = ctx
        self.token = secrets.token_hex(32)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        self.url = f"http://127.0.0.1:{port}"
        args = [str(SERVER), "--host", "127.0.0.1", "--port", str(port),
                "--model", str(self.path), "--alias", identifier, "--parallel", "1",
                "--ctx-size", str(ctx), "-ngl", "999" if gpu == "max" else "auto",
                "--batch-size", "512", "--ubatch-size", "512", "--flash-attn", "on",
                "--cache-type-k", "f16", "--cache-type-v", "f16", "--no-context-shift",
                "--jinja", "--reasoning", "on", "--no-ui", "-lv", "4",
                "--override-kv", "dory2.num_loops=int:2,dory2.recurrent_kv_cache_mode=str:per_loop"]
        env = {k: v for k, v in os.environ.items() if k.upper() in
               {"SYSTEMROOT", "PATH", "WINDIR", "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA"}}
        env["LLAMA_API_KEY"] = self.token
        start = time.monotonic()
        try:
            self.log = tempfile.TemporaryFile()
            self.proc = subprocess.Popen(args, cwd=SERVER.parent, env=env, stdin=subprocess.DEVNULL,
                                         stdout=self.log, stderr=subprocess.STDOUT,
                                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                                         start_new_session=os.name != "nt")
            while time.monotonic() - start < 180:
                if cancel and cancel.is_set():
                    raise WeightError("Standalone load cancelled")
                if self.proc.poll() is not None:
                    self.log.seek(0)
                    tail = self.log.read().decode(errors="replace")[-700:].replace(self.token, "***")
                    raise WeightError(f"llama-server exited ({self.proc.returncode}): {tail}")
                try:
                    if httpx.get(self.url + "/health", timeout=2, trust_env=False).is_success:
                        self.log.seek(0)
                        text = self.log.read(1024 * 1024).decode(errors="replace")
                        self.log.seek(0, os.SEEK_END)
                        self.evidence = _load_evidence(text)
                        return (time.monotonic() - start) * 1000
                except httpx.HTTPError:
                    pass
                time.sleep(.25)
            raise WeightError("llama-server startup timed out")
        except OSError as exc:
            raise WeightError(f"Cannot launch llama-server: {exc}") from exc

    def verified_info(self, model, identifier, pin):
        if not self.proc or self.proc.poll() is not None or pinned_path(model) != self.path:
            raise WeightError("Standalone process or GGUF changed")
        try:
            r = httpx.get(self.url + "/props", headers={"Authorization": "Bearer " + self.token},
                          timeout=5, trust_env=False)
            r.raise_for_status()
            props = r.json()
            if (props["model_alias"] != identifier or Path(props["model_path"]).resolve() != self.path
                    or props["total_slots"] != 1 or props["default_generation_settings"]["n_ctx"] != self.ctx
                    or props["model_ftype"].casefold() != model.quantization.casefold()
                    or props["build_info"].split("-")[-1] != REVISION[:7]):
                raise WeightError("Standalone model, build or context mismatch")
        except (httpx.HTTPError, ValueError, KeyError, TypeError, OSError) as exc:
            raise WeightError("Cannot verify standalone server properties") from exc
        return {"runtime": model.runtime, "revision": REVISION, "build": props["build_info"],
                "quantization": props["model_ftype"].upper(), "weight_verified": True,
                "instance": identifier, "size_bytes": self.path.stat().st_size,
                "actual": {"context_length": self.ctx, "parallel": 1, **self.evidence,
                           "runtime": model.runtime, "revision": REVISION}}


def _load_evidence(text):
    for key, value in (("num_loops", "2"), ("recurrent_kv_cache_mode", "per_loop")):
        if not re.search(rf"validate_override: .*'dory2\.{key}' = .*\b{value}\s*$", text, re.M):
            raise WeightError(f"Cannot verify Dory2 {key} override")
    match = re.search(r"offloaded (\d+)/(\d+) layers to GPU", text)
    if not match or not 0 < int(match[1]) <= int(match[2]):
        raise WeightError("Cannot verify Dory2 GPU offload")
    return {"loops": 2, "kv_cache_mode": "per_loop",
            "flash_attention": bool(re.search(r"flash_attn\s+= enabled", text)),
            "gpu_layers": int(match[1]), "total_layers": int(match[2]),
            "placement": "full" if match[1] == match[2] else "partial"}
