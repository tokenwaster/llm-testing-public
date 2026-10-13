
import json
import re
import time
from dataclasses import dataclass, field

import httpx

from . import config
from .registry import Model
from .util import now_ms


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict


@dataclass
class ChatResult:
    text: str
    total_ms: float
    ttft_ms: float | None = None
    first_text_ms: float | None = None
    tokens_in: int | None = None
    tokens_out: int | None = None
    cache_read_tokens: int | None = None
    cache_write_tokens: int | None = None
    over_cap_tokens: int | None = None
    reasoning_tokens: int | None = None
    stop_reason: str | None = None
    tool_calls: list[ToolCall] = field(default_factory=list)
    turns: int | None = None
    cost_usd: float | None = None
    served_by: str | None = None
    tool_attempts: int | None = None


class AdapterError(Exception):
    def __init__(self, message: str, kind: str = "api", retryable: bool = True,
                 reset_at: float | None = None, reset_hint: str = "",
                 retry_after: float | None = None,
                 stream: dict | None = None):
        super().__init__(message)
        self.kind = kind
        self.retryable = retryable
        self.reset_at = reset_at
        self.reset_hint = reset_hint
        self.retry_after = retry_after
        self.stream = stream


_USAGE_LIMIT_PHRASES = (
    "session limit",
    "usage limit reached",
    "reached your usage limit",
    "exceeded your usage limit",
    "usage_limit_reached",
    "5-hour limit",
    "weekly limit",
    "daily limit",
)


def _detect_usage_limit(text: str) -> tuple[bool, float | None, str]:
    if not text:
        return False, None, ""
    low = text.lower()
    if not any(p in low for p in _USAGE_LIMIT_PHRASES):
        return False, None, ""
    reset_at = None
    m = re.search(r"\|\s*(\d{9,13})", text)
    if m:
        ts = int(m.group(1))
        reset_at = ts / 1000 if ts > 1e12 else float(ts)
    hint = ""
    hm = re.search(r"reset[s]?\b[^\n]*", text, re.IGNORECASE)
    if hm:
        hint = hm.group(0).strip(" .").replace("�", "").replace("  ", " ").strip()
    return True, reset_at, hint


def _retry_after_s(headers, body: str) -> float | None:
    try:
        raw = (headers or {}).get("retry-after") or (headers or {}).get("Retry-After")
    except Exception:
        raw = None
    if raw:
        try:
            return max(0.0, float(str(raw).strip()))
        except ValueError:
            try:
                from email.utils import parsedate_to_datetime
                dt = parsedate_to_datetime(str(raw))
                return max(0.0, dt.timestamp() - time.time())
            except Exception:
                pass
    m = re.search(r'"?(?:X-RateLimit-Reset|reset)"?\s*[:=]\s*"?(\d{10,13})', body or "")
    if m:
        ts = int(m.group(1))
        ts = ts / 1000 if ts > 1e12 else float(ts)
        delta = ts - time.time()
        if 0 < delta <= 3600:
            return delta
    return None


_INFRA_PHRASES = (
    "credit balance is too low",
    "insufficient credit",
    "insufficient funds",
    "insufficient_quota",
    "quota exceeded",
    "billing",
    "payment required",
    "account is not active",
    "spending limit",
    "no credit",
)


def _is_infra_failure(text: str) -> bool:
    low = (text or "").lower()
    return any(p in low for p in _INFRA_PHRASES)


_AUTH_PHRASES = (
    "failed to authenticate",
    "oauth session expired",
    "not logged in",
    "please run /login",
    "please log in",
    "login required",
    "authentication_error",
    "invalid api key",
    "invalid_api_key",
)


def _is_auth_failure(text: str) -> bool:
    low = (text or "").lower()
    return any(p in low for p in _AUTH_PHRASES)


def _classify_http(status: int, body: str, headers=None) -> AdapterError:
    if status != 429 and status < 500 and _is_infra_failure(body):
        return AdapterError(f"HTTP {status}: {body[:300]}", kind="infra",
                            retryable=False)
    if status in (401, 403):
        return AdapterError(f"HTTP {status}: {body[:300]}", kind="auth", retryable=False)
    if status == 429:
        return AdapterError(f"HTTP {status}: {body[:300]}", kind="rate_limit",
                            retryable=True,
                            retry_after=_retry_after_s(headers, body))
    if status >= 500:
        return AdapterError(f"HTTP {status}: {body[:300]}", kind="api", retryable=True)
    low = (body or "").lower()
    if any(p in low for p in (
            "context window", "context length", "context size",
            "maximum context", "available context", "exceeds the context",
            "exceed_context_size", "too many tokens")):
        return AdapterError(f"HTTP {status}: {body[:300]}", kind="api",
                            retryable=False)
    return AdapterError(f"HTTP {status}: {body[:300]}", kind="request_rejected",
                        retryable=False)


class BaseAdapter:
    def __init__(self, model: Model):
        self.model = model
        self.task_category = ""

    def chat(self, messages: list[dict], system: str | None = None,
             tools: list[dict] | None = None, timeout_s: int = 180) -> ChatResult:
        raise NotImplementedError



