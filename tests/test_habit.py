import math, pathlib, re, sys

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


# spec 2.2, transcribed: habit, morphotype, bg, fg, text, mark, half, bg2
def _row(h, m, bg, fg="#FFFFFF", text=None, mark=None, half=None, bg2=None):
    return (h, m, bg, fg, text, mark, half, bg2)


SPEC_REGISTRY = {
    "Python": _row("broad", "serpent", "#3776AB", half="#FFD43B"),
    "JavaScript": _row("frond", "codex", "#F7DF1E", "#151515", "JS"), "TypeScript": _row("frond", "codex", "#3178C6", text="TS"),
    "React": _row("frond", "codex", "#20232A", "#61DAFB", mark="atom"),
    "Angular": _row("frond", "shield", "#DD0031", text="A", half="#C3002F"), "Vue": _row("frond", "chevron", "#41B883", bg2="#35495E"),
    "HTML": _row("frond", "shield", "#E44D26", text="5", half="#F16529"), "CSS": _row("frond", "shield", "#1572B6", text="3", half="#33A9DC"),
    "Svelte": _row("frond", "codex", "#FF3E00", text="Sv"), "Astro": _row("frond", "codex", "#FF5D01", text="As"),
    "Sass": _row("frond", "codex", "#CC6699", text="S"), "Less": _row("frond", "shield", "#1D365D", text="L", half="#2B4C7E"),
    "SVG": _row("frond", "media", "#0EA5E9", mark="picture"), "Image": _row("scale", "media", "#0284C7", mark="picture"),
    "C": _row("needle", "hexblade", "#5C8DBC", text="C"), "C/C++": _row("needle", "hexblade", "#5C8DBC", text=".h"),
    "C++": _row("needle", "hexblade", "#00599C", text="C++"),
    "C#": _row("paired", "hexblade", "#68217A", text="C#"), "GraphQL": _row("frond", "hexblade", "#E10098", text="GQL"),
    "Objective-C": _row("needle", "hexblade", "#438EFF", text="OC"), "Assembly": _row("needle", "hexblade", "#6E4C13", text="ASM"),
    "CUDA": _row("needle", "hexblade", "#76B900", text="CU"),
    "Rust": _row("needle", "cogblade", "#B7410E", text="R"),
    "Go": _row("needle", "codex", "#00ADD8", text="Go"), "Zig": _row("needle", "codex", "#F7A41D", "#181818", "Z"),
    "Fortran": _row("needle", "codex", "#734F96", text="F90"),
    "Java": _row("paired", "codex", "#5382A1", mark="cup", bg2="#F8981D"),
    "Kotlin": _row("paired", "codex", "#7F52FF", text="Kt", half="#F88909"), "Dart": _row("paired", "codex", "#0175C2", text="Dt", half="#13B9FD"),
    "Swift": _row("paired", "codex", "#F05138", mark="swift"),
    "Scala": _row("paired", "codex", "#DC322F", text="Sc"), "Groovy": _row("paired", "codex", "#4298B8", text="Gr"),
    "F#": _row("paired", "codex", "#378BBA", text="F#"),
    "Ruby": _row("broad", "gem", "#CC342D"), "Bundler": _row("scale", "gem", "#CC342D", text="Gem"),
    "PHP": _row("broad", "codex", "#777BB4", text="php"), "Perl": _row("broad", "codex", "#39457E", text="Pl"),
    "Lua": _row("broad", "codex", "#000080", text="Lua"), "R": _row("broad", "codex", "#276DC3", text="R"),
    "Elixir": _row("broad", "codex", "#6E4A7E", text="Ex"), "Erlang": _row("broad", "codex", "#A90533", text="Erl"),
    "Julia": _row("broad", "codex", "#9558B2", mark="julia"),
    "Shell": _row("broad", "console", "#212730", "#57F267", ">_", bg2="#374151"),
    "PowerShell": _row("broad", "console", "#0F2952", "#38BDF8", "PS>", bg2="#1E3A8A"),
    "Batch": _row("broad", "console", "#272B33", "#E5E7EB", "cmd", bg2="#3F4654"),
    "Make": _row("scale", "console", "#283624", "#A3E635", "Mk", bg2="#3D5236"),
    "Just": _row("scale", "console", "#262B34", "#FBBF24", "J>", bg2="#3B4252"),
    "SQL": _row("broad", "datasheet", "#D97706", text="SQL"), "Data": _row("scale", "datasheet", "#217346", text="CSV"),
    "JSON": _row("scale", "bract", "#CA8A04", text="{ }"), "YAML": _row("scale", "bract", "#CB171E", text="YML"),
    "TOML": _row("scale", "bract", "#9C4221", text="TML"), "XML": _row("scale", "bract", "#0060AC", text="</>"),
    "Docker": _row("scale", "bract", "#2496ED", mark="docker"), "Config": _row("scale", "bract", "#5B6E78", mark="gear"),
    "Lockfile": _row("scale", "bract", "#64748B", mark="lock"),
    "Gradle": _row("scale", "bract", "#02303A", "#4ADE80", "Gr"), "CMake": _row("scale", "bract", "#DA3434", text="CM"),
    "Protobuf": _row("scale", "bract", "#4A6F8A", text="pb"),
    "Markdown": _row("droop", "folio", "#1D63ED", text="M↓"), "reStructuredText": _row("droop", "folio", "#8B5E3C", text="RST"),
    "Text": _row("droop", "folio", "#64748B", text="TXT"), "AsciiDoc": _row("droop", "folio", "#4A7C9B", text="AD"),
    "LaTeX": _row("droop", "folio", "#3D6117", text="TeX"), "Org": _row("droop", "folio", "#5B8C7A", text="ORG"),
}

