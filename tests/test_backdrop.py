import json, os, pathlib, re, subprocess, sys, time
import pytest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lab" / "backdrop"))
sys.path.insert(0, str(ROOT / "lab"))
import capture
from tests.test_workbench import browser  # noqa: F401


def absolute(rel):
    """Relative path data back to absolute points, z returning to the subpath start as SVG does."""
    toks = re.findall(r"[mlcqz]|-?(?:\d+\.?\d*|\.\d+)", rel)
    pts, cmd, i, x, y, sx, sy = [], None, 0, 0.0, 0.0, 0.0, 0.0
    while i < len(toks):
        if toks[i] in "mlcqz":
            cmd = toks[i]
            i += 1
            if cmd == "z":
                x, y = sx, sy
                pts.append(("Z", round(x, 1), round(y, 1)))
                continue
        n = {"m": 2, "l": 2, "c": 6, "q": 4}[cmd]
        v = [float(t) for t in toks[i:i + n]]
        i += n
        x, y = x + v[-2], y + v[-1]
        if cmd == "m":
            sx, sy = x, y
        pts.append((cmd.upper(), round(x, 1), round(y, 1)))
        if cmd == "m":
            cmd = "l"
    return pts


def ends(d):
    out, toks, i, start = [], re.findall(r"[MLCQZ]|-?\d+(?:\.\d+)?", d), 0, None
    while i < len(toks):
        c = toks[i]
        i += 1
        n = capture.ARITY[c]
        v = [float(t) for t in toks[i:i + n]]
        i += n
        if c == "Z":
            out.append(("Z",) + start)
            continue
        if c == "M":
            start = (round(v[-2], 1), round(v[-1], 1))
        out.append((c, round(v[-2], 1), round(v[-1], 1)))
    return out


def test_relative_path_data_lands_on_the_same_points_after_a_close():
    d = "M10.3 20.1 L30.7 20.1 L30.7 40.9 Z M50.2 60.1 Q55.5 65.5 60.1 60.1 Z M0.1 0.1 L-5.5 -0.9 L-5.4 -0.8"
    assert absolute(capture.relative(d)) == ends(d)


def scene(n=60):
    items, clips = [], {"c-1": {"d": "M0 0 L10 0 L10 10 Z", "t": "translate(5 5)rotate(30)", "rule": "nonzero"}}
    for k in range(n):
        t = "translate(%d %d)rotate(%d)" % (k * 7, k * 3, k)
        d = "M0 0 Q3.2 1.7 8 0 Q3.2 -1.7 0 0 Z"
        items.append({"tag": "path", "a": {"fill": "#5ec98a"}, "d": d, "t": t, "clip": []})
        items.append({"tag": "path", "a": {"fill": "none", "stroke": "#377550", "stroke-width": "1"}, "d": d, "t": t, "clip": []})
        items.append({"tag": "path", "a": {"fill": "#ffd43b", "fill-opacity": "0.5"}, "d": "M0 0 L8 0 L8 8 Z",
                      "t": "translate(5 5)rotate(30)", "clip": ["c-1"]})
        items.append({"tag": "path", "a": {"fill": "none", "stroke": "#888", "stroke-width": "1"},
                      "d": "M%d.5 1 L%d.5 9" % (k, k), "t": None, "clip": []})
    return {"width": 400, "height": 300, "items": items, "clips": clips}


def test_packing_keeps_every_subpath_and_the_app_rules():
    sc = scene()
    want = sum(capture.subpaths(it["d"]) for it in sc["items"])
    for budget in (10 ** 6, 4000):
        layers = capture.pack(sc, budget=budget)
        assert (len(layers) == 1) == (budget > 10 ** 5)
        assert sum(capture.painted(flat) for _, flat, _ in layers) == want
        for text, flat, _ in layers:
            assert capture.check(text) == []
            assert capture.escaped(text) <= budget
            ET.fromstring(text)
            assert re.match(r"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 300' preserveAspectRatio='xMidYMid slice'>", text)
            used = set(re.findall(r"url\(#([\w-]+)\)", text))
            assert used <= set(re.findall(r"<clipPath id='([\w-]+)'", text))


