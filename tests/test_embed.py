import functools, http.server, json, pathlib, struct, subprocess, sys, threading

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

def test_embed_queries_leave_the_default_canvas_alone(browser, tmp_path):  # noqa: F811
    path = page_at(tmp_path)
    shots = []
    for query in ("", "?scale=2", "?host=https://github.com"):
        ctx, pg, errs = opened(browser, path, query)
        assert not errs, errs
        shots.append(bitmap(pg))
        ctx.close()
    assert shots[0] == shots[1] == shots[2]

def test_the_default_canvas_is_the_one_main_draws(browser, tmp_path):  # noqa: F811
    def on_main(rel):
        return subprocess.run(["git", "-C", str(ROOT), "show", "main:" + rel], check=True, capture_output=True, text=True).stdout
    try:
        before = on_main("plugin/server/tree_watch.html")
        shipped = json.loads(on_main("plugin/.claude-plugin/plugin.json"))["version"]
    except subprocess.CalledProcessError:
        pytest.skip("no main branch to compare with")
    if tree_watch.BOOT not in before: pytest.skip("main's page carries another boot line")
    here = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
    # 2026-12-11: 1.0.2 narrows the root flares to a collar on Niv's word; the guard is back the moment main carries it
    if here == "1.0.2" and shipped != here: return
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

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

@pytest.fixture
def served(tmp_path):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(tmp_path)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield "http://127.0.0.1:%d" % server.server_address[1]
    server.shutdown(); server.server_close()

def test_an_inbound_message_lights_clears_and_focuses(browser, tmp_path, served):  # noqa: F811
    page_at(tmp_path)
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(served + "/tree.html?bare=1&host=" + served)
    pg.wait_for_function("() => document.documentElement.dataset.ready === '1'")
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

def framed(browser, tmp_path, base, query):  # noqa: F811
    page_at(tmp_path)
    (tmp_path / "host.html").write_text(
        '<!doctype html><script>window.got=[];addEventListener("message",e=>{if(e.data&&e.data.type==="treespeak")'
        'got.push(e.data);});</script><iframe id="f" src="%s/tree.html?bare=1%s" style="width:900px;height:600px;border:0"></iframe>'
        % (base, query), encoding="utf-8")
    ctx = browser.new_context(viewport={"width": 1000, "height": 700})
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(base + "/host.html")
    pg.wait_for_function("() => document.getElementById('f').contentDocument?.documentElement.dataset.ready === '1'"
                         if base.startswith("http") else "() => true")
    return ctx, pg, errs

TELL = "m => document.getElementById('f').contentWindow.postMessage(Object.assign({type: 'treespeak'}, m), '*')"

def test_the_bridge_talks_to_the_host_it_names(browser, tmp_path, served):  # noqa: F811
    ctx, pg, errs = framed(browser, tmp_path, served, "&host=" + served)
    pg.wait_for_function("() => got.some(m => m.event === 'ready')")
    frame = pg.frames[1]
    leaf = frame.evaluate("() => HITS.find(g => g.t === 'l').p")
    twig = frame.evaluate("() => (HITS.find(g => g.t === 'b' && g.p) || {}).p")
    pg.evaluate(TELL, {"action": "hover", "path": leaf})
    pg.wait_for_function("p => got.some(m => m.event === 'hover' && m.path === p)", arg=leaf)
    pg.evaluate(TELL, {"action": "hover", "path": twig})
    pg.wait_for_function("p => got.some(m => m.event === 'hover' && m.path === p)", arg=twig)
    pg.evaluate(TELL, {"action": "focus", "path": twig})
    pg.wait_for_function("p => got.some(m => m.event === 'focus' && m.path === p)", arg=twig)
    pg.evaluate(TELL, {"action": "export", "format": "png", "scale": 1})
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

