import pathlib, sys

import pytest
import tree_watch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.test_workbench import browser  # noqa: F401


def grove(files):
    return {"generated": 1700000000, "start": 1690000000, "tracked": len(files), "start_tracked": len(files),
            "changed": 0, "name": "grove", "cfg": {"leaf_cap": 24, "warn_lines": 400},
            "files": [{"p": p, "s": "F", "t": 0, "n": 1, "m": "", "mt": 1690000000, "ln": ln, "ln0": ln, "ch": 0,
                       "kind": "authored"} for p, ln in files]}


def opened(browser, tmp_path, snap):  # noqa: F811
    path = tmp_path / "grove.html"
    path.write_text(tree_watch.static_page(snap), encoding="utf-8")
    pg = browser.new_page(viewport={"width": 1280, "height": 900}, color_scheme="dark")
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(path.as_uri())
    pg.wait_for_timeout(500)
    pg.evaluate("() => { halos = () => {}; relayout(); }")
    return pg, errs


def test_a_name_tells_the_technology_and_the_habit(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("""() => ['src/a.py', 'x/y.RS', 'Makefile', 'deep/CMakeLists.txt', 'notes.md', 'lib/App.swift',
        'web/app.tsx', 'conf/app.yml', 'odd.zzz', 'noext'].map(p => { const t = techOf({p}); return [p, t && t.name, habitOf({p}).name]; })""")
    pg.close()
    assert not errs, errs
    assert got == [["src/a.py", "Python", "broad leaves"], ["x/y.RS", "Rust", "needles"],
                   ["Makefile", "Make", "scales"], ["deep/CMakeLists.txt", "CMake", "scales"],
                   ["notes.md", "Markdown", "drooping leaves"], ["lib/App.swift", "Swift", "paired leaves"],
                   ["web/app.tsx", "TypeScript", "fronds"], ["conf/app.yml", "YAML", "scales"],
                   ["odd.zzz", None, "broad leaves"], ["noext", None, "broad leaves"]]


LEAVES = """() => { const b = HITS.find(g => g.t === 'b' && g.p === 'twig'), ux = b.x2 - b.x1, uy = b.y2 - b.y1;
  return HITS.filter(g => g.t === 'l').map(g => ({p: g.f.p, len: g.len, wr: g.wr, ax: g.ax, ay: g.ay,
    along: (Math.cos(g.ang) * ux + Math.sin(g.ang) * uy) / Math.hypot(ux, uy)})); }"""


def test_the_habit_sets_width_angle_and_pairing_but_never_length(browser, tmp_path):  # noqa: F811
    files = ([("twig/a%d.py" % i, 225) for i in range(4)] + [("twig/b%d.rs" % i, 225) for i in range(4)]
             + [("twig/c%d.java" % i, 225) for i in range(4)] + [("twig/d%d.md" % i, 225) for i in range(4)])
    pg, errs = opened(browser, tmp_path, grove(files))
    leaves = pg.evaluate(LEAVES)
    pg.close()
    assert not errs, errs
    by = {}
    for l in leaves:
        by.setdefault(l["p"].rsplit(".", 1)[1], []).append(l)
    assert {k: len(v) for k, v in by.items()} == {"py": 4, "rs": 4, "java": 4, "md": 4}
    lengths = {round(l["len"], 6) for l in leaves}
    assert len(lengths) == 1, "the same lines give the same length in every habit"
    assert {k: v[0]["wr"] for k, v in by.items()} == {"py": 0.42, "rs": 0.16, "java": 0.42, "md": 0.36}
    assert all(l["along"] > 0.5 for l in by["rs"]), "needles hug the twig"
    assert all(l["along"] < 0 for l in by["md"]), "drooping leaves sweep back along the twig"
    assert all(0 < l["along"] < 0.9 for l in by["py"])
    java = sorted(by["java"], key=lambda l: l["p"])
    for a, b in ((java[0], java[1]), (java[2], java[3])):
        assert abs(a["ax"] - b["ax"]) < 1e-6 and abs(a["ay"] - b["ay"]) < 1e-6, "paired leaves share a station"
    py = sorted(by["py"], key=lambda l: l["p"])
    assert abs(py[0]["ax"] - py[1]["ax"]) + abs(py[0]["ay"] - py[1]["ay"]) > 1, "broad leaves alternate"


def test_the_tip_and_the_legend_name_the_technology(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("src/a.py", 100), ("src/b.rs", 100), ("src/c.json", 10)]))
    legend = pg.evaluate("() => document.getElementById('legendnote').textContent")
    at = pg.evaluate("""() => { const r = cv.getBoundingClientRect(), l = HITS.find(g => g.t === 'l' && g.f.p === 'src/a.py');
        return [r.left + l.x * VIEW.s + VIEW.x, r.top + l.y * VIEW.s + VIEW.y]; }""")
    pg.mouse.move(*at)
    pg.wait_for_timeout(300)
    hovered, tip = pg.evaluate("() => [HOVER && HOVER.f && HOVER.f.p, tip.textContent]")
    pg.close()
    assert not errs, errs
    assert "needles = C, C++, Rust, Go" in legend and "pairs = Java, Kotlin, C#, Swift" in legend
    assert "fronds = JavaScript, TypeScript, HTML, CSS" in legend and "broad = Python, Ruby, PHP, Shell and the rest" in legend
    assert hovered == "src/a.py" and "Python" in tip
