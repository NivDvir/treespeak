import pathlib, re, sys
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