# spec 2.1, step 3 and step 1
SPEC_EXT = {"Python": "py pyi pyw", "JavaScript": "js mjs cjs", "TypeScript": "ts mts cts", "React": "jsx tsx", "Vue": "vue",
            "Svelte": "svelte", "Astro": "astro", "HTML": "html htm", "CSS": "css", "Sass": "scss sass", "Less": "less",
            "SVG": "svg", "Image": "png jpg jpeg gif webp ico", "C": "c", "C/C++": "h", "C++": "cc cpp cxx hpp hh hxx", "C#": "cs",
            "Rust": "rs", "Go": "go", "Zig": "zig", "Objective-C": "m mm", "Assembly": "s asm", "CUDA": "cu cuh", "Fortran": "f f90 f95",
            "Java": "java", "Kotlin": "kt kts", "Swift": "swift", "Scala": "scala", "Groovy": "groovy", "F#": "fs", "Dart": "dart",
            "Ruby": "rb rake gemspec", "PHP": "php", "Perl": "pl pm", "Lua": "lua", "R": "r", "Julia": "jl", "Elixir": "ex exs",
            "Erlang": "erl", "Shell": "sh bash zsh fish", "PowerShell": "ps1", "Batch": "bat cmd", "SQL": "sql", "Data": "csv tsv",
            "JSON": "json jsonc json5", "YAML": "yml yaml", "TOML": "toml", "XML": "xml xsd xsl plist",
            "Config": "ini cfg conf env properties editorconfig", "Lockfile": "lock", "Gradle": "gradle", "CMake": "cmake",
            "Protobuf": "proto", "GraphQL": "graphql gql", "Markdown": "md markdown mdx", "reStructuredText": "rst", "Text": "txt",
            "AsciiDoc": "adoc asciidoc", "LaTeX": "tex bib", "Org": "org"}
SPEC_EXACT = {"Makefile": "Make", "GNUmakefile": "Make", "Justfile": "Just", "Dockerfile": "Docker", "Containerfile": "Docker",
              "docker-compose.yml": "Docker", "docker-compose.yaml": "Docker", "CMakeLists.txt": "CMake", "Gemfile": "Bundler",
              "Rakefile": "Ruby", "Procfile": "Config", ".gitignore": "Config", ".gitattributes": "Config", ".editorconfig": "Config",
              ".flaskenv": "Config", ".env": "Config", "LICENSE": "Text", "LICENSE.txt": "Text", "AUTHORS": "Text", "NOTICE": "Text",
              "LICENSE.md": "Markdown"}

# spec 3.1
SPEC_WIDTH = {"chevron": 0.82, "shield": 0.78, "gem": 0.76, "cogblade": 0.74, "serpent": 0.72, "media": 0.70, "codex": 0.68,
              "folio": 0.68, "bract": 0.68, "console": 0.66, "datasheet": 0.66, "hexblade": 0.65, "lance": 0.48}

# spec 5.1, the dark theme (the pages here open in the dark colour scheme)
DARK = {"wood": "#9C7A58", "dormant": "#29303B"}


def _round(x):
    return math.floor(x + 0.5)


def _rgb(h):
    n = int(h[1:], 16)
    return (n >> 16) & 255, (n >> 8) & 255, n & 255


def _hex(c):
    return "#" + "".join("%02x" % max(0, min(255, v)) for v in c)


def tone(h, f):
    return _hex(_round(v * f) for v in _rgb(h))


def blend(a, c, f):
    return _hex(_round(x * (1 - f) + y * f) for x, y in zip(_rgb(a), _rgb(c)))


def close(a, b, tol=1):
    return all(abs(x - y) <= tol for x, y in zip(_rgb(a), _rgb(b)))


def bark(bg, active):
    """Spec 5.2 on the dark theme: saturation and lightness held in their bands, pulled toward the wood, dormant also toward grey."""
    r, g, b = (v / 255 for v in _rgb(bg))
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) / 2
    if mx == mn:
        h = s = 0.0
    else:
        d = mx - mn
        s = d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)
        h = ((g - b) / d + (6 if g < b else 0) if mx == r else (b - r) / d + 2 if mx == g else (r - g) / d + 4) / 6
    s = 0 if s < 0.08 else min(s, 0.68 if active else 0.42)
    l = max(0.38, min(0.56, l))
    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p0 = 2 * l - q
    def f(t):
        t = (t + 1) % 1
        return p0 + (q - p0) * 6 * t if t < 1 / 6 else q if t < 1 / 2 else p0 + (q - p0) * (2 / 3 - t) * 6 if t < 2 / 3 else p0
    w = blend(_hex(_round(f(x) * 255) for x in (h + 1 / 3, h, h - 1 / 3)), DARK["wood"], 0.5 if active else 0.8)
    return w if active else blend(w, DARK["dormant"], 0.25)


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


def test_the_habit_sets_angle_and_pairing_the_morphotype_sets_width_and_neither_sets_length(browser, tmp_path):  # noqa: F811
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
    # spec 3.1: serpent 0.72, cogblade 0.74, codex 0.68, folio 0.68
    assert {k: {l["wr"] for l in v} for k, v in by.items()} == {"py": {0.72}, "rs": {0.74}, "java": {0.68}, "md": {0.68}}
    assert all(l["along"] > 0.5 for l in by["rs"]), "needles hug the twig"
    assert all(l["along"] < 0 for l in by["md"]), "drooping leaves sweep back along the twig"
    assert all(0 < l["along"] < 0.9 for l in by["py"])
    java = sorted(by["java"], key=lambda l: l["p"])
    for a, b in ((java[0], java[1]), (java[2], java[3])):
        assert abs(a["ax"] - b["ax"]) < 1e-6 and abs(a["ay"] - b["ay"]) < 1e-6, "paired leaves share a station"
    py = sorted(by["py"], key=lambda l: l["p"])
    assert abs(py[0]["ax"] - py[1]["ax"]) + abs(py[0]["ay"] - py[1]["ay"]) > 1, "broad leaves alternate"


