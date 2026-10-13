from harness import config, report


def _setup(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "REPORTS_DIR", tmp_path / "reports")
    monkeypatch.setattr(config, "RUNS_DIR", tmp_path / "runs")
    config.REPORTS_DIR.mkdir()
    state = {"inputs": "score=0.8", "renders": []}
    monkeypatch.setattr(report, "_render_fingerprint",
                        lambda _runs: state["inputs"])
    return state


def _renderer(state, change_mid_render=None):
    @report._one_render_at_a_time
    def render(runs_dir=None, out_dir=None, dataset_label="",
               dataset_key="live", tasks_dir=None, public_nav=False):
        seen = state["inputs"]
        if change_mid_render and not state["renders"]:
            state["inputs"] = change_mid_render
        (config.REPORTS_DIR / "index.html").write_text(seen, encoding="utf-8")
        state["renders"].append(seen)
        return config.REPORTS_DIR
    return render


def test_unchanged_inputs_skip_the_render(tmp_path, monkeypatch):
    state = _setup(tmp_path, monkeypatch)
    render = _renderer(state)
    render()
    render()
    assert state["renders"] == ["score=0.8"]


def test_save_during_render_is_rendered_next_time(tmp_path, monkeypatch):
    state = _setup(tmp_path, monkeypatch)
    render = _renderer(state, change_mid_render="score=1.0")
    render()
    render()
    assert state["renders"] == ["score=0.8", "score=1.0"]
    assert (config.REPORTS_DIR / "index.html").read_text() == "score=1.0"
