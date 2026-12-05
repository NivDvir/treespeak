import pathlib, re, sys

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
                   ["web/app.tsx", "React", "fronds"], ["conf/app.yml", "YAML", "scales"],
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
    assert {k: v[0]["wr"] for k, v in by.items()} == {"py": 0.42, "rs": 0.42, "java": 0.42, "md": 0.42}, "a branded leaf keeps its habit's width, floored so a glyph fits"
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
    assert "fronds = JavaScript, TypeScript, React, HTML" in legend and "broad = Python, Ruby, PHP, Shell and the rest" in legend
    assert "a leaf wears its technology's brand" in legend
    assert hovered == "src/a.py" and "Python" in tip


@pytest.mark.parametrize("path,role,word", [
    ("src/a.h", "interface", "header"), ("src/a.hpp", "interface", "header"), ("types/a.d.ts", "interface", "declaration"),
    ("pkg/a.pyi", "interface", "declaration"), ("api/a.proto", "interface", "declaration"),
    ("tests/a.cpp", "test", "test"), ("src/a_test.go", "test", "test"), ("src/test_a.py", "test", "test"),
    ("src/FooTest.java", "test", "test"), ("src/a.spec.ts", "test", "test"),
    ("src/a.cpp", "source", ""), ("src/a.py", "source", ""), ("contest/a.go", "source", ""),
])
def test_a_name_tells_the_role(browser, tmp_path, path, role, word):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("(p) => { const r = roleOf({p}); return [r.role, r.word]; }", path)
    pg.close()
    assert not errs, errs
    assert got == [role, word]


def test_the_role_shows_on_the_blade_at_focus_scale(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("""() => {
      const masks = {}, len = 30, hw = len * LEAF_WID_RATIO / 2;
      for (const [role, p] of [['source', 'x/a.py'], ['interface', 'x/a.pyi'], ['test', 'tests/a.py']]) {
        const c = document.createElement('canvas'); c.width = 44; c.height = 30;
        const b = c.getContext('2d'); b.setTransform(1, 0, 0, 1, 6, 15); b.fillStyle = '#000'; b.strokeStyle = '#000';
        leafPath(b, {f: {p}}, len, hw, 0, 0); b.fill(); b.stroke();
        const d = b.getImageData(0, 0, 44, 30).data, m = []; for (let i = 3; i < d.length; i += 4) m.push(d[i] > 0 ? 1 : 0);
        masks[role] = m; }
      const jac = (a, b) => { let e = 0, o = 0; for (let k = 0; k < a.length; k++) { if (a[k] || b[k]) e++; if (a[k] !== b[k]) o++; } return o / e; };
      return [jac(masks.source, masks.interface), jac(masks.source, masks.test), jac(masks.interface, masks.test)]; }""")
    pg.close()
    assert not errs, errs
    assert all(v >= 0.25 for v in got), got


def test_a_limb_takes_its_main_technology_and_the_tips_name_it(browser, tmp_path):  # noqa: F811
    files = ([("src/core%d.cpp" % i, 300) for i in range(4)] + [("src/core%d.h" % i, 60) for i in range(4)]
             + [("docs/page%d.md" % i, 200) for i in range(3)] + [("tools/run.py", 50)])
    pg, errs = opened(browser, tmp_path, grove(files))
    limbs = pg.evaluate("() => Object.fromEntries(HITS.filter(g => g.t === 'b').map(g => [g.p, [g.tech, g.hb]]))")
    assert limbs == {"": ["C++", "needle"], "src": ["C++", "needle"], "docs": ["Markdown", "droop"], "tools": ["Python", "broad"]}
    at = pg.evaluate("""() => { const r = cv.getBoundingClientRect(), g = HITS.find(h => h.t === 'b' && h.p === 'src');
        return [r.left + (g.x1 * 0.8 + g.x2 * 0.2) * VIEW.s + VIEW.x, r.top + (g.y1 * 0.8 + g.y2 * 0.2) * VIEW.s + VIEW.y]; }""")
    pg.mouse.move(*at)
    pg.wait_for_timeout(300)
    limb_tip = pg.evaluate("() => [HOVER && HOVER.p, tip.textContent]")
    at = pg.evaluate("""() => { const r = cv.getBoundingClientRect(), l = HITS.find(g => g.t === 'l' && g.f.p === 'src/core0.h');
        return [r.left + l.x * VIEW.s + VIEW.x, r.top + l.y * VIEW.s + VIEW.y]; }""")
    pg.mouse.move(*at)
    pg.wait_for_timeout(300)
    leaf_tip = pg.evaluate("() => [HOVER && HOVER.f && HOVER.f.p, tip.textContent]")
    made = pg.evaluate("() => [...document.querySelectorAll('#madeof span')].map(s => s.textContent)")
    wood = pg.evaluate("() => [brandOf('C++'), brandOf('Markdown'), brandOf('Python'), brandOf(null)]")
    pg.close()
    assert not errs, errs
    assert limb_tip[0] == "src" and "mostly C++" in limb_tip[1]
    assert leaf_tip[0] == "src/core0.h" and "C/C++ header" in leaf_tip[1]
    assert made[:3] == ["C++", "Markdown", "C/C++"], made
    assert len(set(wood[:3])) == 3 and all(re.fullmatch(r"#[0-9a-f]{6}", c) for c in wood[:3]) and wood[3] is None


def test_a_conifer_limb_fans_narrower_than_a_broadleaf_one(browser, tmp_path):  # noqa: F811
    def spread(ext):
        files = [("limb/%s%d/f.%s" % (ch, i, ext), 100) for ch in "abcd" for i in range(2)]
        pg, errs = opened(browser, tmp_path, grove(files))
        got = pg.evaluate("""() => { const kids = HITS.filter(g => g.t === 'b' && /^limb\\/[a-d][01]$/.test(g.p));
            const angs = kids.map(g => Math.atan2(g.y2 - g.y1, g.x2 - g.x1)); return Math.max(...angs) - Math.min(...angs); }""")
        pg.close()
        assert not errs, errs
        return got
    assert spread("cpp") < spread("py") * 0.8


def test_the_brand_is_the_colour_github_shows_clamped_to_the_theme(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    light = pg.evaluate("() => { CC.dark = false; for (const k in BRAND_AT) delete BRAND_AT[k]; return [brandOf('Python'), brandOf('JavaScript'), brandOf('Ruby'), hexHsl(brandOf('JavaScript'))[2]]; }")
    dark = pg.evaluate("() => { CC.dark = true; for (const k in BRAND_AT) delete BRAND_AT[k]; return [brandOf('Python'), brandOf('JavaScript'), brandOf('Ruby'), hexHsl(brandOf('Ruby'))[2]]; }")
    pg.close()
    assert not errs, errs
    # the icon's own blue has lightness 0.44: it stands on white as it is, and is lifted on the dark theme
    assert light[0] == "#3776ab" and light[3] <= 0.57, light
    assert dark[0] != "#3776ab" and dark[2] != "#cc342d" and dark[3] >= 0.51, dark
    assert light[2] == "#cc342d" and dark[1] == "#f7df1e"


def test_a_leaf_outline_is_its_files_colour_and_the_fill_stays_with_state(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("src/a.py", 100), ("src/b.zzz", 100)]))
    got = pg.evaluate("() => [leafStroke({p: 'src/a.py'}, CC.F), leafStroke({p: 'src/b.zzz'}, CC.F), brandOf('Python'), darken(CC.F, 0.58)]")
    pg.close()
    assert not errs, errs
    assert got[0] == got[2] and got[1] == got[3]


