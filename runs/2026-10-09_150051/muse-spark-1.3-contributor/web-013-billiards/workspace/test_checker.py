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
        pg = browser.new_page(viewport={"width": 1000, "height": 700})
        pg.goto(APP.as_uri())
        pg.wait_for_timeout(500)
        try:
            _ev(pg, "() => window.sim && window.sim.pause && window.sim.pause()")
        except Exception:
            pass
        yield _Page(pg)
        browser.close()


def _has_api(page) -> bool:
    return _ev(page, """() => {
        const s = window.sim;
        return !!(s && typeof s.reset==='function' && typeof s.step==='function'
                  && typeof s.state==='function'
                  && typeof s.W==='number' && typeof s.H==='number'
                  && typeof s.R==='number');
    }""")


def _run(page, balls, dt, n):
    return _ev(page, 
        """({balls, dt, n}) => { window.sim.reset(balls);
            for (let i=0;i<n;i++) window.sim.step(dt); return window.sim.state(); }""",
        {"balls": balls, "dt": dt, "n": n})


def test_sim_api_present(page):
    assert _has_api(page), "no window.sim API with reset/step/state/W/H/R"


def test_ball_at_rest_stays(page):
    if not _has_api(page):
        pytest.skip("no api")
    s = _run(page, [{"x": 200, "y": 150, "vx": 0, "vy": 0}], 1 / 120, 120)
    assert abs(s[0]["x"] - 200) < 1.0 and abs(s[0]["y"] - 150) < 1.0


def test_moves_in_travel_direction(page):
    if not _has_api(page):
        pytest.skip("no api")
    s = _run(page, [{"x": 100, "y": 150, "vx": 120, "vy": 0}], 1 / 240, 20)
    assert s[0]["x"] > 104


def test_friction_brings_to_rest(page):
    if not _has_api(page):
        pytest.skip("no api")
    s = _run(page, [{"x": 150, "y": 150, "vx": 200, "vy": 60}], 1 / 120, 1800)
    assert (s[0]["vx"] ** 2 + s[0]["vy"] ** 2) ** 0.5 < 5.0


def test_friction_is_monotonic(page):
    if not _has_api(page):
        pytest.skip("no api")
    speeds = _ev(page, 
        """({dt}) => { window.sim.reset([{x:200,y:150,vx:150,vy:40}]); const o=[];
            for(let i=0;i<40;i++){window.sim.step(dt);const b=window.sim.state()[0];
            o.push(Math.hypot(b.vx,b.vy));} return o; }""", {"dt": 1 / 120})
    assert all(speeds[i + 1] <= speeds[i] + 1e-6 for i in range(len(speeds) - 1))
    assert speeds[0] - speeds[-1] > 1.0, "speed never dropped — no friction"


def test_reflects_off_right_wall(page):
    if not _has_api(page):
        pytest.skip("no api")
    W = _ev(page, "() => window.sim.W")
    s = _run(page, [{"x": W - 60, "y": 150, "vx": 300, "vy": 0}], 1 / 240, 90)
    assert s[0]["vx"] < 0


def test_reflects_off_top_wall(page):
    if not _has_api(page):
        pytest.skip("no api")
    s = _run(page, [{"x": 200, "y": 40, "vx": 0, "vy": -300}], 1 / 240, 60)
    assert s[0]["vy"] > 0


def test_stays_in_bounds(page):
    if not _has_api(page):
        pytest.skip("no api")
    W = _ev(page, "() => window.sim.W")
    H = _ev(page, "() => window.sim.H")
    s = _run(page, [{"x": 300, "y": 150, "vx": 420, "vy": 260}], 1 / 240, 240)
    b = s[0]
    if b["potted"]:
        return
    assert abs(b["x"] - 300) + abs(b["y"] - 150) > 20, "ball never moved"
    assert -1 <= b["x"] <= W + 1 and -1 <= b["y"] <= H + 1


def test_head_on_transfers_momentum(page):
    if not _has_api(page):
        pytest.skip("no api")
    s = _run(page, [{"x": 150, "y": 150, "vx": 250, "vy": 0},
                    {"x": 205, "y": 150, "vx": 0, "vy": 0}], 1 / 480, 150)
    assert s[1]["vx"] > 40 and s[0]["vx"] < 160


def test_collision_conserves_momentum(page):
    if not _has_api(page):
        pytest.skip("no api")
    s = _run(page, [{"x": 150, "y": 150, "vx": 240, "vy": 0},
                    {"x": 200, "y": 166, "vx": 0, "vy": 0}], 1 / 960, 200)
    assert s[1]["vx"] > 5, "no collision occurred"
    # Compare against the same elapsed friction without a collision. Rolling
    # resistance is required and must not be counted as collision loss.
    control = _run(page, [{"x": 150, "y": 150, "vx": 240, "vy": 0}], 1 / 960, 200)
    assert abs((s[0]["vx"] + s[1]["vx"]) - control[0]["vx"]) < 40