def test_layers_keep_paint_order():
    sc = scene()
    layers = capture.pack(sc, budget=4000)
    seen = [int(x or 0) for _, flat, _ in layers for x in re.findall(r"d='m(\d*)\.5 1", flat)]
    assert seen == list(range(60))


def test_a_path_too_long_for_a_layer_is_cut_not_dropped():
    d = " ".join("M%d.1 %d.2 L%d.3 %d.4 L%d.5 %d.6 Z" % (k, k % 97, k + 3, k % 89, k + 1, k % 83 + 4) for k in range(900))
    sc = {"width": 1000, "height": 200, "clips": {},
          "items": [{"tag": "path", "a": {"fill": "#928779", "fill-opacity": "0.38"}, "d": d, "t": None, "clip": []}]}
    layers = capture.pack(sc, budget=6000)
    assert len(layers) > 1 and all(capture.escaped(t) <= 6000 for t, _, _ in layers)
    assert sum(capture.painted(flat) for _, flat, _ in layers) == 900
    assert all(flat.count("<path ") == 1 for _, flat, _ in layers)


def test_the_check_refuses_what_the_app_drops():
    ok = "<svg xmlns='http://www.w3.org/2000/svg'><clipPath id='c-1'/></svg>"
    assert capture.check(ok) == []
    assert capture.check(ok.replace("c-1", "c1"))
    assert capture.check(ok.replace("</svg>", "<style>@media x{}</style></svg>"))
    assert capture.check(ok.replace("</svg>", "<path style='shape-rendering:crispEdges'/></svg>"))
    assert capture.check(ok.replace("</svg>", "<path fill='url(http://x)'/></svg>"))
    assert capture.check(ok.replace("</svg>", "<path></svg>"))


def test_a_path_object_and_a_gradient_are_recorded(browser, tmp_path):  # noqa: F811
    page = tmp_path / "blank.html"
    page.write_text("<!doctype html><title>t</title>", encoding="utf-8")
    pg = browser.new_page()
    pg.goto(page.as_uri())
    pg.add_script_tag(content=capture.SVG_CTX)
    got = pg.evaluate("""() => { const c = new SvgCtx(100, 100), p = new SvgPath();
      p.moveTo(10, 10); p.lineTo(40, 10); p.quadraticCurveTo(50, 30, 40, 50); p.closePath();
      c.translate(5, 0); c.fillStyle = '#ff0000'; c.fill(p); c.strokeStyle = '#00ff00'; c.stroke(p);
      c.save(); c.clip(p); c.fillRect(0, 0, 100, 100); c.restore();
      const g = c.createLinearGradient(0, 0, 10, 0); g.addColorStop(0, '#111111'); g.addColorStop(0.48, '#abcdef'); g.addColorStop(1, '#222222');
      c.fillStyle = g; c.fillRect(0, 0, 5, 5);
      const l = c.list(); return {items: l.items.map(i => [i.a.fill, i.a.stroke || null, i.d, i.clip.length]), clips: Object.keys(l.clips).length}; }""")
    pg.close()
    assert got["clips"] == 1
    fill, stroke, clipped, grad = got["items"]
    assert fill[0] == "#ff0000" and fill[2].startswith("M15 10 L45 10 Q55 30 45 50") and fill[2].endswith("Z")
    assert stroke[:2] == ["none", "#00ff00"] and stroke[2] == fill[2]
    assert clipped[3] == 1 and grad[3] == 0 and grad[0] == "#abcdef"


def test_lean_drops_inner_lines_and_halos_and_keeps_fills_and_text():
    item = lambda a, clip=(), tag="path": {"tag": tag, "a": a, "clip": list(clip)}
    assert capture.lean_drops(item({"fill": "none", "stroke": "#fff", "stroke-width": "0.5"}, ["c-1"]))
    assert capture.lean_drops(item({"fill": "none", "stroke": "#faf9f5", "stroke-width": "2.1"}))
    assert not capture.lean_drops(item({"fill": "#3776ab"}, ["c-1"]))
    assert not capture.lean_drops(item({"fill": "none", "stroke": "#000", "stroke-width": "0.8"}))
    assert not capture.lean_drops(item({"fill": "none"}, ["c-1"], "text"))


