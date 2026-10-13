
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE_DIR = ROOT / "archive"

SETTINGS_FILE = ROOT / "settings.local.json"

OPERATOR_SERVE_PORT = 8765
PUBLIC_SERVE_PORT = 9001


def is_operator_build() -> bool:
    return (ROOT / "harness" / "_control_cli.py").exists()


def default_serve_port() -> int:
    return OPERATOR_SERVE_PORT if is_operator_build() else PUBLIC_SERVE_PORT


def load_settings() -> dict:
    try:
        return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def settings_unreadable() -> bool:
    """True when the settings file EXISTS but cannot be parsed — the one
    state in which a default must not silently replace its contents."""
    if not SETTINGS_FILE.exists():
        return False
    try:
        json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        return False
    except (OSError, ValueError):
        return True


def save_setting(key: str, value) -> None:
    if settings_unreadable():
        raise RuntimeError(
            f"{SETTINGS_FILE.name} exists but cannot be parsed — refusing to "
            f"overwrite it (fix the JSON by hand, then retry)")
    s = load_settings()
    s[key] = value
    tmp = SETTINGS_FILE.with_name(f"{SETTINGS_FILE.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(s, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, SETTINGS_FILE)


def serve_port() -> int:
    p = load_settings().get("serve_port")
    try:
        return int(p) if p else default_serve_port()
    except (TypeError, ValueError):
        return default_serve_port()


def suite_version() -> str:
    try:
        return (ROOT / "SUITE_VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        return "0.0.0"


def _load_dotenv() -> None:
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv()
MODELS_DIR = ROOT / "models"
TASKS_DIR = ROOT / "tasks"
STAGING_DIR = ROOT / "tasks-staging"
RUNS_DIR = ROOT / "runs"
SCOUTS_DIR = ROOT / "scouts"
SPECIAL_DIR = ROOT / "special"

PRIVATE_DIR = ROOT / "private"
PRIVATE_TASKS_DIR = PRIVATE_DIR / "tasks"
PRIVATE_RUNS_DIR = PRIVATE_DIR / "runs"


def mirror_seed_offset() -> int:
    for raw in (os.environ.get("MIRROR_SEED_OFFSET"),
                load_settings().get("mirror_seed_offset")):
        try:
            if raw is not None and int(raw) > 0:
                return int(raw)
        except (TypeError, ValueError):
            pass
    if settings_unreadable():
        raise RuntimeError(
            f"{SETTINGS_FILE.name} is unreadable — refusing to mint a new "
            f"mirror seed offset over one that may already exist")
    import secrets
    minted = 1000 + secrets.randbelow(9_000_000)
    save_setting("mirror_seed_offset", minted)
    return minted
REPORTS_DIR = ROOT / "reports"


def resolve_run_data(rel: str):
    rel = (rel or "").strip("/")
    first = rel.split("/", 1)[0] if rel else ""
    if first in (".", "..") or ".." in rel.replace("\\", "/").split("/"):
        return None
    if not first or (RUNS_DIR / first).exists():
        return RUNS_DIR, rel
    if (SPECIAL_DIR / first).exists():
        return SPECIAL_DIR, rel
    for runs_root in sorted(ARCHIVE_DIR.glob("*/runs")):
        if (runs_root / first).exists():
            return runs_root, rel
    return None


DEFAULT_REQUEST_TIMEOUT_S = 180
DEFAULT_MAX_RETRIES = 2
DEFAULT_MAX_TOKENS = 4096
CLOUD_MAX_TOKENS = 65536
LOCAL_MAX_TOKENS = 32768
DEFAULT_TEMPERATURE = 0.2
HOUSE_SAMPLING = {"top_p": 0.95, "top_k": 20}

CATEGORY_SAMPLING_PROFILE = {
    "coding-python":         "coding",
    "one-shot-apps":         "coding",
    "agentic":               "coding",
    "reasoning":             "reasoning",
    "math":                  "reasoning",
    "long-context":          "general",
    "extraction":            "general",
    "hallucination":         "general",
    "instruction-following": "general",
    "tool-use":              "general",
}


def sampling_profile_for(category: str) -> str:
    return CATEGORY_SAMPLING_PROFILE.get(category or "", "")
DEFAULT_AGENT_MAX_TURNS = 15
CLAUDE_SPIRAL_S = 300

CHECKER_TIMEOUT_S = 60
TOOL_RUN_TIMEOUT_S = 60
TOOL_OUTPUT_LIMIT = 6000


NEW_TASKS = (
    "if-001-format-exact",
    "if-002-constraint-stack",
    "hl-001-grounded-qa",
    "hl-002-abstain-hard",
    "math-001-multistep",
    "math-002-rate-mix",
    "ext-001-fields-json",
    "ext-002-nested-normalize",
    "tool-001-select-call",
    "tool-002-select-hard",
)

def hardened_completion(counts: dict[str, int], hard_ids) -> dict:
    hard_ids = list(hard_ids)
    per = [counts.get(t, 0) for t in hard_ids]
    done = min(per) if per else 0
    partial = any(c > done for c in per)
    return {"hard_done": done,
            "hard_partial": partial,
            "hard_total": len(hard_ids),
            "hard_todo": [t for t in hard_ids
                          if counts.get(t, 0) == done] if partial else []}


ANSWER_INSTRUCTION = (
    "\n\nWhen you are finished, output your final answer on its own line, "
    "as the last line of your response, in the exact format:\nANSWER: <your answer>"
)

CODE_INSTRUCTION = (
    "\n\nRespond with a single fenced Python code block containing the complete "
    "contents of solution.py. Do not include any code outside the block."
)

HTML_INSTRUCTION = (
    "\n\nRespond with a single fenced ```html code block containing the complete "
    "contents of app.html — one fully self-contained file with all CSS and "
    "JavaScript inline. No external resources (no CDNs, fonts, or images). "
    "Do not include anything outside the code block."
)
