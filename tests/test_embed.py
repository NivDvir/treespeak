import json, pathlib, struct, subprocess, sys

import pytest
import tree_watch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.test_workbench import browser  # noqa: F401

SNAP = json.loads((ROOT / "lab" / "corpus" / "requests.json").read_text(encoding="utf-8"))
CHROME = ["header", "#crumb", "#stamp", "#legendnote", "#madeof", "#treestats", "#zoomctl", "#treelist-toggle"]
CLEAR = "rgba(0, 0, 0, 0)"

def page_at(tmp_path, name="tree"):
    path = tmp_path / (name + ".html")
    path.write_text(tree_watch.static_page(SNAP), encoding="utf-8")
    return path

def opened(browser, path, query="", w=1280, h=900, init=None):  # noqa: F811
    ctx = browser.new_context(viewport={"width": w, "height": h}, color_scheme="dark", accept_downloads=True)
    if init: ctx.add_init_script(init)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(path.as_uri() + query)
    pg.wait_for_function("() => document.documentElement.dataset.ready === '1'")
    pg.evaluate("() => { halos = () => {}; }")  # halos read the wall clock (2026-09-12)
    return ctx, pg, errs

def bitmap(pg):
    pg.evaluate("() => relayout()")
    return pg.evaluate("() => cv.toDataURL()")

def png_size(data):
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    return list(struct.unpack(">II", data[16:24]))

def test_bare_hides_the_chrome_and_clears_the_background(browser, tmp_path):  # noqa: F811
    ctx, pg, errs = opened(browser, page_at(tmp_path), "?bare=1", init="localStorage.setItem('treespeak.treelist','1')")
    shown = pg.evaluate("sels => sels.filter(s => document.querySelector(s).getClientRects().length > 0)", CHROME)
    mounted = pg.evaluate("() => !!document.getElementById('treelist')")
    backs = pg.evaluate("() => [document.documentElement, document.body, cv].map(e => getComputedStyle(e).backgroundColor)")
    ctx.close()
    assert not errs, errs
    assert shown == []
    assert not mounted
    assert backs == [CLEAR] * 3

def test_the_file_list_still_mounts_from_storage_without_bare(browser, tmp_path):  # noqa: F811
    ctx, pg, errs = opened(browser, page_at(tmp_path), init="localStorage.setItem('treespeak.treelist','1')")
    mounted = pg.evaluate("() => !!document.getElementById('treelist')")
    ctx.close()
    assert not errs and mounted

def test_the_default_canvas_is_the_one_main_draws(browser, tmp_path):  # noqa: F811
    try:
        before = subprocess.run(["git", "-C", str(ROOT), "show", "main:plugin/server/tree_watch.html"],
                                check=True, capture_output=True, text=True).stdout
    except subprocess.CalledProcessError:
        pytest.skip("no main branch to compare with")
    if tree_watch.BOOT not in before: pytest.skip("main's page carries another boot line")
    old = tmp_path / "main.html"
    old.write_text(before.replace(tree_watch.BOOT, "const SNAP=" + json.dumps(SNAP, separators=(",", ":")).replace("<", "\\u003c")
                                  + ";receive(SNAP);"), encoding="utf-8")
    shots = []
    for path in (old, page_at(tmp_path)):
        ctx = browser.new_context(viewport={"width": 1280, "height": 900}, color_scheme="dark")
        pg = ctx.new_page()
        pg.goto(path.as_uri())
        pg.wait_for_timeout(400)
        pg.evaluate("() => { halos = () => {}; }")
        shots.append(bitmap(pg))
        ctx.close()
    assert shots[0] == shots[1]

def test_theme_and_focus_come_from_the_query(browser, tmp_path):  # noqa: F811
    ctx, pg, errs = opened(browser, page_at(tmp_path), "?bare=1&theme=light&focus=src/requests")
    got = pg.evaluate("() => [document.documentElement.dataset.theme, CC.dark, FOCUS, HITS.filter(g => g.t === 'l').every(g => g.p.startsWith('src/requests/'))]")
    ctx.close()
    assert not errs, errs
    assert got == ["light", False, "src/requests", True]

def test_an_inbound_message_lights_clears_and_focuses(browser, tmp_path):  # noqa: F811
    ctx, pg, errs = opened(browser, page_at(tmp_path), "?bare=1")
    leaf = pg.evaluate("() => HITS.find(g => g.t === 'l').p")
    post = "m => window.postMessage(Object.assign({type: 'treespeak'}, m), '*')"
    pg.evaluate(post, {"action": "hover", "path": leaf})
    pg.wait_for_function("p => HOVER && HOVER.p === p", arg=leaf)
    lit = pg.evaluate("() => [tip.style.display, tip.querySelector('.name').textContent]")
    pg.evaluate(post, {"action": "clear"})
    pg.wait_for_function("() => HOVER === null")
    gone = pg.evaluate("() => tip.style.display")
    pg.evaluate(post, {"action": "focus", "path": "src/requests"})
    pg.wait_for_function("() => FOCUS === 'src/requests'")
    ctx.close()
    assert not errs, errs
    assert lit == ["block", leaf.split("/")[-1]]
    assert gone == "none"