BACKDROP = ROOT / "lab" / "backdrop"
SCENE = BACKDROP / "scene.py"
DRAW = BACKDROP / "draw.mjs"
RUNTIMES = {"node": ["node"], "deno": ["deno", "run", "--allow-read", "--allow-write"]}
CORPUS = sorted(p.stem for p in (ROOT / "lab" / "corpus").glob("*.json") if p.stem != "index")
# 2026-11-27: node 25 (V8 14.1) and the app's engine differ from Chromium 145 (V8 14.5) in the last bit of
# Math.sin and Math.cos, which the layout amplifies; deno 2.7 (V8 14.6) matches Chromium bit for bit
REPORTED = ("node", "engine")
# 2026-12-19: GitHub's runner draws these with Chromium 161, which differs from deno 2.7.2; Chromium 145 on macOS matches
LOCAL_ONLY = REPORTED + ("deno",)
# 2026-12-19: at 1.0.2 the engine of Claude Code 2.1.353 differs from Chromium on every corpus snapshot, cold and warm
ENGINE_DIFFERS = {"django", "express", "flask", "gin", "react", "requests"}


def runtime(name):
    import shutil
    if name == "engine":
        if not shutil.which("claude"):
            pytest.skip("claude is not on the PATH")
        return None
    if not shutil.which(RUNTIMES[name][0]):
        pytest.skip("%s is not on the PATH" % RUNTIMES[name][0])
    return RUNTIMES[name]


def drawn(rt, tmp, snapshot, placement=None, tag="in"):
    src, out = tmp / (tag + ".json"), tmp / (tag + ".out.json")
    src.write_text(json.dumps({"snapshot": snapshot, "dark": True, "placement": placement}), encoding="utf-8")
    subprocess.run(runtime(rt) + [str(DRAW), str(src), str(out)], check=True, capture_output=True)
    got = json.loads(out.read_text(encoding="utf-8"))
    got.pop("ms")
    return got


def scene_py(*args, stdin=None, cwd=None):
    return subprocess.run([sys.executable, str(SCENE)] + [str(a) for a in args], input=stdin, cwd=cwd,
                          capture_output=True, text=True)