LEGEND_HABIT = {"needles": "needle", "pairs": "paired", "fronds": "frond", "scales": "scale", "drooping": "droop", "broad": "broad"}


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
    groups = dict(re.findall(r"(needles|pairs|fronds|scales|drooping|broad) = ([^·]+)", legend.split("twig habits:")[1]))
    assert set(groups) == set(LEGEND_HABIT), groups
    for word, names in groups.items():
        listed = [n.strip() for n in names.replace(" and the rest", "").split(",")]
        assert listed and all(SPEC_REGISTRY[n][0] == LEGEND_HABIT[word] for n in listed), (word, listed)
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


def test_the_role_shows_on_the_organ_at_focus_scale(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("""() => {
      const near = (d, i, hex, tol) => { const n = parseInt(hex.slice(1), 16); return d[i + 3] > 200 && Math.abs(d[i] - ((n >> 16) & 255)) < tol
        && Math.abs(d[i + 1] - ((n >> 8) & 255)) < tol && Math.abs(d[i + 2] - (n & 255)) < tol; };
      const pic = (tech, role, L, x0, y0) => { const c = document.createElement('canvas'); c.width = 96; c.height = 64; const b = c.getContext('2d');
        b.setTransform(1, 0, 0, 1, x0, y0); const t = BADGE[tech];
        organ(b, {t, m: t.m, role, L, H: L * MORPH_WR[t.m] / 2, ang: 0, sky: 1, act: false, del: false, dorm: false, mini: true});
        return b.getImageData(0, 0, 96, 64).data; };
      // an interface wears the blueprint chamber over its lower half (spec 4.4: #172130 on the dark theme)
      const chamber = (role) => { const d = pic('Python', role, 60, 10, 32); let n = 0; for (let y = 33; y < 64; y++) for (let x = 10; x < 70; x++) if (near(d, (y * 96 + x) * 4, '#172130', 6)) n++; return n; };
      // a test wears a check at 0.77 L once the organ is 16 px or more (spec 4.4); the teeth stay on the flanks, out of its box
      const tick = (L) => { const cs = Math.max(2.2, 0.085 * L), cx = 10 + 0.77 * L, a = pic('TypeScript', 'test', L, 10, 32), b = pic('TypeScript', 'source', L, 10, 32); let n = 0;
        for (let y = Math.floor(32 - 0.6 * cs - 1); y <= Math.ceil(32 + 0.65 * cs + 1); y++) for (let x = Math.floor(cx - 0.75 * cs - 1); x <= Math.ceil(cx + 0.85 * cs + 1); x++) {
          const i = (y * 96 + x) * 4; if (Math.max(...[0, 1, 2, 3].map(k => Math.abs(a[i + k] - b[i + k]))) > 40) n++; }
        return n; };
      return {chamber: [chamber('interface'), chamber('source'), chamber('test')], tick: [tick(40), tick(12)]}; }""")
    pg.close()
    assert not errs, errs
    assert got["chamber"][0] > 100 and got["chamber"][1:] == [0, 0], got
    assert got["tick"][0] >= 10 and got["tick"][1] == 0, got


SERRATE = """(pad) => {
  const mask = (m, test, px, hull) => { const c = document.createElement('canvas'); c.width = 72; c.height = 64; const b = c.getContext('2d');
    b.setTransform(1, 0, 0, 1, 10, 32); b.beginPath(); organPath(b, m, test, 40, 40 * MORPH_WR[m] / 2, px, px, hull); b.fillStyle = '#000'; b.fill();
    const d = b.getImageData(0, 0, 72, 64).data, out = []; for (let i = 3; i < d.length; i += 4) out.push(d[i] > 127 ? 1 : 0); return out; };
  const out = {};
  for (const m of Object.keys(MORPH_WR)) { const src = mask(m, false, 0, false), tst = mask(m, true, 0, false), hull = mask(m, true, pad, true);
    let past = 0, cut = 0, outside = 0;
    for (let i = 0; i < src.length; i++) { if (tst[i] && !src[i]) past++; if (src[i] && !tst[i]) cut++; if (tst[i] && !hull[i]) outside++; }
    out[m] = [past, cut, outside]; }
  return out; }"""


def test_a_tests_margin_is_toothed_in_every_morphotype(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate(SERRATE, 0)
    pg.close()
    assert not errs, errs
    assert set(got) == set(SPEC_WIDTH)
    assert all(past >= 6 for past, _, _ in got.values()), got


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
    # spec 3.4: the spread is k_fan times the level's angle, k_fan 0.82 for needles and 1.00 for broad leaves; the
    # tropism pulls every child by the same share, so the ratio of the spreads is the ratio of the fans
    assert abs(spread("cpp") / spread("py") - 0.82) < 0.005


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


def test_an_organs_bezel_is_its_brand_and_an_active_one_shows_its_state_outside_the_body(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("src/a.py", 100)]))
    got = pg.evaluate("""() => {
      const draw = (f) => { const c = document.createElement('canvas'); c.width = 72; c.height = 64; const x = c.getContext('2d'), strokes = [], stroke = x.stroke;
        x.stroke = function (...a) { strokes.push(x.strokeStyle); return stroke.apply(x, a); };
        drawLeaf(x, {f, ax: 10, ay: 32, px: 10, py: 32, x: 30, y: 32, ang: 0, len: 40, wid: 40 * 0.72});
        const body = new Path2D(); organPath(body, 'serpent', false, 40, 40 * 0.72 / 2, 0, 0, false);
        const d = x.getImageData(0, 0, 72, 64).data, n = parseInt(CC.M.slice(1), 16); let outside = 0;
        for (let y = 0; y < 64; y++) for (let X = 20; X < 72; X++) { const i = (y * 72 + X) * 4;
          if (d[i + 3] > 200 && Math.abs(d[i] - ((n >> 16) & 255)) < 30 && Math.abs(d[i + 1] - ((n >> 8) & 255)) < 30 && Math.abs(d[i + 2] - (n & 255)) < 30
              && !x.isPointInPath(body, X + 0.5 - 10, y + 0.5 - 32)) outside++; }
        return {strokes, outside}; };
      const base = {p: 'src/a.py', kind: 'authored', nw: 0, ch: 0, mt: 0};
      return {active: draw(Object.assign({}, base, {s: 'M', ln: 80, ln0: 100})), dormant: draw(Object.assign({}, base, {s: 'F', ln: 100, ln0: 100})),
              M: CC.M, dark: CC.dark, dormantBg: organCols(BADGE.Python, true).bg, dormantFg: organCols(BADGE.Python, true).fg,
              testBg: organCols(BADGE.Python, true, 1).bg, proseBg: organCols(BADGE.Markdown, true, 2).bg,
              ranks: ['src/a.py', 'tests/test_a.py', 'docs/a.md', 'tests/data.json', 'a.unknownext', 'src/a.h'].map(p => rankOf({p}, badgeOf({p})))}; }""")
    pg.close()
    assert not errs, errs
    assert got["dark"]
    bezel = tone("#3776AB", 1.28)  # spec 5.3: the organ's own bezel, tone(bg, 1.28) on the dark theme
    act = [c.lower() for c in got["active"]["strokes"]]
    assert bezel in act and got["M"].lower() in act and act.index(bezel) < len(act) - 1 - act[::-1].index(got["M"].lower()), act
    assert got["active"]["outside"] >= 20 and got["dormant"]["outside"] == 0, got
    # spec 5.1: dormant pigment is pulled toward CC.dormant by its role's rank (source 0.55, test 0.74, prose and config 0.85), glyphs by 0.34 of that
    assert got["dormantBg"].lower() == blend("#3776AB", DARK["dormant"], 0.55)
    assert got["dormantFg"].lower() == blend("#FFFFFF", DARK["dormant"], 0.34 * 0.55)
    assert got["testBg"].lower() == blend("#3776AB", DARK["dormant"], 0.74)
    assert got["proseBg"].lower() == blend("#1D63ED", DARK["dormant"], 0.85)
    assert got["ranks"] == [0, 1, 2, 2, 2, 0]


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
      const draw = (tech) => { const c = document.createElement('canvas'); c.width = 100; c.height = 80; const x = c.getContext('2d'), t = BADGE[tech];
        x.setTransform(1, 0, 0, 1, 8, 40); organ(x, {t, m: t.m, role: 'source', L: 80, H: 80 * MORPH_WR[t.m] / 2, ang: 0, sky: 1, act: false, del: false, dorm: false, mini: true});
        return x.getImageData(0, 0, 100, 80).data; };
      const py = draw('Python'), ng = draw('Angular'), ts = draw('TypeScript');
      return {pyBlue: near(py, '#3776ab'), pyYellow: near(py, '#ffd43b'), ngRed: near(ng, '#dd0031'), ngWhite: near(ng, '#ffffff'), tsBlue: near(ts, '#3178c6'), tsWhite: near(ts, '#ffffff')}; }""")
    pg.close()
    assert not errs, errs
    assert got["pyBlue"] > 100 and got["pyYellow"] > 100, got
    assert got["ngRed"] > 100 and got["ngWhite"] > 40, got
    assert got["tsBlue"] > 200 and got["tsWhite"] > 40, got


def test_the_registry_is_the_specs_table(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("() => Object.fromEntries(Object.keys(BADGE).map(k => { const b = BADGE[k]; return [k, [b.h, b.m, b.bg, b.fg, b.text || null, b.mark || null, b.half || null, b.bg2 || null]]; }))")
    pg.close()
    assert not errs, errs
    got = {k: [v[0], v[1]] + [c.upper() if isinstance(c, str) and c.startswith("#") else c for c in v[2:]] for k, v in got.items()}
    assert got == {k: list(v) for k, v in SPEC_REGISTRY.items()}


def test_every_extension_maps_as_the_spec_says(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    names = [("x/a." + e, t) for t, es in SPEC_EXT.items() for e in es.split()] + [("x/" + n, t) for n, t in SPEC_EXACT.items()]
    got = pg.evaluate("(ps) => ps.map(p => { const t = techOf({p}); return t && t.name; })", [p for p, _ in names])
    pg.close()
    assert not errs, errs
    assert dict(zip([p for p, _ in names], got)) == dict(names)


def test_an_organs_width_is_its_morphotypes_and_a_tablet_has_a_flat_base(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("src/app/a.component.ts", 100), ("b.vue", 100), ("c.rb", 100), ("d.py", 100), ("e.ts", 100), ("f.zzz", 100)]))
    got = pg.evaluate("""() => {
      const wr = Object.fromEntries(HITS.filter(g => g.t === 'l').map(g => [g.f.p, g.wr]));
      // an organ drawn from its petiole along +x: a tablet or a shield meets the petiole with a base the full width, a lance comes to a point there
      const base = (p) => { const c = document.createElement('canvas'); c.width = 48; c.height = 48; const x = c.getContext('2d'), m = morphOf({p}), H = 40 * MORPH_WR[m] / 2;
        x.setTransform(1, 0, 0, 1, 4, 24); x.beginPath(); organPath(x, m, false, 40, H, 0, 0, false);
        return [x.isPointInPath(4.5, 24 - 0.6 * H), x.isPointInPath(4.5, 24 + 0.6 * H), x.isPointInPath(4 + 39.5, 24)]; };
      return {wr, ratios: MORPH_WR, codex: base('e.ts'), shield: base('src/app/a.component.ts'), serpent: base('d.py'), lance: base('f.zzz')}; }""")
    pg.close()
    assert not errs, errs
    assert got["ratios"] == SPEC_WIDTH
    assert got["wr"] == {"src/app/a.component.ts": 0.78, "b.vue": 0.82, "c.rb": 0.76, "d.py": 0.72, "e.ts": 0.68, "f.zzz": 0.48}, got["wr"]
    assert got["codex"] == got["shield"] == got["serpent"] == [True, True, True] and got["lance"] == [False, False, True], got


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
      const te = side.tEnd || 1, [tpx, tpy] = bzTan(root, 1), [tcx, tcy] = bzTan(side, 0), [mx, my] = bzPt(side, te / 2);
      const chordMid = [side.x1 + (side.x2 - side.x1) * te / 2, side.y1 + (side.y2 - side.y1) * te / 2];
      const uMax = Math.max(...HITS.filter(g => g.t === 'l' && g.o === 'c').map(g => g.u));
      return {flare: root.wb / root.w, dot: tpx * tcx + tpy * tcy, bow: Math.hypot(mx - chordMid[0], my - chordMid[1]),
              onCurve: segd(mx, my, side), offCurve: segd(chordMid[0], chordMid[1], side), te, uMax}; }""")
    pg.close()
    assert not errs, errs
    # spec 3.6: the trunk flares to 1.35 its base width, a child leaves along its parent's end tangent, and a childless
    # shoot whose last leaf sits short of 0.94 is trimmed 0.04 past it
    assert abs(got["flare"] - 1.35) < 1e-9 and got["dot"] > 0.99 and got["bow"] > 1.0, got
    assert got["onCurve"] < 0.05 and got["offCurve"] > 0.5 * got["bow"], got
    assert got["te"] == (min(1, got["uMax"] + 0.04) if 0 < got["uMax"] < 0.94 else 1), got