class OpenAICompatAdapter(BaseAdapter):
    def _headers(self) -> dict:
        h = {"Content-Type": "application/json"}
        key = self.model.api_key
        if key:
            h["Authorization"] = f"Bearer {key}"
        return h

    def _url(self) -> str:
        base = (self.model.base_url or "https://api.openai.com/v1").rstrip("/")
        return f"{base}/chat/completions"

    def _to_openai_messages(self, messages: list[dict], system: str | None) -> list[dict]:
        out: list[dict] = []
        if system:
            out.append({"role": "system", "content": system})
        for m in messages:
            if m["role"] == "tool_results":
                for r in m["results"]:
                    out.append({"role": "tool", "tool_call_id": r["id"], "content": r["output"]})
            elif m["role"] == "assistant" and m.get("tool_calls"):
                out.append({
                    "role": "assistant",
                    "content": m.get("content") or None,
                    "tool_calls": [
                        {"id": tc["id"], "type": "function",
                         "function": {"name": tc["name"], "arguments": json.dumps(tc["args"])}}
                        for tc in m["tool_calls"]
                    ],
                })
            else:
                out.append({"role": m["role"], "content": m["content"]})
        return out

    def chat(self, messages, system=None, tools=None, timeout_s=180) -> ChatResult:
        payload: dict = {
            "model": self.model.model,
            "messages": self._to_openai_messages(messages, system),
            "max_tokens": self.model.max_tokens,
            **self.model.sampling_payload(self.task_category),
            **self.model.extra,
        }
        _require_sampling_delivery(payload, self.model)
        _lmstudio_param_names(payload, self.model)
        if self.model.thinking_off:
            payload["reasoning"] = {"enabled": False}
        if tools:
            payload["tools"] = [
                {"type": "function",
                 "function": {"name": t["name"], "description": t["description"],
                              "parameters": t["parameters"]}}
                for t in tools
            ]
        if self.model.stream and not tools:
            try:
                return self._chat_stream(payload, timeout_s)
            except AdapterError as e:
                if e.kind == "api" and "stream" in str(e).lower():
                    pass
                else:
                    raise
        return self._chat_plain(payload, timeout_s)

    def _post(self, payload: dict, timeout_s: int) -> httpx.Response:
        try:
            resp = httpx.post(self._url(), headers=self._headers(), json=payload,
                              timeout=httpx.Timeout(timeout_s, connect=15))
        except httpx.ConnectError as e:
            raise AdapterError(f"connect failed: {e}", kind="connect", retryable=True)
        except httpx.TimeoutException as e:
            raise AdapterError(f"timeout after {timeout_s}s: {e}", kind="timeout", retryable=True)
        except httpx.HTTPError as e:
            raise AdapterError(f"transport error: {type(e).__name__}: {e}",
                               kind="connect", retryable=True)
        if resp.status_code != 200:
            raise _classify_http(resp.status_code, resp.text, resp.headers)
        return resp

    def _chat_plain(self, payload: dict, timeout_s: int) -> ChatResult:
        t0 = now_ms()
        resp = self._post(payload, timeout_s)
        total = now_ms() - t0
        try:
            data = resp.json()
        except ValueError:
            raise AdapterError(f"non-JSON 200 response: {resp.text[:200]}",
                               kind="api", retryable=True)
        if data.get("error"):
            err = data["error"]
            raise AdapterError(f"in-body error: {err.get('message') or err}",
                               kind="api", retryable=True)
        if not data.get("choices"):
            raise AdapterError(f"200 response without choices: "
                               f"{str(data)[:200]}", kind="api", retryable=True)
        choice = data["choices"][0]
        msg = choice.get("message") or {}
        usage = data.get("usage") or {}
        rt = (usage.get("completion_tokens_details") or {}).get(
            "reasoning_tokens")
        rt = rt if rt is not None else usage.get("reasoning_tokens")
        tool_calls = [
            ToolCall(id=tc.get("id") or f"call_{i}",
                     name=(tc.get("function") or {}).get("name") or "",
                     args=_safe_json((tc.get("function") or {}).get("arguments")
                                     or "{}"))
            for i, tc in enumerate(msg.get("tool_calls") or [])
        ]
        result = ChatResult(
            text=msg.get("content") or "",
            total_ms=total,
            ttft_ms=None,
            tokens_in=usage.get("prompt_tokens"),
            tokens_out=usage.get("completion_tokens"),
            stop_reason=choice.get("finish_reason"),
            reasoning_tokens=rt,
            tool_calls=tool_calls,
            cost_usd=usage.get("cost"),
            served_by=data.get("provider"),
            cache_read_tokens=((usage.get("prompt_tokens_details") or {})
                               .get("cached_tokens")) or None,
        )
        _reject_degenerate(result, self.model.local)
        return result

    def _chat_stream(self, payload: dict, timeout_s: int) -> ChatResult:
        payload = {**payload, "stream": True, "stream_options": {"include_usage": True}}
        t0 = now_ms()
        ttft = None
        text_parts: list[str] = []
        tokens_in = tokens_out = reasoning_tokens = None
        cache_read = None
        reasoning_chars = 0
        stop_reason = None
        cost_usd = served_by = None
        guard = _LoopGuard()
        progress = _StreamProgress(t0)
        try:
            with httpx.stream("POST", self._url(), headers=self._headers(), json=payload,
                              timeout=httpx.Timeout(timeout_s, connect=15)) as resp:
                if resp.status_code != 200:
                    resp.read()
                    raise _classify_http(resp.status_code, resp.text, resp.headers)
                for line in resp.iter_lines():
                    if (now_ms() - t0) / 1000 > timeout_s:
                        vis = len("".join(text_parts))
                        if reasoning_chars or vis:
                            raise progress.deadline_error(
                                timeout_s, reasoning_chars, vis)
                        raise AdapterError(
                            f"exceeded the {timeout_s}s budget — nothing "
                            f"arrived at all (no answer, no reasoning)",
                            kind="timeout", retryable=True)
                    if not line.startswith("data:"):
                        continue
                    chunk = line[5:].strip()
                    if chunk == "[DONE]":
                        break
                    data = _safe_json(chunk)
                    if not data:
                        continue
                    if data.get("provider"):
                        served_by = data["provider"]
                    if data.get("error"):
                        err = data["error"]
                        raise AdapterError(
                            f"provider error mid-response: "
                            f"{err.get('message') or err}",
                            kind="api", retryable=True)
                    usage = data.get("usage")
                    if usage:
                        tokens_in = usage.get("prompt_tokens", tokens_in)
                        tokens_out = usage.get("completion_tokens", tokens_out)
                        cost_usd = usage.get("cost", cost_usd)
                        rt = (usage.get("completion_tokens_details") or {}).get(
                            "reasoning_tokens")
                        rt = rt if rt is not None else usage.get("reasoning_tokens")
                        if rt is not None:
                            reasoning_tokens = rt
                        ct = ((usage.get("prompt_tokens_details") or {})
                              .get("cached_tokens"))
                        if ct:
                            cache_read = ct
                    for choice in data.get("choices") or []:
                        delta = choice.get("delta") or {}
                        piece = delta.get("content")
                        reasoning = delta.get("reasoning_content") or delta.get("reasoning")
                        if reasoning:
                            reasoning_chars += len(reasoning)
                        progress.feed(len(piece or "") + len(reasoning or ""))
                        if (piece or reasoning) and ttft is None:
                            ttft = now_ms() - t0
                        if piece:
                            text_parts.append(piece)
                        if guard.feed((piece or "") + (reasoning or "")):
                            raise AdapterError(
                                "repetition loop — the model is repeating one "
                                "short cycle without terminating (going nowhere); "
                                "aborted before the token ceiling"
                                + guard.evidence,
                                kind="repetition_loop", retryable=False)
                        if choice.get("finish_reason"):
                            stop_reason = choice["finish_reason"]
        except httpx.ConnectError as e:
            raise AdapterError(f"connect failed: {e}", kind="connect", retryable=True)
        except httpx.TimeoutException as e:
            raise AdapterError(f"timeout after {timeout_s}s: {e}", kind="timeout", retryable=True)
        except httpx.HTTPError as e:
            raise AdapterError(f"stream broke mid-response: {type(e).__name__}: {e}",
                               kind="connect", retryable=True)
        if reasoning_tokens is None and reasoning_chars > 0:
            reasoning_tokens = round(reasoning_chars / 4)
        result = ChatResult(
            text="".join(text_parts),
            total_ms=now_ms() - t0,
            ttft_ms=ttft,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            reasoning_tokens=reasoning_tokens,
            cache_read_tokens=cache_read,
            stop_reason=stop_reason,
            cost_usd=cost_usd,
            served_by=served_by,
        )
        _reject_degenerate(result, self.model.local)
        return result


