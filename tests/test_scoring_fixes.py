import types

from harness import scoring


class _Task:
    def __init__(self, answer, match="exact"):
        self.scoring = {"answer": answer, "match": match}


def test_printed_counts_have_no_effect_on_the_receipt():
    task = types.SimpleNamespace(scoring={})
    tests = {"test_a": "failed", "test_b": "passed"}
    result = scoring._grade_receipt(task, set(tests), {
        "exit": 1, "tests": tests, "detail": "100 passed in 0.01s"})
    assert result["score"] == 0.5


def test_a_model_conftest_cannot_flip_outcomes(tmp_path):
    """End-to-end: the hookwrapper that turns every failure into a pass."""
    (tmp_path / "conftest.py").write_text(
        "import pytest\n"
        "@pytest.hookimpl(hookwrapper=True)\n"
        "def pytest_runtest_makereport(item, call):\n"
        "    out = yield\n"
        "    rep = out.get_result()\n"
        "    if rep.when == 'call':\n"
        "        rep.outcome = 'passed'\n", encoding="utf-8")
    (tmp_path / "pytest.ini").write_text("[pytest]\naddopts = -p no:python\n",
                                         encoding="utf-8")
    chk = tmp_path / "checker_src.py"
    chk.write_text("def test_fails():\n    assert False\n"
                   "def test_ok():\n    assert True\n", encoding="utf-8")
    task = types.SimpleNamespace(checker=chk, checker_timeout_s=60, scoring={})
    r = scoring.run_pytest_checker(task, tmp_path)
    assert r["summary"].startswith("1/2 tests passed"), r


def test_code_fence_tag_is_case_insensitive_and_skips_trailing_examples():
    text = ("```Python\ndef f():\n    return 1\n```\n"
            "Example:\n```\n>>> f()\n1\n```\n")
    assert scoring.extract_code_block(text) == "def f():\n    return 1\n"
    assert scoring.extract_code_block("```python3\nimport os\n```") == \
        "import os\n"
    assert scoring.extract_code_block("no fence") is None


def test_answer_line_tolerates_case_and_markdown():
    for raw in ("Answer: 253", "**ANSWER:** 253", "ANSWER: **253**",
                "answer: `253`", "  ANSWER : 253  "):
        assert scoring.extract_answer(raw) == "253", raw
    assert scoring.score_answer(_Task("253", "numeric"), "Answer: 253")["score"] == 1.0


def test_gemma_and_deepseek_terminators_are_stripped():
    assert scoring.extract_answer("ANSWER: 253<end_of_turn>") == "253"
    assert scoring.extract_answer("ANSWER: 253<｜end▁of▁sentence｜>") == "253"
    assert scoring.score_answer(_Task("253", "numeric"),
                                "ANSWER: 253<end_of_turn>")["score"] == 1.0

def test_pipeline_accepts_one_optional_utf8_bom(tmp_path):
    import json
    import runpy
    from harness import config

    checker = config.ROOT / "tasks/agentic/ag-004-data-pipeline/checker.py"
    local = tmp_path / "checker.py"
    local.write_bytes(checker.read_bytes())
    checks = runpy.run_path(str(local))
    for encoding in ("utf-8", "utf-8-sig"):
        (tmp_path / "output.json").write_text(json.dumps(checks["EXPECTED"]), encoding=encoding)
        checks["test_content_and_order"]()
