import os
from pathlib import Path

import pytest

APP = Path(__file__).parent / "app.html"

for _parent in Path(__file__).resolve().parents:
    _pw = _parent / ".pw-browsers"
    if _pw.is_dir():
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(_pw)
        break


def _launch(p):
    try:
        return p.chromium.launch()
    except Exception:
        return p.chromium.launch(channel="chromium")


EV_MS = 15000


class _Page:
    """A hung page is closed and reopened, so one spinning evaluate fails its
    own test instead of every test after it."""

    def __init__(self, pg):
        self._pg = pg
        pg.set_default_timeout(EV_MS)

    def __getattr__(self, name):
        return getattr(self._pg, name)

    def _revive(self):
        browser = self._pg.context.browser
        viewport = self._pg.viewport_size
        try:
            self._pg.close()
        except Exception:
            pass
        self._pg = browser.new_page(viewport=viewport)
        self._pg.set_default_timeout(EV_MS)
        self._pg.goto(APP.as_uri())
        self._pg.wait_for_timeout(400)


def _ev(page, expr, arg=None):
    from playwright.sync_api import TimeoutError as _Timeout
    pg = page._pg if isinstance(page, _Page) else page
    wrapped = ("async (a) => { const f = (" + expr + "); "
               "const r = (typeof f === 'function') ? await f(a) : await f; "
               "return {v: r}; }")
    try:
        return pg.wait_for_function(wrapped, arg=arg,
                                    timeout=EV_MS).json_value().get("v")
    except _Timeout:
        if isinstance(page, _Page):
            page._revive()
        raise AssertionError(
            f"the app did not respond within {EV_MS // 1000}s: "
            f"{expr.strip()[:80]}")


@pytest.fixture(scope="module")
def page():
    assert APP.exists(), "app.html missing"
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = _launch(p)
        pg = browser.new_page()
        pg.goto(APP.as_uri())
        pg.wait_for_timeout(300)
        yield _Page(pg)
        browser.close()


def _add(page, amount, category, date, note=""):
    page.fill("#amount", str(amount))
    page.select_option("#category", category)
    page.fill("#date", date)
    if note:
        page.fill("#note", note)
    page.click("#add-expense")
    page.wait_for_timeout(150)


def _visible_rows(page):
    return [r for r in page.locator(".expense").all() if r.is_visible()]


def test_layout(page):
    for sel in ("#amount", "#category", "#date", "#add-expense", "#total",
                "#filter-category", "#filter-from", "#filter-to"):
        assert page.locator(sel).count() == 1, f"missing {sel}"


def test_invalid_amount_rejected(page):
    page.fill("#date", "2026-07-01")
    for bad in ("", "-5", "0"):
        page.fill("#amount", bad)
        page.click("#add-expense")
        page.wait_for_timeout(100)
    assert len(_visible_rows(page)) == 0, "invalid amounts created expenses"
    err = page.locator("#form-error").text_content() or ""
    assert err.strip(), "#form-error empty after invalid submission"


def test_valid_expenses_added(page):
    _add(page, "20.00", "groceries", "2026-07-01")
    _add(page, "34.50", "transport", "2026-07-05")
    _add(page, "20.00", "groceries", "2026-07-09")
    assert len(_visible_rows(page)) == 3
    err = (page.locator("#form-error").text_content() or "").strip()
    assert not err, "#form-error not cleared after valid submission"


def test_total_and_category_summary(page):
    assert "74.50" in page.locator("#total").text_content()
    groc = page.locator('.cat-total[data-cat="groceries"]').text_content()
    assert "40" in groc, f"groceries summary reads {groc!r} (expected 40.00)"


def test_category_filter(page):
    page.select_option("#filter-category", "groceries")
    page.wait_for_timeout(150)
    assert len(_visible_rows(page)) == 2
    assert "40.00" in page.locator("#total").text_content(), \
        "total must reflect only visible expenses"


def test_combined_filters(page):
    page.fill("#filter-from", "2026-07-08")
    page.wait_for_timeout(150)
    rows = _visible_rows(page)
    assert len(rows) == 1, "category+date filters must combine"
    assert "20.00" in page.locator("#total").text_content()


def test_filters_reset(page):
    page.select_option("#filter-category", "all")
    page.fill("#filter-from", "")
    page.wait_for_timeout(150)
    assert len(_visible_rows(page)) == 3
    assert "74.50" in page.locator("#total").text_content()


def test_persistence_across_reload(page):
    page.reload()
    page.wait_for_timeout(400)
    assert len(_visible_rows(page)) == 3, "expenses lost on reload"
    assert "74.50" in page.locator("#total").text_content()


def test_delete_and_persist(page):
    before = len(_visible_rows(page))
    page.locator(".expense .exp-del").first.click()
    page.wait_for_timeout(150)
    assert len(_visible_rows(page)) == before - 1
    page.reload()
    page.wait_for_timeout(400)
    assert len(_visible_rows(page)) == before - 1, "deleted expense returned"



def test_no_dead_buttons(page):
    page.reload()
    page.wait_for_timeout(500)
    dead = _ev(page, """() => {
        const sig = () => document.body.innerHTML + '|' +
            JSON.stringify(Object.entries(localStorage)) + '|' +
            [...document.querySelectorAll('input,textarea,select')]
                .map(i => i.value).join('\u0001');
        // validation no-ops aren't dead UI: give every text input a
        // plausible value first so add/submit buttons have something to do
        for (const i of document.querySelectorAll(
                'input[type=text], input:not([type]), input[type=number]')) {
            i.value = i.type === 'number' ? '42' : 'test item';
            i.dispatchEvent(new Event('input', {bubbles: true}));
        }
        // A clear-filter action needs an active filter, just as submit needs
        // valid input. Clearing an already-clear filter is a legitimate no-op.
        for (const id of ['filter-from', 'filter-to']) {
            const input = document.getElementById(id);
            if (input) {
                input.value = '2026-01-01';
                input.dispatchEvent(new Event('input', {bubbles: true}));
                input.dispatchEvent(new Event('change', {bubbles: true}));
            }
        }
        const out = [];
        for (const b of document.querySelectorAll('button')) {
            if (b.disabled || b.offsetParent === null) continue;
            const before = sig();
            b.click();
            if (sig() === before)
                out.push((b.id || b.textContent.trim()).slice(0, 30));
        }
        return out;
    }""")
    assert not dead, f"dead buttons (click changes nothing): {dead}"