class _StreamProgress:
    """When token-bearing chunks arrived. A deadline alone cannot tell a model
    still generating from a stream that stopped delivering: an open connection
    keeps sending keep-alive lines either way."""
    STALL_S = 60.0

    def __init__(self, t0: float):
        self.t0 = t0
        self.first: float | None = None
        self.last: float | None = None
        self.max_gap = 0.0
        self.per_min: list[int] = []

    def feed(self, n_chars: int) -> None:
        if not n_chars:
            return
        now = now_ms()
        if self.last is None:
            self.first = now
        else:
            self.max_gap = max(self.max_gap, now - self.last)
        self.last = now
        m = int((now - self.t0) // 60000)
        while len(self.per_min) <= m:
            self.per_min.append(0)
        self.per_min[m] += n_chars

    def record(self) -> dict:
        now = now_ms()
        minutes = int((now - self.t0) // 60000) + 1
        per_min = self.per_min + [0] * max(0, minutes - len(self.per_min))
        silent = None if self.last is None else (now - self.last) / 1000
        gap = max(self.max_gap / 1000, silent or 0.0)
        return {
            "first_token_s": None if self.first is None
            else round((self.first - self.t0) / 1000, 1),
            "last_token_s": None if self.last is None
            else round((self.last - self.t0) / 1000, 1),
            "silent_tail_s": None if silent is None else round(silent, 1),
            "max_gap_s": round(gap, 1),
            "chars_per_min": per_min,
            "stalled": silent is not None and silent >= self.STALL_S,
        }

    def deadline_error(self, timeout_s: int, think_chars: int,
                       answer_chars: int) -> "AdapterError":
        rec = self.record()
        sizes = (f"{think_chars:,} chars of reasoning and {answer_chars:,} "
                 f"of answer")
        if rec["stalled"]:
            msg = (f"stream stalled — open at the {timeout_s}s deadline but no "
                   f"tokens for the last {rec['silent_tail_s']:.0f}s (last "
                   f"token at {rec['last_token_s']:.0f}s); {sizes}. The "
                   f"provider stopped delivering; this is not a model still "
                   f"generating")
        else:
            full = rec["chars_per_min"][:-1] or rec["chars_per_min"]
            peak = max(full) if full else 0
            recent = full[-max(1, min(5, len(full) // 3)):]
            pace = sum(recent) / len(recent) if recent else 0
            slow = (f"; throughput fell to {pace / peak:.0%} of its peak minute"
                    if peak and pace < peak * 0.25 else "")
            msg = (f"still generating at the {timeout_s}s deadline — {sizes}; "
                   f"tokens were still arriving (longest gap "
                   f"{rec['max_gap_s']:.0f}s{slow}), so the model did not "
                   f"finish inside the budget every other model was given")
        return AdapterError(msg, kind="think_timeout", retryable=False,
                            stream=rec)


class _LoopGuard:
    WINDOW = 4096
    CHECK_EVERY = 512
    MIN_REPS = 24
    MIN_SPAN = 512
    MAX_PERIOD = 160

    def __init__(self) -> None:
        self._buf = ""
        self._since = 0
        self.evidence = ""

    def feed(self, piece: str) -> bool:
        if not piece:
            return False
        self._buf = (self._buf + piece)[-self.WINDOW:]
        self._since += len(piece)
        if self._since < self.CHECK_EVERY:
            return False
        self._since = 0
        hit = self._looping(self._buf)
        if hit:
            cycle, reps = hit
            self.evidence = f"; cycle {cycle[:80]!r} x{reps}"
        return bool(hit)

    @classmethod
    def _looping(cls, tail: str) -> tuple[str, int] | None:
        n = len(tail)
        for p in range(1, cls.MAX_PERIOD + 1):
            if n < p * cls.MIN_REPS:
                break
            cycle = tail[-p:]
            reps, i = 1, n - p
            while i - p >= 0 and tail[i - p:i] == cycle:
                reps += 1
                i -= p
            if reps >= cls.MIN_REPS and p * reps >= cls.MIN_SPAN:
                return cycle, reps
        return None


def _lmstudio_param_names(payload: dict, model) -> None:
    if getattr(model, "local", False) and "repetition_penalty" in payload:
        payload["repeat_penalty"] = payload.pop("repetition_penalty")


def _require_sampling_delivery(payload: dict, model) -> None:
    from .catalog import is_openrouter
    if not is_openrouter(model):
        return
    if not any(k in payload for k in ("temperature", *model.SAMPLING_KEYS)):
        return
    prov = dict(payload.get("provider") or {})
    prov.setdefault("require_parameters", True)
    payload["provider"] = prov


def _reject_degenerate(res: "ChatResult", local: bool) -> None:
    if res.stop_reason == "error":
        raise AdapterError(
            f"provider ended the response with finish_reason=error after "
            f"{res.tokens_out or 0:,} tokens - an upstream failure, not the "
            f"model's answer", kind="api", retryable=True)
    if res.text or res.tool_calls or res.tokens_out is not None \
            or res.stop_reason is not None:
        return
    if local:
        raise AdapterError(
            "server returned an empty response — the prompt likely exceeded "
            "the loaded context window", kind="api", retryable=False)
    raise AdapterError(
        "empty response from the provider — no content, tokens, or stop reason "
        "(a transient upstream transport hiccup)", kind="transport",
        retryable=True)



class AnthropicAdapter(BaseAdapter):
    API_VERSION = "2023-06-01"

    def _headers(self) -> dict:
        key = self.model.api_key
        if not key:
            raise AdapterError(
                f"missing API key (set env var {self.model.key_env})", kind="auth", retryable=False)
        return {"Content-Type": "application/json", "x-api-key": key,
                "anthropic-version": self.API_VERSION}

    def _url(self) -> str:
        base = (self.model.base_url or "https://api.anthropic.com").rstrip("/")
        return f"{base}/v1/messages"

    def _to_anthropic_messages(self, messages: list[dict]) -> list[dict]:
        out: list[dict] = []
        for m in messages:
            if m["role"] == "tool_results":
                out.append({"role": "user", "content": [
                    {"type": "tool_result", "tool_use_id": r["id"], "content": r["output"]}
                    for r in m["results"]
                ]})
            elif m["role"] == "assistant" and m.get("tool_calls"):
                content: list[dict] = []
                if m.get("content"):
                    content.append({"type": "text", "text": m["content"]})
                content += [{"type": "tool_use", "id": tc["id"], "name": tc["name"],
                             "input": tc["args"]} for tc in m["tool_calls"]]
                out.append({"role": "assistant", "content": content})
            else:
                out.append({"role": m["role"], "content": m["content"]})
        return out

    def chat(self, messages, system=None, tools=None, timeout_s=180) -> ChatResult:
        payload: dict = {
            "model": self.model.model,
            "messages": self._to_anthropic_messages(messages),
            "max_tokens": self.model.max_tokens,
            **self.model.sampling_payload(self.task_category),
            **self.model.extra,
        }
        if system:
            payload["system"] = system
        if tools:
            payload["tools"] = [{"name": t["name"], "description": t["description"],
                                 "input_schema": t["parameters"]} for t in tools]
        if self.model.stream and not tools:
            return self._chat_stream(payload, timeout_s)
        return self._chat_plain(payload, timeout_s)

    def _chat_plain(self, payload: dict, timeout_s: int) -> ChatResult:
        t0 = now_ms()
        try:
            resp = httpx.post(self._url(), headers=self._headers(), json=payload,
                              timeout=httpx.Timeout(timeout_s, connect=15))
        except httpx.ConnectError as e:
            raise AdapterError(f"connect failed: {e}", kind="connect", retryable=True)
        except httpx.TimeoutException as e:
            raise AdapterError(f"timeout after {timeout_s}s: {e}", kind="timeout", retryable=True)
        except httpx.HTTPError as e:
            raise AdapterError(f"transport error: {type(e).__name__}: {e}",
                               kind="connect", retryable=True)
        if resp.status_code != 200:
            raise _classify_http(resp.status_code, resp.text, resp.headers)
        total = now_ms() - t0
        try:
            data = resp.json()
        except ValueError:
            raise AdapterError(f"non-JSON 200 response: {resp.text[:200]}",
                               kind="api", retryable=True)
        if not isinstance(data, dict):
            raise AdapterError(f"unexpected 200 body: {str(data)[:200]}",
                               kind="api", retryable=True)
        text_parts, tool_calls = [], []
        for block in data.get("content") or []:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "text":
                text_parts.append(block.get("text") or "")
            elif block.get("type") == "tool_use":
                tool_calls.append(ToolCall(id=block.get("id") or "",
                                           name=block.get("name") or "",
                                           args=block.get("input") or {}))
        usage = data.get("usage") or {}
        cache_read = usage.get("cache_read_input_tokens") or 0
        cache_write = usage.get("cache_creation_input_tokens") or 0
        base_in = usage.get("input_tokens")
        return ChatResult(
            text="".join(text_parts),
            total_ms=total,
            tokens_in=((base_in or 0) + cache_read + cache_write) or None,
            tokens_out=usage.get("output_tokens"),
            cache_read_tokens=cache_read or None,
            cache_write_tokens=cache_write or None,
            stop_reason=_anthropic_stop(data.get("stop_reason")),
            tool_calls=tool_calls,
        )

    def _chat_stream(self, payload: dict, timeout_s: int) -> ChatResult:
        payload = {**payload, "stream": True}
        t0 = now_ms()
        ttft = None
        text_parts: list[str] = []
        tokens_in = tokens_out = None
        cache_read = cache_write = 0
        stop_reason = None
        think_chars = 0
        guard = _LoopGuard()
        progress = _StreamProgress(t0)
        try:
            with httpx.stream("POST", self._url(), headers=self._headers(), json=payload,
                              timeout=httpx.Timeout(timeout_s, connect=15)) as resp:
                if resp.status_code != 200:
                    resp.read()
                    raise _classify_http(resp.status_code, resp.text, resp.headers)
                for line in resp.iter_lines():
                    if (now_ms() - t0) / 1000 > timeout_s:
                        vis = len("".join(text_parts))
                        if think_chars or vis:
                            raise progress.deadline_error(
                                timeout_s, think_chars, vis)
                        raise AdapterError(
                            f"exceeded the {timeout_s}s budget — nothing "
                            f"arrived at all (no answer, no reasoning)",
                            kind="timeout", retryable=True)
                    if not line.startswith("data:"):
                        continue
                    data = _safe_json(line[5:].strip())
                    if not data:
                        continue
                    etype = data.get("type")
                    if etype == "error":
                        err = data.get("error") or {}
                        raise AdapterError(
                            f"provider error mid-response: "
                            f"{err.get('message') or err}",
                            kind="api", retryable=True)
                    if etype == "message_start":
                        u0 = (data.get("message", {}).get("usage") or {})
                        cache_read = u0.get("cache_read_input_tokens") or 0
                        cache_write = u0.get("cache_creation_input_tokens") or 0
                        tokens_in = ((u0.get("input_tokens") or 0)
                                     + cache_read + cache_write) or None
                    elif etype == "content_block_delta":
                        d = data.get("delta") or {}
                        piece = d.get("text")
                        thinking = d.get("thinking")
                        if thinking:
                            think_chars += len(thinking)
                        progress.feed(len(piece or "") + len(thinking or ""))
                        if piece:
                            if ttft is None:
                                ttft = now_ms() - t0
                            text_parts.append(piece)
                        if guard.feed((piece or "") + (thinking or "")):
                            raise AdapterError(
                                "repetition loop — the model is repeating one "
                                "short cycle without terminating (going nowhere); "
                                "aborted before the token ceiling"
                                + guard.evidence,
                                kind="repetition_loop", retryable=False)
                    elif etype == "message_delta":
                        usage = data.get("usage") or {}
                        tokens_out = usage.get("output_tokens", tokens_out)
                        stop_reason = (data.get("delta") or {}).get("stop_reason", stop_reason)
        except httpx.ConnectError as e:
            raise AdapterError(f"connect failed: {e}", kind="connect", retryable=True)
        except httpx.TimeoutException as e:
            raise AdapterError(f"timeout after {timeout_s}s: {e}", kind="timeout", retryable=True)
        except httpx.HTTPError as e:
            raise AdapterError(f"stream broke mid-response: {type(e).__name__}: {e}",
                               kind="connect", retryable=True)
        result = ChatResult(
            text="".join(text_parts),
            total_ms=now_ms() - t0,
            ttft_ms=ttft,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            cache_read_tokens=cache_read or None,
            cache_write_tokens=cache_write or None,
            stop_reason=_anthropic_stop(stop_reason),
        )
        _reject_degenerate(result, False)
        return result


def _anthropic_stop(raw):
    """Anthropic says max_tokens where everyone else says length; the runner's
    runaway detection keys on the latter."""
    return "length" if raw == "max_tokens" else raw



class ClaudeCLIAdapter(BaseAdapter):

    DISALLOWED = ("Bash", "Read", "Write", "Edit", "Glob", "Grep",
                  "WebFetch", "WebSearch", "Task", "NotebookEdit")

    def chat(self, messages, system=None, tools=None, timeout_s=180) -> ChatResult:
        import shutil
        import subprocess
        import tempfile

        if tools:
            raise AdapterError("claude-cli adapter is single-turn text only "
                               "(set supports_tools: false)", kind="api", retryable=False)
        exe = shutil.which("claude")
        if not exe:
            raise AdapterError("claude CLI not found on PATH", kind="connect", retryable=False)
        prompt = "\n\n".join(m["content"] for m in messages if m["role"] == "user")
        cmd = [exe, "-p", "--output-format", "json", "--max-turns", "1",
               "--strict-mcp-config",
               "--model", self.model.model, "--tools", "",
               "--disallowedTools", ",".join(self.DISALLOWED)]
        if self.model.effort:
            cmd += ["--effort", self.model.effort]
        if system:
            cmd += ["--append-system-prompt", system]
        cmd += list(self.model.extra.get("cli_args", []))

        with tempfile.TemporaryDirectory(prefix="llmtest-sandbox-",
                                         ignore_cleanup_errors=True) as sandbox:
            t0 = now_ms()
            data = _stream_claude_cli(cmd, prompt, sandbox, timeout_s)
        return self._parse_result(data, now_ms() - t0)

    def chat_agentic(self, prompt: str, workspace, max_turns: int,
                     timeout_s: int) -> ChatResult:
        import shutil

        exe = shutil.which("claude")
        if not exe:
            raise AdapterError("claude CLI not found on PATH", kind="connect",
                               retryable=False)
        cmd = [exe, "-p", "--output-format", "json", "--strict-mcp-config",
               "--model", self.model.model,
               "--max-turns", str(max_turns),
               "--permission-mode", "acceptEdits",
               "--allowedTools", "Read,Write,Edit,Glob,Grep,Bash(python:*)",
               "--disallowedTools", "WebFetch,WebSearch,Task,NotebookEdit"]
        if self.model.effort:
            cmd += ["--effort", self.model.effort]
        t0 = now_ms()
        data = _stream_claude_cli(cmd, prompt, str(workspace), timeout_s)
        return self._parse_result(data, now_ms() - t0)

    def _parse_result(self, data: dict, total_ms: float) -> ChatResult:
        if not data or data.get("is_error"):
            detail = (data.get("result") if data else "") or ""
            if not detail and data:
                try:
                    dump = json.dumps(data)[:300]
                except (TypeError, ValueError):
                    dump = str(data)[:300]
                detail = str(data.get("subtype") or data.get("error") or dump)
            if data and data.get("subtype") == "error_max_turns":
                used = ", ".join(data.get("_tools_used") or []) or "a tool"
                detail = (f"spent its single turn on {used} instead of "
                          f"answering (error_max_turns)")
            is_limit, reset_at, reset_hint = _detect_usage_limit(str(detail))
            if is_limit:
                disp = reset_hint or (f"resets {_fmt_epoch(reset_at)}"
                                      if reset_at else "")
                raise AdapterError(
                    "Claude subscription usage limit reached"
                    + (f" — {disp}" if disp else ""),
                    kind="usage_limit", retryable=False,
                    reset_at=reset_at, reset_hint=reset_hint)
            if _is_auth_failure(str(detail)):
                raise AdapterError(
                    f"claude CLI is not authenticated — run `claude login` "
                    f"and re-run this model ({str(detail)[:200]})",
                    kind="auth", retryable=False)
            if _is_infra_failure(str(detail)):
                raise AdapterError(f"claude CLI failed: {str(detail)[:300]}",
                                   kind="infra", retryable=False)
            raise AdapterError(f"claude CLI failed: {str(detail)[:300]}",
                               kind="api", retryable=True)
        usage = data.get("usage") or {}
        cache_read = usage.get("cache_read_input_tokens") or 0
        cache_write = usage.get("cache_creation_input_tokens") or 0
        tokens_in = (usage.get("input_tokens") or 0) + cache_read + cache_write or None
        requested = getattr(getattr(self, "model", None), "model", "") or ""
        served = _resolve_served_model(data.get("modelUsage"), requested)
        text = data.get("result") or ""
        out_tok = usage.get("output_tokens")
        stop = data.get("subtype")
        over_cap = None
        cap = getattr(getattr(self, "model", None), "max_tokens", None)
        if cap and out_tok and out_tok > cap:
            keep = max(0, len(text) - (out_tok - cap) * 4)
            over_cap = out_tok
            text, out_tok, stop = text[:keep], cap, "length"
        return ChatResult(
            text=text,
            total_ms=total_ms,
            ttft_ms=None,
            first_text_ms=data.get("_first_text_ms"),
            tokens_in=tokens_in,
            tokens_out=out_tok,
            over_cap_tokens=over_cap,
            cache_read_tokens=cache_read or None,
            cache_write_tokens=cache_write or None,
            stop_reason=stop,
            turns=data.get("num_turns"),
            served_by=served,
        )



_CODEX_LIMIT_PHRASES = (
    "usage limit", "hit your limit", "reached your limit", "plan limit",
    "limit resets", "weekly limit", "5-hour limit", "daily limit",
    "usage_limit",
)

CODEX_TEXT_ONLY_DISABLED = ("browser_use", "browser_use_external",
                            "computer_use", "image_generation", "apps",
                            "multi_agent", "memories", "goals", "hooks")


def _codex_exe() -> str | None:
    import glob
    import os as _os
    import shutil
    from pathlib import Path
    env = _os.environ.get("CODEX_EXE")
    if env and Path(env).is_file():
        return env
    found = shutil.which("codex")
    if found:
        return found
    base = _os.environ.get("LOCALAPPDATA")
    if base:
        cands = glob.glob(str(Path(base) / "OpenAI" / "Codex" / "bin" / "*"
                              / "codex.exe"))
        if cands:
            return max(cands, key=lambda p: _os.path.getmtime(p))
    return None


class CodexCLIAdapter(BaseAdapter):
    """ChatGPT subscription via `codex exec --json`, the way claude-cli rides
    the Claude subscription via `claude -p`. The text-only lane runs in an
    empty read-only sandbox with the user's config ignored (it carries live
    web search, plugins and MCP servers), the shell environment stripped and
    the browser/computer-use/apps features disabled; a command that still
    executes fails the attempt, because this avenue is a text reply.

    The agentic lane uses `--approve-for-me` (workspace-write sandbox with
    codex's automatic approval reviewer). This is NOT a pinned deny-all
    sandbox: the auto-reviewer may grant escalations (network, writes outside
    the workspace). Measured on codex 2026-08: `-s workspace-write` alone or
    with approval_policy="never" blocks EVERY write headless ("read-only
    sandbox; rejected by user approval settings"), zeroing all agentic tasks
    — --approve-for-me is the only combination that works non-interactively,
    and `-s` cannot be combined with it (CLI arg conflict)."""

    agent_harness = "codex-cli"

    def _base(self, exe: str, cwd: str) -> list[str]:
        cmd = [exe, "exec", "--json", "--ephemeral", "--skip-git-repo-check",
               "--ignore-user-config", "-C", cwd, "-m", self.model.model]
        if self.model.effort:
            cmd += ["-c", f'model_reasoning_effort="{self.model.effort}"']
        cmd += list(self.model.extra.get("cli_args", []))
        return cmd

    def chat(self, messages, system=None, tools=None, timeout_s=180) -> ChatResult:
        import tempfile
        if tools:
            raise AdapterError("codex-cli adapter is single-turn text only "
                               "(set supports_tools: false)", kind="api",
                               retryable=False)
        exe = _codex_exe()
        if not exe:
            raise AdapterError("codex CLI not found (PATH, CODEX_EXE, or the "
                               "Codex app's bin/)", kind="connect",
                               retryable=False)
        prompt = "\n\n".join(m["content"] for m in messages if m["role"] == "user")
        if system:
            prompt = system + "\n\n" + prompt
        with tempfile.TemporaryDirectory(prefix="llmtest-sandbox-",
                                         ignore_cleanup_errors=True) as sandbox:
            cmd = self._base(exe, sandbox) + [
                "-s", "read-only",
                "-c", 'shell_environment_policy.inherit="none"',
                "-c", 'web_search="disabled"']
            for feat in CODEX_TEXT_ONLY_DISABLED:
                cmd += ["--disable", feat]
            cmd.append("-")
            t0 = now_ms()
            data = _stream_codex_cli(cmd, prompt, sandbox, timeout_s)
        if data.get("_commands_run"):
            raise AdapterError(
                f"codex executed {data['_commands_run']} shell command(s) in "
                "the text-only lane — the subscription avenue is a text reply, "
                "not an agent run", kind="tool_use", retryable=False)
        return self._parse_result(data, now_ms() - t0)

    def chat_agentic(self, prompt: str, workspace, max_turns: int,
                     timeout_s: int) -> ChatResult:
        exe = _codex_exe()
        if not exe:
            raise AdapterError("codex CLI not found (PATH, CODEX_EXE, or the "
                               "Codex app's bin/)", kind="connect",
                               retryable=False)
        cmd = self._base(exe, str(workspace)) + ["--approve-for-me",
                                                 "-c", 'web_search="disabled"']
        for feat in ("browser_use", "browser_use_external", "computer_use",
                     "image_generation", "apps", "multi_agent", "memories",
                     "goals", "hooks"):
            cmd += ["--disable", feat]
        cmd.append("-")
        t0 = now_ms()
        data = _stream_codex_cli(cmd, prompt, str(workspace), timeout_s)
        res = self._parse_result(data, now_ms() - t0)
        res.turns = (data.get("_commands_run") or 0) + 1
        return res

    def _parse_result(self, data: dict, total_ms: float) -> ChatResult:
        err = data.get("_error")
        if err:
            low = str(err).lower()
            if any(p in low for p in _CODEX_LIMIT_PHRASES):
                raise AdapterError(
                    f"ChatGPT subscription usage limit reached — {str(err)[:200]}",
                    kind="usage_limit", retryable=False,
                    reset_hint=str(err)[:120])
            if _is_auth_failure(str(err)):
                raise AdapterError(
                    f"codex CLI is not authenticated — sign in to the Codex "
                    f"app / `codex login` and re-run this model "
                    f"({str(err)[:200]})", kind="auth", retryable=False)
            if _is_infra_failure(str(err)):
                raise AdapterError(f"codex CLI failed: {str(err)[:300]}",
                                   kind="infra", retryable=False)
            raise AdapterError(f"codex CLI failed: {str(err)[:300]}",
                               kind="api", retryable=True)
        usage = data.get("usage") or {}
        text = "\n\n".join(data.get("_texts") or [])
        out_tok = usage.get("output_tokens")
        stop = "end_turn"
        over_cap = None
        cap = getattr(getattr(self, "model", None), "max_tokens", None)
        if cap and out_tok and out_tok > cap:
            keep = max(0, len(text) - (out_tok - cap) * 4)
            over_cap = out_tok
            text, out_tok, stop = text[:keep], cap, "length"
        return ChatResult(
            text=text,
            total_ms=total_ms,
            ttft_ms=None,
            first_text_ms=data.get("_first_text_ms"),
            tokens_in=usage.get("input_tokens"),
            tokens_out=out_tok,
            over_cap_tokens=over_cap,
            reasoning_tokens=usage.get("reasoning_output_tokens"),
            cache_read_tokens=usage.get("cached_input_tokens") or None,
            cache_write_tokens=usage.get("cache_write_input_tokens") or None,
            stop_reason=stop,
            served_by=None,
            tool_attempts=((data.get("_commands_blocked") or 0)
                           + (data.get("_commands_run") or 0)) or None,
        )


def _stream_codex_cli(cmd: list[str], prompt: str, cwd: str,
                      timeout_s: int) -> dict:
    import queue as _queue
    import subprocess
    import threading

    proc = subprocess.Popen(
        cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, cwd=cwd, text=True,
        encoding="utf-8", errors="replace", bufsize=1,
        env=_cli_env(), start_new_session=True)
    lines: _queue.Queue = _queue.Queue()

    def _pump():
        try:
            for line in proc.stdout:
                lines.put(line)
        finally:
            lines.put(None)

    threading.Thread(target=_pump, daemon=True).start()
    try:
        proc.stdin.write(prompt)
        proc.stdin.close()
    except OSError:
        pass

    t0 = now_ms()
    out: dict = {"_texts": [], "_commands_run": 0, "_commands_blocked": 0,
                 "_first_text_ms": None, "usage": None, "_error": None}
    tail: list[str] = []
    saw_turn_end = False
    try:
        while True:
            if (now_ms() - t0) / 1000 > timeout_s:
                raise AdapterError(f"codex CLI exceeded the {timeout_s}s budget",
                                   kind="timeout", retryable=True)
            try:
                line = lines.get(timeout=1.0)
            except _queue.Empty:
                continue
            if line is None:
                break
            line = line.strip()
            if not line:
                continue
            tail.append(line[:200])
            del tail[:-5]
            ev = _safe_json(line)
            if not ev:
                if "exec_command failed" in line or "blocked by policy" in line:
                    out["_commands_blocked"] += 1
                continue
            kind = ev.get("type")
            if kind == "item.completed":
                item = ev.get("item") or {}
                itype = item.get("type")
                if itype == "agent_message":
                    txt = item.get("text") or ""
                    if txt.strip() and out["_first_text_ms"] is None:
                        out["_first_text_ms"] = now_ms() - t0
                    out["_texts"].append(txt)
                elif itype == "command_execution":
                    if item.get("status") in ("failed", "declined", "rejected"):
                        out["_commands_blocked"] += 1
                    else:
                        out["_commands_run"] += 1
            elif kind == "turn.completed":
                out["usage"] = ev.get("usage") or {}
                saw_turn_end = True
            elif kind in ("turn.failed", "error"):
                e = ev.get("error") or ev.get("message") or ev
                out["_error"] = (e.get("message") if isinstance(e, dict)
                                 else str(e))
                saw_turn_end = True
    finally:
        _terminate_tree(proc)
        try:
            proc.wait(timeout=10)
        except Exception:
            pass
        try:
            proc.stdout.close()
        except Exception:
            pass
    if not saw_turn_end and not out["_error"]:
        out["_error"] = ("codex CLI produced no turn.completed event: "
                         + " | ".join(tail)[:300])
    return out


class MockAdapter(BaseAdapter):

    def chat(self, messages, system=None, tools=None, timeout_s=180) -> ChatResult:
        prompt = messages[-1].get("content", "") if messages else ""
        if "ANSWER:" in prompt:
            text = "Let me think about this.\nANSWER: 42"
        elif "solution.py" in prompt:
            text = ("Here is my solution.\n\n```python\n"
                    "def placeholder():\n    return None\n```\n")
        else:
            text = "Mock response for pipeline testing."
        return ChatResult(text=text, total_ms=5.0, ttft_ms=1.0,
                          tokens_in=len(prompt) // 4, tokens_out=len(text) // 4,
                          stop_reason="stop")


def _safe_json(text: str) -> dict:
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return {}


from .util import terminate_tree as _terminate_tree


CLI_BILLING_VARS = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN",
                    "ANTHROPIC_BASE_URL", "ANTHROPIC_MODEL",
                    "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX")


def _cli_env() -> dict:
    from .util import child_env
    return child_env()


def _stream_claude_cli(cmd: list[str], prompt: str, cwd: str,
                       timeout_s: int) -> dict:
    import json as _json
    import queue as _queue
    import subprocess
    import threading

    cmd = list(cmd)
    for i, c in enumerate(cmd):
        if c == "--output-format" and i + 1 < len(cmd):
            cmd[i + 1] = "stream-json"
            break
    if "--verbose" not in cmd:
        cmd.append("--verbose")

    proc = subprocess.Popen(
        cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, cwd=cwd, text=True,
        encoding="utf-8", errors="replace", bufsize=1,
        env=_cli_env(), start_new_session=True)

    lines: _queue.Queue = _queue.Queue()

    def _pump():
        try:
            for line in proc.stdout:
                lines.put(line)
        finally:
            lines.put(None)

    threading.Thread(target=_pump, daemon=True).start()
    try:
        proc.stdin.write(prompt)
        proc.stdin.close()
    except OSError:
        pass

    t0 = now_ms()
    saw_text = False
    first_text_ms: float | None = None
    final: dict | None = None
    tail: list[str] = []
    tools_used: list[str] = []
    think_chars = 0
    text_chars = 0
    progress = _StreamProgress(t0)

    try:
        while True:
            elapsed = (now_ms() - t0) / 1000
            if elapsed > timeout_s:
                if think_chars or text_chars:
                    raise progress.deadline_error(
                        timeout_s, think_chars, text_chars)
                raise AdapterError(
                    f"claude CLI exceeded the {timeout_s}s budget — nothing "
                    f"arrived at all (no answer, no reasoning)",
                    kind="timeout", retryable=True)
            try:
                line = lines.get(timeout=1.0)
            except _queue.Empty:
                continue
            if line is None:
                break
            line = line.strip()
            if not line:
                continue
            tail.append(line[:200])
            del tail[:-5]
            ev = _safe_json(line)
            if not ev:
                continue
            kind = ev.get("type")
            if kind == "assistant":
                content = (ev.get("message") or {}).get("content") or []
                if any((b.get("text") or "").strip()
                       for b in content if isinstance(b, dict)):
                    if not saw_text:
                        first_text_ms = now_ms() - t0
                    saw_text = True
                for b in content:
                    if not isinstance(b, dict):
                        continue
                    btype = b.get("type")
                    if btype == "tool_use":
                        tools_used.append(str(b.get("name") or "?"))
                    elif btype == "thinking":
                        think_chars += len(b.get("thinking") or "")
                        progress.feed(len(b.get("thinking") or ""))
                    elif btype == "text":
                        text_chars += len(b.get("text") or "")
                        progress.feed(len(b.get("text") or ""))
            elif kind == "result":
                final = ev
    finally:
        _terminate_tree(proc)
        try:
            proc.wait(timeout=10)
        except Exception:
            pass

    if final is None:
        raise AdapterError(
            "claude CLI produced no result event: " + " | ".join(tail)[:300],
            kind="api", retryable=True)
    final["_first_text_ms"] = first_text_ms
    final["_tools_used"] = tools_used
    return final


def _resolve_served_model(model_usage, requested: str) -> str | None:
    if not isinstance(model_usage, dict) or not model_usage:
        return None
    if len(model_usage) == 1:
        return next(iter(model_usage))
    req = (requested or "").lower()
    for name in model_usage:
        if req and req in name.lower():
            return name
    return max(model_usage.items(),
               key=lambda kv: (kv[1] or {}).get("costUSD") or 0)[0]


def _fmt_epoch(epoch: float | None) -> str:
    if not epoch:
        return ""
    from datetime import datetime
    try:
        return datetime.fromtimestamp(epoch).strftime("%a %H:%M")
    except (ValueError, OverflowError, OSError):
        return ""


ADAPTERS = {
    "openai": OpenAICompatAdapter,
    "anthropic": AnthropicAdapter,
    "claude-cli": ClaudeCLIAdapter,
    "codex-cli": CodexCLIAdapter,
    "mock": MockAdapter,
}


def make_adapter(model: Model) -> BaseAdapter:
    try:
        return ADAPTERS[model.provider](model)
    except KeyError:
        raise ValueError(f"Unknown provider '{model.provider}' for model '{model.name}'. "
                         f"Valid: {sorted(ADAPTERS)}")