def test_the_bark_is_the_brand_held_in_a_band_and_pulled_to_wood(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("() => [CC.dark, ['Python', 'Markdown', 'Rust', 'Shell', 'JSON'].map(t => [woodBark(t, true), woodBark(t, false)])]")
    pg.close()
    assert not errs, errs
    assert got[0]
    for tech, (act, dorm) in zip(["Python", "Markdown", "Rust", "Shell", "JSON"], got[1]):
        assert close(act, bark(SPEC_REGISTRY[tech][2], True)) and close(dorm, bark(SPEC_REGISTRY[tech][2], False)), (tech, act, dorm)


HULL = """(pad) => {
  const mask = (m, test, py, hull) => { const c = document.createElement('canvas'); c.width = 72; c.height = 72; const b = c.getContext('2d'), H = 40 * MORPH_WR[m] / 2;
    b.setTransform(1, 0, 0, 1, 12, 36); b.beginPath(); organPath(b, m, test, 40, H, pad, py, hull); b.fillStyle = '#000'; b.fill();
    const d = b.getImageData(0, 0, 72, 72).data, out = []; for (let i = 3; i < d.length; i += 4) out.push(d[i]); return out; };
  const out = {};
  for (const m of Object.keys(MORPH_WR)) { const th = Math.max(1.35, 0.28 * 40 * MORPH_WR[m] / 2);
    const tst = mask(m, true, pad, true), smooth = mask(m, false, pad + 0.85 * th, true), src = mask(m, false, pad, true);
    let differ = 0, wider = 0;
    for (let i = 0; i < tst.length; i++) { if (tst[i] !== smooth[i]) differ++; if (tst[i] > 127 && src[i] <= 127) wider++; }
    out[m] = [differ, wider]; }
  return out; }"""


def test_untouched_leaves_stay_opaque_and_a_tests_ring_rides_a_smooth_hull_widened_by_its_teeth(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("src/app/a.component.ts", 500), ("src/app/a.component.spec.ts", 500)]))
    got = pg.evaluate("""() => {
      const c = document.createElement('canvas'); c.width = 64; c.height = 64; const x = c.getContext('2d');
      x.fillStyle = '#00ff00'; x.fillRect(0, 0, 64, 64);
      const g = HITS.find(h => h.t === 'l' && h.f.p === 'src/app/a.component.ts');
      drawLeaf(x, Object.assign({}, g, {ax: 8, ay: 32, px: 12, py: 32, x: 28, y: 32, ang: 0, len: 32, wid: 32 * 0.78}));
      const p = x.getImageData(40, 34, 1, 1).data;
      return {active: isActive(g.f), green: p[1], alpha: p[3]}; }""")
    hulls = {pad: pg.evaluate(HULL, pad) for pad in (2.2, 3.3)}
    pg.close()
    assert not errs, errs
    # spec 5.1: an untouched organ is matte pigment at full opacity, not a see-through blade
    assert not got["active"] and got["alpha"] == 255 and got["green"] < 120, got
    # spec 4.2 and 4.3: a hull carries no teeth (a test's hull is the smooth contour) and is 0.85 of a tooth wider than
    # a source file's (a chevron's notch widens with it); the ring sits on it at pad 2.2, or 3.3 on an active leaf (spec 5.3)
    for pad, by in hulls.items():
        assert set(by) == set(SPEC_WIDTH)
        assert all(differ == 0 and wider > 0 for differ, wider in by.values()), (pad, by)