@pytest.mark.parametrize("path,name", [
    ("src/app/app.component.ts", "Angular"), ("src/app/core.module.ts", "Angular"), ("src/app/user.service.spec.ts", "Angular"),
    ("angular.json", "Angular"), ("src/App.tsx", "React"), ("src/App.jsx", "React"), ("src/util.ts", "TypeScript"),
])
def test_angular_and_react_are_found_by_name(browser, tmp_path, path, name):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("(p) => techOf({p}).name", path)
    pg.close()
    assert not errs, errs
    assert got == name


def test_a_leaf_wears_its_technologys_brand(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("""() => {
      const near = (d, hex) => { const n = parseInt(hex.slice(1), 16), r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255; let c = 0;
        for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200 && Math.abs(d[i] - r) < 24 && Math.abs(d[i + 1] - g) < 24 && Math.abs(d[i + 2] - b) < 24) c++; return c; };
      const draw = (tech) => { const c = document.createElement('canvas'); c.width = 48; c.height = 48; const x = c.getContext('2d');
        x.setTransform(1, 0, 0, 1, 4, 24); brandBlade(x, BADGE[tech], {f: {p: "a"}}, 40, 8, false, 0); return x.getImageData(0, 0, 48, 48).data; };
      const py = draw('Python'), ng = draw('Angular'), ts = draw('TypeScript');
      return {pyBlue: near(py, '#3776ab'), pyYellow: near(py, '#ffd43b'), ngRed: near(ng, '#dd0031'), ngWhite: near(ng, '#ffffff'), tsBlue: near(ts, '#3178c6'), tsWhite: near(ts, '#ffffff'),
              names: Object.keys(BADGE).length, every: Object.keys(BADGE).every(k => (BADGE[k].text || BADGE[k].mark) && /^#[0-9a-f]{6}$/i.test(BADGE[k].bg))}; }""")
    pg.close()
    assert not errs, errs
    assert got["pyBlue"] > 100 and got["pyYellow"] > 100, got
    assert got["ngRed"] > 100 and got["ngWhite"] > 10, got
    assert got["tsBlue"] > 200 and got["tsWhite"] > 10, got
    assert got["names"] >= 60 and got["every"]


def test_a_brand_with_a_leaf_like_shape_of_its_own_keeps_it(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("src/app/a.component.ts", 100), ("b.vue", 100), ("c.rb", 100), ("d.py", 100), ("e.ts", 100)]))
    got = pg.evaluate("""() => {
      const wr = Object.fromEntries(HITS.filter(g => g.t === 'l').map(g => [g.f.p, g.wr]));
      // a blade drawn from its petiole along +x: a shield has a flat base the full width at x=0, a lens comes to a point there
      const base = (p) => { const c = document.createElement('canvas'); c.width = 48; c.height = 48; const x = c.getContext('2d');
        x.setTransform(1, 0, 0, 1, 4, 24); const f = {p}; bladePath(x, badgeOf(f), {f}, 40, 8, 0, 0); return [x.isPointInPath(5, 24 - 6), x.isPointInPath(5, 24 + 6), x.isPointInPath(43, 24)]; };
      return {wr, shield: base('src/app/a.component.ts'), lens: base('e.ts')}; }""")
    pg.close()
    assert not errs, errs
    assert got["wr"] == {"src/app/a.component.ts": 0.85, "b.vue": 0.9, "c.rb": 0.8, "d.py": 0.42, "e.ts": 0.42}, got["wr"]
    assert got["shield"] == [True, True, True] and got["lens"] == [False, False, True], got


