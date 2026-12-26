import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def test_public_modules_never_import_private_ones():
    from harness.boundary import PUBLIC_HARNESS, _verify_no_private_imports
    hits = _verify_no_private_imports(ROOT / "harness")
    assert not [h for h in hits if h.split(":")[0] in PUBLIC_HARNESS]


def test_public_and_operator_builds_default_to_different_ports():
    from harness import config

    assert config.PUBLIC_SERVE_PORT != config.OPERATOR_SERVE_PORT
    expect = (config.OPERATOR_SERVE_PORT if config.is_operator_build()
              else config.PUBLIC_SERVE_PORT)
    assert config.default_serve_port() == expect


def test_model_links_survive_without_the_private_yaml():
    from harness import report

    ls = report._model_links("gemma-4-31b", None, local=True, publisher="google")
    urls = " ".join(l["url"] for l in ls)
    assert "huggingface.co/google/gemma-4-31b" in urls
    assert "openrouter.ai" in urls

    ls = report._model_links("glm-5.2", None, local=False)
    urls = " ".join(l["url"] for l in ls)
    assert "openrouter.ai" in urls and "huggingface.co" in urls

    ls = report._model_links("claude-cli-opus-4-8", None, local=False)
    assert len(ls) == 1 and "anthropic.com" in ls[0]["url"]


def test_data_browser_resolves_archived_runs(tmp_path, monkeypatch):
    from harness import config

    live = tmp_path / "runs"
    arch = tmp_path / "archive" / "v0.4" / "runs"
    (live / "R_LIVE" / "m" / "t").mkdir(parents=True)
    (arch / "R_ARCH" / "m" / "t").mkdir(parents=True)
    monkeypatch.setattr(config, "RUNS_DIR", live)
    monkeypatch.setattr(config, "ARCHIVE_DIR", tmp_path / "archive")

    assert config.resolve_run_data("R_LIVE/m/t")[0] == live
    assert config.resolve_run_data("R_ARCH/m/t")[0] == arch
    assert config.resolve_run_data("R_NOPE/x") is None
    assert config.resolve_run_data("")[0] == live


def test_operator_build_is_detected_by_the_private_cli_module():
    from harness import config

    assert config.is_operator_build() == (ROOT / "harness" / "_control_cli.py").is_file()


def test_pip_constraints_are_discoverable_in_public_export():
    from harness.boundary import PUBLIC_FILES

    requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
    references = [line for line in requirements if line.startswith(("-c", "--constraint"))]
    assert references == ["-c constraints.txt"]
    name = references[0].split()[1]
    assert {"requirements.txt", name} <= set(PUBLIC_FILES)
    pins = {}
    for line in (ROOT / name).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        match = re.fullmatch(r"([\w.-]+)==([^\s*]+)", line)
        assert match, line
        package, version = match.groups()
        key = re.sub(r"[-_.]+", "-", package.lower())
        assert key not in pins, package
        pins[key] = version
    direct = {re.split(r"[<>=!~]", line)[0].lower() for line in requirements
              if line and not line.startswith(("#", "-"))}
    assert direct and direct <= pins.keys()