def test_collision_does_not_create_energy(page):
    if not _has_api(page):
        pytest.skip("no api")
    s = _ev(page, 
        """() => { const dt=1/960;
            window.sim.reset([{x:150,y:150,vx:240,vy:0},{x:200,y:166,vx:0,vy:0}]);
            const ke=v=>v.reduce((s,b)=>s+b.vx*b.vx+b.vy*b.vy,0);
            const before=ke(window.sim.state());
            for(let i=0;i<200;i++) window.sim.step(dt); const st=window.sim.state();
            return {before, after: ke(st), bvx: st[1].vx}; }""")
    assert s["bvx"] > 5 and s["after"] <= s["before"] * 1.05 + 1


def test_ball_is_potted_in_corner(page):
    if not _has_api(page):
        pytest.skip("no api")
    W = _ev(page, "() => window.sim.W")
    H = _ev(page, "() => window.sim.H")
    s = _run(page, [{"x": W - 120, "y": H - 120, "vx": 300, "vy": 300}], 1 / 240, 240)
    assert s[0]["potted"] is True


def test_deterministic(page):
    if not _has_api(page):
        pytest.skip("no api")
    setup = [{"x": 180, "y": 140, "vx": 260, "vy": 120},
             {"x": 320, "y": 175, "vx": 0, "vy": 0}]
    a = _run(page, setup, 1 / 240, 120)
    b = _run(page, setup, 1 / 240, 120)
    assert a == b
    assert abs(a[0]["x"] - 180) + abs(a[0]["y"] - 140) > 10, "nothing moved"


def _cue_viewport(page):
    import io
    from PIL import Image, ImageChops
    # Locate the rendered cue, not an assumed canvas origin. Rails may surround
    # the playfield, and the prompt does not require an unpadded canvas.
    _ev(page, "() => {sim.pause(); sim.reset([]); sim.step(0);}")
    canvas = page.locator('canvas').first
    empty = Image.open(io.BytesIO(canvas.screenshot())).convert('RGB')
    info = _ev(page, """() => {
        sim.reset([{x:sim.W*0.3,y:sim.H/2,vx:0,vy:0,cue:true}]); sim.step(0);
        const c = sim.state().find(b => b.cue);
        const cv = document.querySelector('canvas');
        const r = cv.getBoundingClientRect();
        const sx = r.width / cv.width, sy = r.height / cv.height;
        return { left:r.left, top:r.top, width:r.width, height:r.height,
                 cx: c.x, cy: c.y, sx, sy };
    }""")
    drawn = Image.open(io.BytesIO(canvas.screenshot())).convert('RGB')
    difference = ImageChops.difference(empty, drawn).convert('L').point(lambda v: 255 if v > 12 else 0)
    box = difference.getbbox()
    assert box, 'placing the cue ball made no visible change to the table'
    info['vx'] = info['left'] + (box[0] + box[2]) / 2 * info['width'] / drawn.width
    info['vy'] = info['top'] + (box[1] + box[3]) / 2 * info['height'] / drawn.height
    _ev(page, '() => sim.resume()')
    return info


def test_playable_can_shoot(page):
    if not _has_api(page):
        pytest.skip("no api")
    _ev(page, "() => window.sim.resume && window.sim.resume()")
    info = _cue_viewport(page)
    page.mouse.move(info["vx"], info["vy"])
    page.mouse.down()
    page.mouse.move(info["vx"] + 55 * info["sx"], info["vy"] + 40 * info["sy"], steps=6)
    page.mouse.up()
    _ev(page, "() => window.sim.pause && window.sim.pause()")
    moved = _ev(page, """() => {
        const before = (window.sim.state().find(b=>b.cue)||window.sim.state()[0]);
        for (let i=0;i<40;i++) window.sim.step(1/240);
        const after = (window.sim.state().find(b=>b.cue)||window.sim.state()[0]);
        return Math.hypot(after.x-before.x, after.y-before.y);
    }""")
    assert moved > 6, "dragging the cue ball did not shoot it — not playable"


def test_has_reset_control(page):
    if not _has_api(page):
        pytest.skip("no api")
    clicked = _ev(page, """() => {
        const btns = [...document.querySelectorAll('button,[role=button],a,input[type=button]')];
        const b = btns.find(e => /reset|rack|new game|break|re-?rack/i.test(e.textContent||e.value||''));
        if (!b) return false;
        // move a ball, click reset, see the layout restored
        window.sim.reset([{x:400,y:200,vx:0,vy:0,cue:true}]);
        const n0 = window.sim.state().length;
        b.click();
        return window.sim.state().length > n0;  // rack restored more balls
    }""")
    assert clicked, "no working reset/rack control found"


def test_shows_instructions(page):
    if not _has_api(page):
        pytest.skip("no api")
    txt = _ev(page, "() => (document.body.innerText || '').toLowerCase()")
    assert "drag" in txt, "on-screen instructions must tell the player to drag"