def test_the_bridge_talks_to_a_parent_frame(browser, tmp_path):  # noqa: F811
    inner = page_at(tmp_path)
    host = tmp_path / "host.html"
    host.write_text('<!doctype html><script>window.got=[];addEventListener("message",e=>{if(e.data&&e.data.type==="treespeak")'
                    'got.push(e.data);});</script><iframe id="f" src="%s?bare=1" style="width:900px;height:600px;border:0"></iframe>'
                    % inner.as_uri(), encoding="utf-8")
    ctx = browser.new_context(viewport={"width": 1000, "height": 700})
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(host.as_uri())
    pg.wait_for_function("() => got.some(m => m.event === 'ready')")
    frame = pg.frames[1]
    leaf = frame.evaluate("() => HITS.find(g => g.t === 'l').p")
    twig = frame.evaluate("() => (HITS.find(g => g.t === 'b' && g.p) || {}).p")
    tell = "m => document.getElementById('f').contentWindow.postMessage(Object.assign({type: 'treespeak'}, m), '*')"
    pg.evaluate(tell, {"action": "hover", "path": leaf})
    pg.wait_for_function("p => got.some(m => m.event === 'hover' && m.path === p)", arg=leaf)
    pg.evaluate(tell, {"action": "hover", "path": twig})
    pg.wait_for_function("p => got.some(m => m.event === 'hover' && m.path === p)", arg=twig)
    pg.evaluate(tell, {"action": "focus", "path": twig})
    pg.wait_for_function("p => got.some(m => m.event === 'focus' && m.path === p)", arg=twig)
    pg.evaluate(tell, {"action": "export", "format": "png", "scale": 1})
    pg.wait_for_function("() => got.some(m => m.event === 'export')")
    got = pg.evaluate("() => got")
    ctx.close()
    assert not errs, errs
    ready = [m for m in got if m["event"] == "ready"]
    assert ready == [{"type": "treespeak", "event": "ready", "name": SNAP["name"], "tracked": SNAP["tracked"]}]
    hovers = [(m["path"], m["kind"]) for m in got if m["event"] == "hover"]
    assert hovers[:2] == [(leaf, "leaf"), (twig, "branch")]
    shot = [m for m in got if m["event"] == "export"][0]["dataURL"]
    assert shot.startswith("data:image/png;base64,")

def download(pg):
    with pg.expect_download() as caught:
        pg.click("#zoomctl [data-x='png']")
    return caught.value

def test_the_png_button_downloads_the_canvas(browser, tmp_path):  # noqa: F811
    ctx, pg, errs = opened(browser, page_at(tmp_path))
    got = download(pg)
    data = pathlib.Path(got.path()).read_bytes()
    size = pg.evaluate("() => [cv.width, cv.height]")
    ctx.close()
    assert not errs, errs
    assert got.suggested_filename == SNAP["name"].replace("/", "_") + ".png"
    assert png_size(data) == size

def test_a_scale_renders_larger_and_puts_the_canvas_back(browser, tmp_path):  # noqa: F811
    ctx, pg, errs = opened(browser, page_at(tmp_path), "?scale=3")
    before = pg.evaluate("() => [cv.width, cv.height, cv.toDataURL()]")
    box = pg.evaluate("() => JSON.stringify(cv.getBoundingClientRect())")
    data = pathlib.Path(download(pg).path()).read_bytes()
    after = pg.evaluate("() => [cv.width, cv.height, cv.toDataURL()]")
    box_after = pg.evaluate("() => JSON.stringify(cv.getBoundingClientRect())")
    ctx.close()
    assert not errs, errs
    assert png_size(data) == [before[0] * 3, before[1] * 3]
    assert after == before and box_after == box

@pytest.mark.parametrize("w,h", [(1280, 900), (700, 500), (412, 915)])
def test_the_png_button_leaves_the_canvas_box_where_main_puts_it(browser, tmp_path, w, h):  # noqa: F811
    path = page_at(tmp_path)
    ctx, pg, errs = opened(browser, path, w=w, h=h)
    with_button = pg.evaluate("() => JSON.stringify(cv.getBoundingClientRect())")
    pg.evaluate("() => document.querySelector('#zoomctl [data-x=\"png\"]').remove()")
    without = pg.evaluate("() => JSON.stringify(cv.getBoundingClientRect())")
    ctx.close()
    assert not errs, errs
    assert with_button == without