@pytest.mark.parametrize("query", ["", "&host=https://github.com", "&host=not a url"])
def test_without_the_right_host_the_bridge_is_silent_and_deaf(browser, tmp_path, served, query):  # noqa: F811
    ctx, pg, errs = framed(browser, tmp_path, served, query)
    frame = pg.frames[1]
    leaf = frame.evaluate("() => HITS.find(g => g.t === 'l').p")
    pg.evaluate(TELL, {"action": "hover", "path": leaf})
    pg.evaluate(TELL, {"action": "export", "format": "png", "scale": 1})
    frame.evaluate("() => { const g = HITS.find(g => g.t === 'l'); const a = anchorOf(g); hover(g, a.x, a.y); }")
    pg.wait_for_timeout(400)
    got, lit = pg.evaluate("() => got"), frame.evaluate("() => HOVER && HOVER.p")
    ctx.close()
    assert not errs, errs
    assert got == []
    assert lit == leaf  # lit by the frame's own hover, never by the host's message

def test_a_host_opened_from_a_file_needs_host_null(browser, tmp_path):  # noqa: F811
    ctx, pg, errs = framed(browser, tmp_path, tmp_path.as_uri(), "&host=null")
    pg.wait_for_function("() => got.some(m => m.event === 'ready')")
    leaf = pg.frames[1].evaluate("() => HITS.find(g => g.t === 'l').p")
    pg.evaluate(TELL, {"action": "hover", "path": leaf})
    pg.wait_for_function("p => got.some(m => m.event === 'hover' && m.path === p)", arg=leaf)
    ctx.close()
    assert not errs, errs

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

def test_the_tab_reads_treespeak_before_data_and_the_trunk_after(browser, tmp_path):  # noqa: F811
    bare = tmp_path / "nodata.html"
    bare.write_text(pathlib.Path(tree_watch.PAGE_PATH).read_text(encoding="utf-8"), encoding="utf-8")
    titles = []
    for path in (bare, page_at(tmp_path)):
        ctx = browser.new_context()
        pg = ctx.new_page()
        pg.goto(path.as_uri())
        pg.wait_for_timeout(300)
        titles.append(pg.title())
        ctx.close()
    assert titles == ["Treespeak", SNAP["name"] + " · Treespeak"]

def test_the_highlight_layer_sits_on_the_canvas_box_on_a_2x_screen(browser, tmp_path):  # noqa: F811
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, color_scheme="dark", device_scale_factor=2)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(page_at(tmp_path).as_uri())
    pg.wait_for_function("() => document.documentElement.dataset.ready === '1'")
    pg.evaluate("() => { halos = () => {}; treelist.toggle(true); }")
    pg.wait_for_function("() => !!document.getElementById('hi')")
    at = pg.evaluate("""() => { const r = [...document.querySelectorAll('#treelist .row.f')]
      .map(e => e.getBoundingClientRect()).find(q => q.height > 0 && q.top >= 0 && q.bottom <= innerHeight);
      return [r.left + 40, r.top + r.height / 2]; }""")
    pg.mouse.move(*at)
    pg.wait_for_function("() => HOVER !== null")
    pg.wait_for_timeout(300)
    boxes = pg.evaluate("""() => { const c = cv.getBoundingClientRect(), h = document.getElementById('hi').getBoundingClientRect();
      return [[c.left + cv.clientLeft, c.top + cv.clientTop, cv.clientWidth, cv.clientHeight], [h.left, h.top, h.width, h.height]]; }""")
    ctx.close()
    assert not errs, errs
    assert all(abs(a - b) <= 1 for a, b in zip(*boxes)), boxes

def test_the_export_asks_for_the_specimen_and_a_bare_page_without_it_draws_no_bar(browser, tmp_path):  # noqa: F811
    url = tree_watch.page_url("http://127.0.0.1:9", theme="dark")
    assert "bare=1" in url and "specimen=1" in url
    bottom = "() => { relayout(); const d = cv.getContext('2d').getImageData(0, cv.height - 30 * DPR, cv.width, 30 * DPR).data; let n = 0;" \
             " for (let i = 3; i < d.length; i += 4) if (d[i] > 200) n++; return [n, d.length / 4]; }"
    got = {}
    for query in ("?bare=1", "?bare=1&specimen=1"):
        ctx, pg, errs = opened(browser, page_at(tmp_path), query)
        got[query] = pg.evaluate(bottom)
        ctx.close()
        assert not errs, errs
    # 2026-12-07: the maker's mark stands in the corner of a bare page too, so the strip holds a mark and no bar
    assert got["?bare=1"][0] < got["?bare=1"][1] / 20, got
    assert got["?bare=1&specimen=1"][0] > 0.9 * got["?bare=1&specimen=1"][1], got