@pytest.mark.parametrize("path,name,habit,morph", [
    (".gitignore", "Config", "scale", "bract"), ("deploy/docker-compose.yml", "Docker", "scale", "bract"),
    ("web/favicon.ico", "Image", "scale", "media"), (".prettierrc", "Config", "scale", "bract"),
    ("src/app/x.component.ts", "Angular", "frond", "shield"), ("src/main.py", "Python", "broad", "serpent"),
    ("odd.zzz", None, "broad", "lance"), ("noext", None, "broad", "lance"),
])
def test_a_name_tells_technology_habit_and_morphotype(browser, tmp_path, path, name, habit, morph):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("(p) => { const t = techOf({p}); return [t && t.name, t ? t.habit : null, morphOf({p}), habitOf({p}) === HABITS[t ? t.habit : 'broad']]; }", path)
    pg.close()
    assert not errs, errs
    assert got == [name, habit if name else None, morph, True]


@pytest.mark.parametrize("path,role", [
    ("conftest.py", "test"), ("pkg/conftest.py", "test"), ("Tests/a.go", "test"), ("src/__tests__/a.js", "test"),
    ("src/a_test.py", "test"), ("src/lib/tests.rs", "test"), ("src/FooTests.cs", "test"),
    ("pkg/py.typed", "interface"), ("types/A.D.TS", "interface"), ("api/a.graphql", "interface"), ("x/a.thrift", "interface"),
    ("src/testing.py", "source"), ("src/latest/a.py", "source"),
])
def test_a_name_tells_the_role_as_the_spec_orders_it(browser, tmp_path, path, role):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("(p) => roleOf({p}).role", path)
    pg.close()
    assert not errs, errs
    assert got == role