def corpus(name):
    return json.loads((ROOT / "lab" / "corpus" / (name + ".json")).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def snaps(tmp_path_factory):
    home = tmp_path_factory.mktemp("home")
    status = lambda: subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain"], capture_output=True, text=True).stdout
    before = status()
    done = subprocess.run([sys.executable, str(SCENE), "snap", str(ROOT)], capture_output=True, text=True,
                          env=dict(os.environ, HOME=str(home)))
    assert done.returncode == 0, done.stderr
    assert status() == before and not any(home.iterdir())
    out = {name: corpus(name) for name in CORPUS}
    out["this-repo"] = json.loads(done.stdout)["snapshot"]
    return out


@pytest.fixture(scope="module")
def in_engine(snaps, tmp_path_factory):
    """Every snapshot drawn cold, and warm after plus_one, inside the app's engine, one plugin test run per drawn list."""
    runtime("engine")
    import engine
    home = tmp_path_factory.mktemp("home")
    return engine.draw([{"id": n, "a": s, "b": engine.plus_one(s)} for n, s in snaps.items()], env=dict(os.environ, HOME=str(home)))


# 2026-12-19: with CI set, pytest diffs both sides of a failed == in full, and on a 14 MB draw list that never ends
def first_difference(got, want, at="draw"):
    if type(got) is not type(want):
        return "%s: %s against %s" % (at, type(got).__name__, type(want).__name__)
    if isinstance(got, dict):
        for k in sorted(set(got) | set(want), key=str):
            if k not in got or k not in want:
                return "%s.%s: only in %s" % (at, k, "the draw" if k in got else "Chromium's")
            if got[k] != want[k]:
                return first_difference(got[k], want[k], "%s.%s" % (at, k))
    if isinstance(got, list):
        for i, (a, b) in enumerate(zip(got, want)):
            if a != b:
                return first_difference(a, b, "%s[%d]" % (at, i))
        return "%s: %d items against %d" % (at, len(got), len(want))
    if isinstance(got, (str, bytes)):
        i = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
        return "%s at %d of %d and %d: %r against %r" % (at, i, len(got), len(want), got[max(0, i - 20):i + 40], want[max(0, i - 20):i + 40])
    return "%s: %s against %s" % (at, repr(got)[:60], repr(want)[:60])


def same(got, want, at="draw"):
    if got != want:
        pytest.fail(first_difference(got, want, at), pytrace=False)


def expect_equal(rt, name, got, want):
    if rt in REPORTED and got != want:
        if rt == "node" or name == "this-repo":
            pytest.xfail("%s differs from Chromium in the last bit of Math.sin/cos" % rt)
    if rt == "engine" and name in ENGINE_DIFFERS:
        assert got != want, "the engine now draws %s as Chromium does: take it off ENGINE_DIFFERS" % name
        pytest.xfail("the engine differs from Chromium in the last bit of Math.sin/cos")
    same(got, want)


# one sync playwright per process: two module fixtures each starting one fail with "Sync API inside the asyncio loop"
@pytest.fixture(scope="module")
def chromium(browser):  # noqa: F811
    return browser


def chromium_list(chromium, tmp, name, snap):
    from browser import page_file
    _, lst, _ = capture.capture(chromium, page_file(snap, tmp, name), 1600, 1000, True)
    return lst, capture.MIDDLE


def test_the_committed_module_is_what_build_makes():
    done = subprocess.run([sys.executable, str(BACKDROP / "build.py"), "--check"], capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr


def test_every_name_the_page_reaches_outside_itself_is_shadowed():
    runtime("node")
    done = subprocess.run([sys.executable, str(BACKDROP / "build.py"), "--globals"], capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr


def test_the_colour_normaliser_answers_what_chromium_canvas_answers(chromium):
    pg = chromium.new_page()
    pg.add_script_tag(content=capture.SVG_CTX)
    bad = pg.evaluate("""() => { const x = document.createElement('canvas').getContext('2d'), ins = [];
      ins.push('#3572A5', '#fff', '#000', 'rgb(0,125,156)', 'rgba(78,170,37,0.35)', 'rgba(255,255,255,.45)', 'rgba(255,255,255,.85)',
        '#abcd', '#11223344', '#112233ff', 'rgb(300,-5,20)', 'rgb(10%,50%,100%)', 'rgb(1 2 3 / 0.5)', 'RGBA(1, 2, 3, 50%)', 'transparent');
      for (let i = 0; i <= 1000; i++) ins.push('rgba(10,20,30,' + i / 1000 + ')');
      const bad = [];
      for (const s of ins) { x.fillStyle = '#123456'; x.fillStyle = s; if (SvgCtx._canvasColor(s) !== x.fillStyle) bad.push([s, SvgCtx._canvasColor(s), x.fillStyle]); }
      return bad; }""")
    pg.close()
    assert bad == []


def test_every_colour_the_page_draws_normalises_as_chromium_does(chromium, tmp_path):
    from browser import page_file
    seen = {}
    for name in ("express", "gin", "requests"):
        pg = chromium.new_page(viewport={"width": 1600, "height": 1000}, color_scheme="dark")
        pg.goto(page_file(corpus(name), tmp_path, name).as_uri() + "?bare=1")
        pg.add_script_tag(content=capture.SVG_CTX)
        seen.update(pg.evaluate("""() => { const seen = {}, x = document.createElement('canvas').getContext('2d'), o = SvgCtx._parseColor0;
          SvgCtx._parseColor0 = s => { x.fillStyle = '#123456'; x.fillStyle = s; seen[s] = [x.fillStyle, SvgCtx._canvasColor(s)]; return o(s); };
          drawBase(new SvgCtx(W, H)); return seen; }"""))
        pg.close()
    assert len(seen) > 20
    assert {s: v for s, v in seen.items() if v[0] != v[1]} == {}


@pytest.mark.parametrize("rt", [pytest.param(r, marks=pytest.mark.local_only) if r in LOCAL_ONLY else r for r in sorted(RUNTIMES) + ["engine"]])
@pytest.mark.parametrize("name", CORPUS + ["this-repo"])
def test_a_cold_draw_without_a_browser_is_chromiums_draw_list(chromium, snaps, request, tmp_path, rt, name):
    snap = snaps[name]
    got = request.getfixturevalue("in_engine")[name] if rt == "engine" else drawn(rt, tmp_path, snap)
    want, middle = chromium_list(chromium, tmp_path, name, snap)
    assert (got["W"], got["H"]) == (1600, 1000)
    expect_equal(rt, name, got["list"], want)
    assert got["middle"] == middle


@pytest.mark.parametrize("rt", [pytest.param(r, marks=pytest.mark.local_only) if r in LOCAL_ONLY else r for r in sorted(RUNTIMES) + ["engine"]])
@pytest.mark.parametrize("name", CORPUS + ["this-repo"])
def test_a_warm_draw_from_the_kept_placement_is_the_live_pages_second_draw(chromium, snaps, request, tmp_path, rt, name):
    from browser import page_file
    import engine
    a = snaps[name]
    b = engine.plus_one(a)
    if rt == "engine":
        second = request.getfixturevalue("in_engine")[name + "+warm"]
    else:
        first = drawn(rt, tmp_path, a, tag="a")
        second = drawn(rt, tmp_path, b, placement=json.loads(json.dumps(first["placement"])), tag="b")
    pg = chromium.new_page(viewport={"width": 1600, "height": 1000}, device_scale_factor=1, color_scheme="dark")
    pg.goto(page_file(a, tmp_path, name).as_uri() + "?bare=1")
    pg.add_script_tag(content=capture.SVG_CTX)
    want = pg.evaluate("(b) => { receive(b); const c = new SvgCtx(W, H), real = window.Path2D; window.Path2D = SvgPath;"
                       " try { drawBase(c); } finally { window.Path2D = real; } return c.list(); }", b)
    pg.close()
    expect_equal(rt, name, second["list"], want)


@pytest.mark.parametrize("name", [pytest.param("gin", marks=pytest.mark.local_only), pytest.param("this-repo", marks=pytest.mark.local_only), "react"])
def test_store_writes_the_bytes_capture_writes(snaps, tmp_path, monkeypatch, name):
    pytest.importorskip("playwright")
    snap = snaps[name]
    got = drawn("deno", tmp_path, snap)
    monkeypatch.setattr(capture, "MIDDLE", got["middle"])
    _, _, thin, refused = capture.one_layer(got["list"], lambda s: capture.centered(s, got["W"], got["H"], opacity=0.9))
    assert bool(refused) == (name == "react") or name == "this-repo"
    if refused:
        kept = scene_py("store", tmp_path / "st", stdin=json.dumps(got))
        assert kept.returncode == 0, kept.stderr
        report = json.loads(kept.stdout)
        if not report["problems"] and name != "react":
            assert report["tier"] in ("pixel", "coarse") and report["changed"] and report["kept"] == report["recorded"]
            return
        assert report["tier"] == "coarse" and not report["changed"] and report["problems"] and not report["lean"]
        assert any(re.search(r"\d+ (escaped )?characters.*, over 131072", p) for p in report["problems"])
        assert not (tmp_path / "st" / "scene.svg").exists()
        return
    (tmp_path / "snap.json").write_text(json.dumps(snap), encoding="utf-8")
    import pwd
    real = pwd.getpwuid(os.getuid()).pw_dir
    browsers = next((p for p in (os.path.join(real, "Library", "Caches", "ms-playwright"), os.path.join(real, ".cache", "ms-playwright"))
                     if os.path.isdir(p)), None)
    env = dict(os.environ, **({"PLAYWRIGHT_BROWSERS_PATH": browsers} if browsers and "PLAYWRIGHT_BROWSERS_PATH" not in os.environ else {}))
    done = subprocess.run([sys.executable, str(BACKDROP / "capture.py"), str(tmp_path / "snap.json"), "--center", "0.9",
                           "--install", str(tmp_path / "inst.svg"), "--out", str(tmp_path / "cap")], capture_output=True, text=True, env=env)
    assert done.returncode == 0, done.stdout + done.stderr
    assert ("lean:" in done.stdout) == thin
    kept = scene_py("store", tmp_path / "st", stdin=json.dumps(got))
    assert kept.returncode == 0, kept.stderr
    report = json.loads(kept.stdout)
    assert report["changed"] and report["problems"] == [] and report["kept"] == report["recorded"] and report["lean"] == thin
    same((tmp_path / "st" / "scene.svg").read_bytes(), (tmp_path / "inst.svg").read_bytes(), "the stored scene")
    same((tmp_path / "cap" / "snap" / "scene.svg").read_bytes(), (tmp_path / "inst.svg").read_bytes(), "the captured scene")
    assert json.loads((tmp_path / "st" / "placement.json").read_text()) == got["placement"]


def reduced_and_raw(snaps, tmp_path, name):
    got = drawn("deno", tmp_path, snaps[name])
    capture.MIDDLE = got["middle"]
    wrap = lambda s: capture.centered(s, got["W"], got["H"], opacity=0.9)
    return capture.pack(got["list"], wrap, None)[0][0], capture.pack(got["list"], wrap, None, ())[0][0]


@pytest.mark.parametrize("name", ["gin", "this-repo"])
def test_the_lossless_scene_draws_the_unreduced_scene_pixel_for_pixel(chromium, snaps, tmp_path, monkeypatch, name):
    monkeypatch.setattr(capture, "MIDDLE", None)
    text, raw = reduced_and_raw(snaps, tmp_path, name)
    assert capture.escaped(text) < capture.escaped(raw) * 0.6 and "<use " in text
    pg = chromium.new_page(viewport={"width": 1600, "height": 1000}, device_scale_factor=1)
    pg.set_content("<body style='margin:0'></body>")
    differ = pg.evaluate("""async ([x, y]) => {
      const load = s => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = s; });
      const grab = img => { const c = document.createElement('canvas'); c.width = 1600; c.height = 1000;
        const g = c.getContext('2d'); g.drawImage(img, 0, 0, 1600, 1000); return g.getImageData(0, 0, 1600, 1000).data; };
      const a = grab(await load('data:image/svg+xml;charset=utf-8,' + encodeURIComponent(x)));
      const b = grab(await load('data:image/svg+xml;charset=utf-8,' + encodeURIComponent(y)));
      let n = 0, ink = 0;
      for (let i = 0; i < a.length; i += 4) { if (b[i + 3]) ink++; for (let k = 0; k < 4; k++) if (a[i + k] !== b[i + k]) { n++; break; } }
      return [n, ink]; }""", [text, raw])
    pg.close()
    assert differ[1] > 10000 and differ[0] == 0


@pytest.mark.parametrize("name", ["gin", "this-repo"])
def test_the_rewrite_model_is_chromiums_rewrite(chromium, snaps, tmp_path, monkeypatch, name):
    monkeypatch.setattr(capture, "MIDDLE", None)
    text, _ = reduced_and_raw(snaps, tmp_path, name)
    pg = chromium.new_page()
    pg.set_content("<!doctype html><html><body></body></html>")
    want = pg.evaluate("""(src) => { const doc = new DOMParser().parseFromString(src, 'image/svg+xml');
      const svg = document.importNode(doc.documentElement, true); document.body.appendChild(svg);
      for (const st of svg.querySelectorAll('style')) st.textContent = Array.from(st.sheet.cssRules).map(r => r.cssText).join('');
      const html = svg.outerHTML; svg.remove(); return html; }""", text)
    pg.close()
    got = capture.rewritten(text)
    for count in (len, capture.escaped):
        assert count(want) <= count(got) <= count(want) * 1.01
    same(got, want, "the rewrite")


def test_the_check_refuses_what_the_app_does_not_draw(snaps, tmp_path, monkeypatch):
    monkeypatch.setattr(capture, "MIDDLE", None)
    text, _ = reduced_and_raw(snaps, tmp_path, "gin")
    assert capture.check(text) == []
    head = "<svg xmlns='http://www.w3.org/2000/svg'>"
    clips = "".join("<clipPath id='c-%d'><path d='M0 0h1v1z'/></clipPath>" % k for k in range(257))
    assert any("257 clip paths" in p for p in capture.check(head + "<defs>%s</defs></svg>" % clips))
    assert capture.check(head + "<defs>%s</defs></svg>" % clips[:clips.index("<clipPath id='c-256'")]) == []
    deep = "<g>" * 40 + "".join("<use href='#p-1'/>" for _ in range(110)) + "</g>" * 40
    over = head + "<defs><path id='p-1' d='M0 0h1v1z'/>%s</defs>%s</svg>" % (
        "".join("<path id='p-x%d' d='M0 0h1v1z'/>" % k for k in range(110)), deep)
    assert capture.structure(ET.fromstring(over))["depth"] == 42
    assert any("times" in p for p in capture.check(over))
    assert capture.check(over.replace("<g>" * 40, "<g>" * 20, 1).replace("</g>" * 40, "</g>" * 20, 1)) == []
    assert any("quoted" in p for p in capture.check(head + "<path d=M0/></svg>"))
    assert any("quoted" in p for p in capture.check(head + "<path d='M0' hidden/></svg>"))
    assert any("local" in p for p in capture.check(head + "<use href='http://x/y.svg#p-1'/></svg>"))
    assert any("local" in p for p in capture.check(head + "<use href='y.svg#p-1'/></svg>"))


def test_a_scene_that_fits_only_lean_is_drawn_lean_and_refused_without_it(tmp_path):
    items = [{"tag": "path", "a": {"fill": "#3776ab"}, "d": "M%d.1 0 L%d.5 9 L%d 4 Z" % (k, k, k + 3), "t": None, "clip": ["c-1"]}
             for k in range(40)]
    items += [{"tag": "path", "a": {"fill": "none", "stroke": "#ffffff", "stroke-width": "0.5"},
               "d": "M%d.3 %d.7 L%d.1 %d.9" % (k, k % 91, k + 7, k % 83), "t": None, "clip": ["c-1"]} for k in range(4500)]
    sc = {"width": 1600, "height": 1000, "clips": {"c-1": {"d": "M0 0 L1600 0 L1600 1000 Z", "t": None, "rule": "nonzero"}}, "items": items}
    stdin = json.dumps({"list": sc, "W": 1600, "H": 1000, "middle": 800, "placement": None})
    off = json.loads(scene_py("store", tmp_path / "off", "--no-lean", stdin=stdin).stdout)
    assert not off["changed"] and not off["lean"] and any("over 131072" in p for p in off["problems"])
    assert not (tmp_path / "off").exists()
    on = json.loads(scene_py("store", tmp_path / "on", stdin=stdin).stdout)
    assert on["changed"] and on["lean"] and on["problems"] == [] and on["recorded"] == on["kept"] == 40 * 1
    svg = (tmp_path / "on" / "scene.svg").read_text(encoding="utf-8")
    assert capture.check(svg) == [] and "stroke:" not in svg


def test_snap_draws_nothing_outside_a_repository_or_in_serilog(tmp_path, make_repo):
    plain = tmp_path / "plain"
    plain.mkdir()
    for where in (plain, make_repo("SeriLog").path):
        done = scene_py("snap", where)
        assert (done.returncode, done.stdout) == (3, "")
    other = make_repo("logs")
    other.git("remote", "add", "origin", "https://github.com/serilog/serilog.git")
    done = scene_py("snap", other.path)
    assert (done.returncode, done.stdout) == (3, "")


def test_snap_writes_nothing_anywhere(make_repo, home):
    repo = make_repo("fresh")
    for rel, text in (("a.py", "x = 1\n"), ("src/b.ts", "let b = 2\n"), ("README.md", "# fresh\n")):
        repo.write(rel, text)
    repo.commit("seed", "2026-11-01 10:00")
    files = lambda: sorted(str(p.relative_to(repo.path)) + str(p.stat().st_mtime_ns) for p in repo.path.rglob("*"))
    before = files()
    done = scene_py("snap", repo.path / "src")
    assert done.returncode == 0, done.stderr
    got = json.loads(done.stdout)
    assert sorted(f["p"] for f in got["snapshot"]["files"]) == ["README.md", "a.py", "src/b.ts"]
    assert got["root"] == str(repo.path.resolve()) or os.path.realpath(got["root"]) == os.path.realpath(repo.path)
    assert got["dir"] == os.path.join(str(home), ".treespeak", got["id"], "backdrop") and got["placement"] is None
    assert files() == before
    assert repo.git("status", "--porcelain") == ""
    assert not (home / ".treespeak" / got["id"] / "start").exists()


def test_snap_lists_the_files_in_one_order_whatever_the_hash_seed(make_repo, home):
    repo = make_repo("ordered")
    for i in range(16):
        repo.write("d%d/f%02d.py" % (i % 3, i), "x = %d\n" % i)
    repo.commit("seed", "2026-11-01 10:00")
    for seed in ("1", "2", "3"):
        done = subprocess.run([sys.executable, str(SCENE), "snap", str(repo.path)], capture_output=True, text=True,
                              env=dict(os.environ, PYTHONHASHSEED=seed))
        assert done.returncode == 0, done.stderr
        paths = [f["p"] for f in json.loads(done.stdout)["snapshot"]["files"]]
        assert paths == sorted(paths) and len(paths) == 16


def test_snap_keeps_a_start_already_remembered(make_repo, home):
    repo = make_repo("kept")
    repo.write("a.py", "x = 1\n")
    repo.commit("seed", "2026-11-01 10:00")
    sys.path.insert(0, str(ROOT / "plugin" / "server"))
    import treespeak
    state = home / ".treespeak" / treespeak.repo_id(str(repo.path.resolve()))
    state.mkdir(parents=True)
    (state / "start").write_text("2026-10-01 09:00\n")
    got = json.loads(scene_py("snap", repo.path).stdout)
    assert got["snapshot"]["start"] == int(time.mktime(time.strptime("2026-10-01 09:00", "%Y-%m-%d %H:%M")))
    assert (state / "start").read_text() == "2026-10-01 09:00\n"


def test_store_writes_once_and_again_only_when_the_scene_changes(tmp_path):
    day = 86400
    snap = corpus("gin")
    stale = next(f for f in snap["files"] if f["kind"] == "authored" and f["ln0"] > 0)
    stale.update(s="M", mt=snap["generated"] - day + 600)
    first = drawn("node", tmp_path, snap)
    where = tmp_path / "st"
    one = json.loads(scene_py("store", where, stdin=json.dumps(first)).stdout)
    when = (where / "scene.svg").stat().st_mtime_ns
    two = json.loads(scene_py("store", where, stdin=json.dumps(first)).stdout)
    assert one["changed"] and not two["changed"]
    assert (where / "scene.svg").stat().st_mtime_ns == when
    later = json.loads(json.dumps(snap))
    next(f for f in later["files"] if f["kind"] == "authored" and f["ln0"] > 0 and f.get("s") != "M").update(
        s="M", mt=snap["generated"] - day + 600)
    three =json.loads(scene_py("store", where, stdin=json.dumps(drawn("node", tmp_path, later, placement=first["placement"]))).stdout)
    assert three["changed"] and three["problems"] == []
    assert not list(where.glob("*.tmp"))


def test_store_refuses_a_scene_the_app_would_drop(tmp_path):
    big = {"width": 1600, "height": 1000, "clips": {}, "items": [
        {"tag": "path", "a": {"fill": "#%06x" % k}, "d": "M%d.1 %d.2 L%d.3 %d.4 Z" % (k, k % 97, k + 3, k % 89), "t": None, "clip": []}
        for k in range(9000)]}
    done = scene_py("store", tmp_path / "st", stdin=json.dumps({"list": big, "W": 1600, "H": 1000, "middle": 800, "placement": None}))
    assert done.returncode == 0
    report = json.loads(done.stdout)
    assert not report["changed"] and report["problems"] and not (tmp_path / "st").exists()


@pytest.mark.local_only
def test_the_mod_validates_and_its_test_passes():
    import shutil
    claude = shutil.which("claude")
    if not claude:
        pytest.skip("claude is not on the PATH")
    for verb in ("validate", "test"):
        done = subprocess.run([claude, "plugin", verb, str(BACKDROP / "mod")], capture_output=True, text=True, timeout=300)
        assert done.returncode == 0, done.stdout + done.stderr