def test_the_wood_takes_the_icons_colour(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("() => { CC.dark = false; for (const k in BRAND_AT) delete BRAND_AT[k]; return [brandOf('Python'), brandOf('C++'), brandOf('Angular')]; }")
    pg.close()
    assert not errs, errs
    assert got == ["#3776ab", "#00599c", "#dd0031"], got


def test_limbs_leave_tangentially_and_hit_testing_follows_the_curve(browser, tmp_path):  # noqa: F811
    files = [("a/f%d.py" % i, 200) for i in range(4)] + [("b/f%d.rs" % i, 120) for i in range(3)] + [("c/f%d.md" % i, 90) for i in range(2)]
    pg, errs = opened(browser, tmp_path, grove(files))
    got = pg.evaluate("""() => {
      const root = HITS.find(g => g.t === 'b' && g.p === ''), side = HITS.find(g => g.t === 'b' && g.p === 'c');
      const [tpx, tpy] = bzTan(root, 1), [tcx, tcy] = bzTan(side, 0), [mx, my] = bzPt(side, 0.5);
      const chordMid = [(side.x1 + side.x2) / 2, (side.y1 + side.y2) / 2];
      return {flare: root.wb > root.w, dot: tpx * tcx + tpy * tcy, bow: Math.hypot(mx - chordMid[0], my - chordMid[1]),
              onCurve: segd(mx, my, side), darkBark: woodBark('Markdown') !== '#141414'}; }""")
    pg.close()
    assert not errs, errs
    assert got["flare"] and got["dot"] > 0.99 and got["bow"] > 1.0 and got["onCurve"] < 0.05 and got["darkBark"], got


def test_untouched_leaves_stay_opaque_and_polygon_tests_serrate_inside_smooth_hulls(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("src/app/a.component.ts", 500), ("src/app/a.component.spec.ts", 500)]))
    got = pg.evaluate("""() => {
      const c = document.createElement('canvas'); c.width = 64; c.height = 64; const x = c.getContext('2d');
      x.fillStyle = '#00ff00'; x.fillRect(0, 0, 64, 64);
      const g = HITS.find(h => h.t === 'l' && h.f.p === 'src/app/a.component.ts');
      drawLeaf(x, Object.assign({}, g, {ax: 8, ay: 32, px: 12, py: 32, x: 28, y: 32, ang: 0, len: 32, wid: 27}));
      const p = x.getImageData(24, 32, 1, 1).data;
      const mask = (p, hull) => { const cv = document.createElement('canvas'); cv.width = 64; cv.height = 64;
        const b = cv.getContext('2d'); b.setTransform(1, 0, 0, 1, 8, 32); const f = {p};
        bladePath(b, badgeOf(f), {f}, 36, 15, hull ? 2 : 0, hull ? 1 : 0, hull); b.fillStyle = '#000'; b.fill();
        const d = b.getImageData(0, 0, 64, 64).data, out = []; for (let i = 3; i < d.length; i += 4) out.push(d[i] > 0 ? 1 : 0); return out; };
      const src = mask('src/app/a.component.ts', false), tst = mask('src/app/a.component.spec.ts', false), hull = mask('src/app/a.component.spec.ts', true);
      let diff = 0, union = 0, outside = 0;
      for (let i = 0; i < src.length; i++) { if (src[i] || tst[i]) union++; if (src[i] !== tst[i]) diff++; if (tst[i] && !hull[i]) outside++; }
      return {green: p[1], alpha: p[3], jac: diff / union, outside}; }""")
    pg.close()
    assert not errs, errs
    assert got["alpha"] == 255 and got["green"] < 120, got
    assert got["jac"] >= 0.08 and got["outside"] == 0, got