def test_the_organ_size_adapts_to_the_authored_file_count(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("""() => { const was = DATA, out = {};
      for (const [n, extra] of [[90, 0], [91, 0], [350, 40], [351, 0]]) {
        const files = [];
        for (let i = 0; i < n; i++) files.push({p: 'f' + i + '.py', kind: 'authored', s: 'F', ln: 10, ln0: 10});
        for (let i = 0; i < extra; i++) files.push({p: 'g' + i + '.png', kind: 'data', s: 'F', ln: 0, ln0: 0});
        DATA = Object.assign({}, was, {files}); sizing(); out[n] = [LEAF_LEN_MIN, LEAF_LEN_MAX, LEAF_C]; }
      DATA = was;
      const len = (ln, kind) => leafSize({p: 'a.py', kind, ln}).len;
      out.clamp = [len(1, 'authored'), len(10000, 'authored'), len(400, 'authored'), len(400, 'data')];
      return out; }""")
    pg.close()
    assert not errs, errs
    # spec 3.2: (13.5, 42, 1.40) up to 90 authored files, (10.5, 37, 1.18) up to 350, else (8.5, 32, 1.00); other kinds do not count
    assert got["90"] == [13.5, 42, 1.40] and got["91"] == [10.5, 37, 1.18] and got["350"] == [10.5, 37, 1.18] and got["351"] == [8.5, 32, 1.00]
    assert got["clamp"] == [8.5, 32, 20, 8.5]


def test_a_pass_through_directory_keeps_the_level_and_hands_on_its_name(browser, tmp_path):  # noqa: F811
    files = ([("apps/web/src/%s.py" % n, 120) for n in "abc"] + [("apps/web/README.md", 30)]
             + [("pkg/one/%s.py" % n, 80) for n in "xyz"] + [("pkg/%s.py" % n, 40) for n in ("two", "three", "four")])
    pg, errs = opened(browser, tmp_path, grove(files))
    got = pg.evaluate("""() => Object.fromEntries(HITS.filter(g => g.t === 'b').map(g => [g.p, {pass: g.pass, eff: g.eff, label: g.label,
        ang: Math.atan2(g.y2 - g.y1, g.x2 - g.x1)}]))""")
    pg.close()
    assert not errs, errs
    # spec 3.4: at most two visible files, no twig, one child directory; the level does not count and the label runs on
    assert [got[p]["pass"] for p in ("", "apps", "apps/web", "apps/web/src", "pkg", "pkg/one")] == [False, True, True, False, False, False]
    assert [got[p]["eff"] for p in ("", "apps", "apps/web", "apps/web/src", "pkg", "pkg/one")] == [0, 1, 1, 1, 1, 2]
    assert [got[p]["label"] for p in ("apps", "apps/web", "apps/web/src", "pkg/one")] == ["apps", "apps/web", "apps/web/src", "one"]
    # nothing bends at a pass-through: a single child is fr 0, with neither tilt nor tropism
    assert abs(got["apps/web"]["ang"] - got["apps"]["ang"]) < 1e-9 and abs(got["apps/web/src"]["ang"] - got["apps"]["ang"]) < 1e-9


def _fan(items, co):
    """Spec 3.4: weights, the co-leader or leader order, and each item's fraction, the midpoint of its share of [-0.5, 0.5]."""
    for it in items:
        it["w"] = math.sqrt(max(0.5, it["breadth"])) * (0.55 + 0.45 * math.log2(2 + it["size"] / 80))
    left, right = [], []
    if co:
        for i, it in enumerate(items):
            (right if i % 2 == 0 else left).append(it)
        order = left[::-1] + right
    else:
        for i, it in enumerate(items[1:], 1):
            (right if i % 2 else left).append(it)
        order = left[::-1] + items[:1] + right
    total, acc, out = sum(it["w"] for it in order), -0.5, {}
    for it in order:
        out[it["key"]] = acc + it["w"] / total / 2
        acc += it["w"] / total
    return [it["key"] for it in order], out


@pytest.mark.parametrize("sizes,co", [([100, 45], True), ([100, 44], False), ([400, 300, 100, 50], True), ([400, 100, 90, 50], False)])
def test_two_near_equal_pillars_fork_as_co_leaders(browser, tmp_path, sizes, co):  # noqa: F811
    items = [{"key": "k%d" % i, "size": s, "breadth": 2 + i} for i, s in enumerate(sizes)]
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("""(items) => { LCACHE = new Map(); const its = items.map(it => Object.assign({}, it));
      orderItems('fan-test', its, its.reduce((a, it) => a + it.size, 0));
      const keys = its.map(it => it.key), fo = fanOrder(its.slice().sort((a, b) => b.size - a.size), %s).map(it => it.key);
      return [Object.fromEntries(its.map(it => [it.key, it.fr])), fo]; }""" % ("true" if co else "false"), items)
    pg.close()
    assert not errs, errs
    order, want = _fan(sorted(items, key=lambda it: -it["size"]), co)
    assert got[1] == order
    assert all(abs(got[0][k] - v) < 1e-12 for k, v in want.items()), (got, want)


def test_activity_follows_growth_and_state(browser, tmp_path):  # noqa: F811
    cases = [  # spec 1.2.4: active = grew or state not in {F, D}; the state key is A when the file grew
        ({"s": "F", "ln": 50, "ln0": 50, "nw": 0}, False, None), ({"s": "F", "ln": 60, "ln0": 50, "nw": 0}, True, "A"),
        ({"s": "F", "ln": 50, "ln0": 0, "nw": 0}, True, "A"), ({"s": "F", "ln": 50, "ln0": 50, "nw": 1}, True, "A"),
        ({"s": "M", "ln": 40, "ln0": 50, "nw": 0}, True, "M"), ({"s": "M", "ln": 60, "ln0": 50, "nw": 0}, True, "A"),
        ({"s": "R", "ln": 50, "ln0": 50, "nw": 0}, True, "R"), ({"s": "A", "ln": 50, "ln0": 50, "nw": 0}, True, "A"),
        ({"s": "D", "ln": 50, "ln0": 50, "nw": 0}, False, None),
    ]
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("(cs) => cs.map(c => { const f = Object.assign({p: 'a.py', kind: 'authored'}, c); return [isActive(f), isActive(f) ? stateKey(f) : null]; })",
                      [c for c, _, _ in cases])
    other = pg.evaluate("() => isActive({p: 'a.png', kind: 'data', s: 'A', ln: 0, ln0: 0, nw: 1})")
    pg.close()
    assert not errs, errs
    assert got == [[a, k] for _, a, k in cases]
    assert other is False


def test_the_hotspots_rank_by_commits_times_lines_and_break_ties_by_path(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("""() => { const was = DATA, f = (p, ch, ln, kind) => ({p, ch, ln, ln0: ln, s: 'M', kind: kind || 'authored'}), out = [];
      DATA = Object.assign({}, was, {files: [f('z.py', 2, 100), f('m.py', 4, 50), f('a.py', 1, 900), f('b.py', 5, 40), f('k.py', 2, 100), f('big.png', 9, 999, 'data'), f('c.py', 3, 10)]});
      markHotspots(); out.push(HOTLIST.map(g => g.p), [...HOT].sort());
      const many = []; for (let i = 0; i < 81; i++) many.push(f('n' + String(i).padStart(2, '0') + '.py', 2, 10));
      DATA = Object.assign({}, was, {files: many}); markHotspots(); out.push(HOTLIST.map(g => g.p));
      DATA = was; markHotspots(); return out; }""")
    pg.close()
    assert not errs, errs
    # spec 1.2.5: authored, two commits or more, by commits times lines, ties by path; the top max(3, ceil(5%)) of them
    assert got[0] == ["b.py", "k.py", "m.py"] and got[1] == ["b.py", "k.py", "m.py"]
    assert got[2] == ["n00.py", "n01.py", "n02.py", "n03.py", "n04.py"]


def test_text_on_a_leaf_reads_left_to_right_whichever_way_the_leaf_points(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, grove([("a.py", 100)]))
    got = pg.evaluate("""() => { const out = [];
      for (const p of ['src/a.ts', 'docs/a.md', 'tests/a.ts']) for (const ang of [0, 0.5, 1.4, 1.75, 2.6, Math.PI, 3.8, 4.5, 4.95, 5.6]) {
        const c = document.createElement('canvas'); c.width = 120; c.height = 120; const x = c.getContext('2d'), ft = x.fillText, mats = [];
        x.fillText = function (...a) { mats.push(x.getTransform()); return ft.apply(x, a); };
        const f = {p, kind: 'authored', s: 'M', ln: 900, ln0: 800, nw: 0};
        drawLeaf(x, {f, ax: 60, ay: 60, px: 60, py: 60, x: 60, y: 60, ang, len: 44, wid: 44 * MORPH_WR[morphOf(f)]});
        for (const m of mats) out.push([p, ang, m.a, m.a * m.d - m.b * m.c]); }
      return out; }""")
    pg.close()
    assert not errs, errs
    # spec 4.1: glyphs are drawn unmirrored and turned no more than 90 degrees, so they read left to right
    assert {p for p, *_ in got} == {"src/a.ts", "docs/a.md", "tests/a.ts"}
    assert all(a > 0 and det > 0 for _, _, a, det in got), [g for g in got if not (g[2] > 0 and g[3] > 0)]


def crowded(lines):
    return grove([("src/core/m%02d.py" % i, lines) for i in range(26)]
                 + [("src/app.py", 300), ("README.md", 60), ("docs/guide.md", 200), ("lib/a.js", 120), ("lib/b.js", 90)])


SHOOTS = "() => { const by = {}; for (const g of HITS) if (g.t === 'l') { const d = by[g.o] = by[g.o] || [0, 0]; d[0]++; if (g.sh) d[1]++; } return by; }"
RESIZE = "(ln) => { for (const f of DATA.files) if (f.p.startsWith('src/core/')) { f.ln = ln; f.ln0 = ln; } SCALE_KEPT = 0; relayout(); }"


def test_a_crowded_shoot_is_shingled_and_the_layout_never_learns_of_it(browser, tmp_path):  # noqa: F811
    read = """() => ({leaves: HITS.filter(g => g.t === 'l').map(g => ({p: g.p, o: g.o, sh: !!g.sh, da: g.da, jit: leafJitter(g.f),
        at: [g.x, g.y], base: [g.ax, g.ay], len: g.len})),
      limbs: HITS.filter(g => g.t !== 'l').map(g => [g.x1, g.y1, g.x2, g.y2, g.w, g.w2]), scale: SCALE_KEPT, cut: [...LENF].sort(),
      painted: shingleOrder(HITS.filter(g => g.t === 'l').sort((p, q) => q.len - p.len)).filter(g => g.o === 'src/core::py:0').map(g => g.u)})"""
    pg, errs = opened(browser, tmp_path, crowded(300))
    got = pg.evaluate(read)
    assert not errs, errs
    lying = [g for g in got["leaves"] if g["sh"]]
    assert {g["o"] for g in lying} == {"src/core::py:0", "src/core::py:1"} and len(lying) == 26
    assert all(abs(abs(g["da"]) - math.radians(24)) < 1e-12 for g in lying)
    assert all(abs(abs(g["da"]) - g["jit"]) < 1e-12 for g in got["leaves"] if not g["sh"])
    assert got["painted"] == sorted(got["painted"]) and len(set(got["painted"])) > 6
    page = tree_watch.static_page(crowded(300))
    assert page.count("SHINGLE_IN=1.1") == 1
    path = tmp_path / "plain.html"
    path.write_text(page.replace("SHINGLE_IN=1.1", "SHINGLE_IN=1e9"), encoding="utf-8")
    plain = browser.new_page(viewport={"width": 1280, "height": 900}, color_scheme="dark")
    plain.goto(path.as_uri())
    plain.wait_for_timeout(500)
    plain.evaluate("() => { halos = () => {}; relayout(); }")
    was = plain.evaluate(read)
    assert not any(g["sh"] for g in was["leaves"])
    assert (was["limbs"], was["scale"], was["cut"]) == (got["limbs"], got["scale"], got["cut"])
    assert [(g["p"], g["base"], g["len"]) for g in was["leaves"]] == [(g["p"], g["base"], g["len"]) for g in got["leaves"]]
    assert [g["at"] for g in was["leaves"] if g["o"] == "lib"] == [g["at"] for g in got["leaves"] if g["o"] == "lib"]
    moved = [math.hypot(a["at"][0] - b["at"][0], a["at"][1] - b["at"][1]) for a, b in zip(was["leaves"], got["leaves"]) if b["sh"]]
    assert len(moved) == 26 and all(d > 0.5 for d in moved)


def test_a_shoots_shingled_state_is_kept_between_layouts(browser, tmp_path):  # noqa: F811
    def lying(pg):
        return sorted(v[1] for k, v in pg.evaluate(SHOOTS).items() if k.startswith("src/core"))
    pg, errs = opened(browser, tmp_path, crowded(300))
    assert lying(pg) == [13, 13]
    pg.evaluate(RESIZE, 120)
    assert lying(pg) == [13, 13]
    pg.evaluate("() => { relayout(); relayout(); }")
    assert lying(pg) == [13, 13]
    pg.evaluate(RESIZE, 50)
    assert lying(pg) == [0, 0]
    pg.evaluate(RESIZE, 120)
    assert lying(pg) == [0, 0]
    pg.evaluate(RESIZE, 300)
    assert lying(pg) == [13, 13]
    fresh, errs2 = opened(browser, tmp_path, crowded(120))
    assert lying(fresh) == [0, 0]
    assert not errs and not errs2, (errs, errs2)


def test_a_change_of_focus_forgets_the_shingled_state(browser, tmp_path):  # noqa: F811
    pg, errs = opened(browser, tmp_path, crowded(300))
    pg.evaluate(RESIZE, 120)
    assert sum(v[1] for v in pg.evaluate(SHOOTS).values()) == 26
    pg.evaluate("() => { setFocus('lib'); setFocus(null); }")
    assert sum(v[1] for v in pg.evaluate(SHOOTS).values()) == 0
    assert not errs, errs
