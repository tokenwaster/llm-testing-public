from types import SimpleNamespace

from playwright.sync_api import sync_playwright

from harness import config, report


def test_untested_matrix_cell_links_to_task_without_model_fragment():
    task = SimpleNamespace(id="sample")
    cell = report._mx_cell(None, task, {}, {}, "tasks/sample.html#m-example")
    assert cell["href"] == "tasks/sample.html"


def test_methodology_targets_exist_without_human_grading():
    html = report.build_info_page([], {}, dataset_key="0.2")
    for target in ("human", "effort", "nobias"):
        assert html.count(f'id="{target}"') == 1
    assert html.count("<h1>") == 1


def test_page_landmarks():
    for path in (config.ROOT / "harness/presentation").glob("*.html"):
        html = path.read_text(encoding="utf-8")
        if '<div class="topbar">' in html:
            assert html.count("<main") == html.count("</main>") == 1, path.name


def test_mobile_layout_and_keyboard_sort(monkeypatch):
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(config.ROOT / ".pw-browsers"))
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(offline=True)
        page.set_default_timeout(2000)
        page.set_content(f"""<!doctype html><style>{report.BASE_CSS}</style>
          <div class="seg">{'<button>Frontier tasks</button>' * 9}</div>
          <div class="table-scroll"><table class="sortable" style="width:1200px">
          <tr><th data-type="text">Model</th>
          <th data-type="num"><a href="#pricing">Cost</a></th></tr>
          <tr><td>B</td><td>1</td></tr><tr><td>A</td><td>2</td></tr>
          </table></div><div id="pricing"></div>
          <details class="det"><summary><b>{'model' * 20}</b> · <i>{'detail' * 18}</i></summary></details>
          {report._SORT_JS}""")
        for width in (390, 760, 761, 1024):
            page.set_viewport_size({"width": width, "height": 800})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.get_by_role("button", name="Model").press("Enter")
        assert page.locator("tr:nth-child(2) td").first.inner_text() == "A"
        assert page.locator("th[aria-sort]").get_attribute("aria-sort") == "ascending"
        page.get_by_role("link", name="Cost").click()
        assert page.url.endswith("#pricing")
        assert page.locator("th").first.get_attribute("aria-sort") == "ascending"
        page.get_by_role("button", name="Sort by Cost").press("Space")
        assert page.locator("th[aria-sort]").get_attribute("aria-sort") == "descending"
        browser.close()
