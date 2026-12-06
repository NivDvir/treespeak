"""Gate E — eight leaf outlines, told apart by rendering, not by assertion.

    python3 lab/gate_e.py                 each corpus repository's canopy scale, the matrix at the corpus median
    python3 lab/gate_e.py --scale 20      one scale in CSS pixels, the full pairwise table
    python3 lab/gate_e.py --scan          8 to 34 px in steps of 2: the smallest scale where all 28 pairs clear the bar
    python3 lab/gate_e.py --habits        the six foliage habits, a twelve-leaf twig each, at the corpus scale
    python3 lab/gate_e.py --roles         source, header and test blades per habit, at the focus scales 16 and 34 px
    python3 lab/gate_e.py --dpr 2

Stage E moves language out of colour and into form: an outline has no palette ceiling, and
the lab now draws eight (lab/workbench/apply.js, WB.paths): lens, ellipse, needle, drop, oak,
heart, maple, serrate. Gate E (PLAN.md): eight outlines distinguishable at the canopy scale the
corpus actually produces, tested by rendering and pixel comparison.

Each blade is drawn as WB.frame draws it — the fill and the one-pixel stroke, the petiole left
out — at a given length with the product's width ratio, on a canvas of its own, and the inked
pixels (alpha above zero) are read back. Two outlines are compared by the Jaccard distance of
their ink: the pixels in one and not the other, over the pixels in either. 0 is the same
picture; 1 shares nothing.

The canopy scale is measured, not chosen: the product draws each corpus repository at 1280×900
and the median leaf length after fitBox, in CSS pixels, is that repository's scale. The gate's
scale is the median of the six.

Pre-registered (2026-10-07): PASS at a scale when every one of the 28 pairs is at least 0.25
apart. Predicted: django and react clamp at the 8 px floor, where the closest pairs (lens
against ellipse, lens against serrate) fall under 0.15 and the gate fails; the four smaller
repositories draw leaves of 15 px and more; the corpus median lands between 12 and 25 px, and
the gate passes there with its closest pair near 0.3.

Gate E′ — the habit, not the outline (Niv's word, 2026-10-08). The outline failed at 8 px, so the
product carries technology as foliage habit instead: how a leaf sits on its twig — angle, width,
petiole, spacing, opposite pairs — which is a texture over the twig and does not need the leaf
itself to be readable. `--habits` draws a twelve-leaf twig per habit with the product's own
placeLeaves and drawLeaf, every leaf at the given length, and compares the twigs pairwise by the
same Jaccard distance over a common canvas.

Pre-registered (2026-10-08): PASS at 8 px when all 15 pairs of habits are at least 0.25 apart.
Predicted: every pair clears it, the closest being broad against paired, two habits that share
the width and nearly the angle, near 0.35; needle against scale, both hugging the twig, next.

Roles (Niv's word, 2026-10-08): within a technology a file's role shows on the blade — a header
or declaration is flat-sided, a test is toothed, a source file is the habit's whole leaf. That
has to be read when a limb is focused, where leaves reach 16 to 34 px, not at the 8 px of the
whole tree. `--roles` draws one leaf per role per habit, the product's own leafPath with the
habit's width, and compares the roles pairwise by the same Jaccard distance.

Pre-registered: PASS at 34 px when every role pair in every habit is at least 0.25 apart.
Predicted: at 34 px every pair clears it; at 16 px the needle habit fails on source against
test, because teeth of a third of a 1.3 px half-width do not survive rasterisation, and every
other habit clears it.

First run (2026-10-08): FAIL at both scales — needle source against interface 0.08 at 16 px (a
flat side on a 1.3 px half-width is no side), needle source against test 0.20 at 34 px, droop
source against test 0.24 at 16 px. Two changes, then a second run: the needle ratio goes from
0.16 to 0.22, still a needle at 8 px, and a tooth is never under 1.6 px. Predicted for the
second run: 34 px clears everywhere, the needle pairs at 0.3 or more; at 16 px the needle
source against interface pair stays the closest, near 0.25.

Third run (2026-10-08), the branded blade: a known technology's leaf is leafPath at twice the
lens's half-width (the lens's curve only reaches half its control offset), flat side and
teeth in the same proportion, so `--roles` now measures both. Predicted: the branded blade
clears every pair at both scales, the needle source against interface at 16 px included,
because its half-width is 3.5 px where the lens's was 1.8.

Since 1.0.0 (2026-12-06) a leaf is an organ, and an interface is a blueprint lower chamber inside
the contour rather than a flat side, so a mask of the outline no longer carries it. `--roles`
draws each role with the product's own organ() and counts, over the pixels either organ inks, the
share where the two differ by more than 24 in any channel; `brand` is the file's own morphotype
against the unknown technology's lance.
"""

import argparse, itertools, pathlib, statistics as st, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from browser import OUTCOMES, launched, opened, page_file, snapshots
import workbench
import tree_watch

BLADES = ("lens", "ellipse", "needle", "drop", "oak", "heart", "maple", "serrate")
HABITS = ("broad", "needle", "paired", "frond", "scale", "droop")
HABIT_EXT = {"broad": "py", "needle": "rs", "paired": "java", "frond": "ts", "scale": "json", "droop": "md"}
BAR = 0.25
EMPTY = {"generated": 0, "start": 0, "tracked": 0, "start_tracked": 0, "changed": 0,
         "files": [], "name": "gate-e", "cfg": {"leaf_cap": 24, "warn_lines": 400}}

LENGTHS = "() => HITS.filter(g => g.t === 'l').map(g => g.len)"

# one canvas per blade, the same transform the product applies to a leaf, the ink read back as a mask
INK = """(spec) => {
  const [names, len, ratio, dpr] = spec, out = {};
  const W = Math.ceil(len + 12), H = Math.ceil(Math.max(12, len * ratio * 1.6 + 12));
  for (const name of names) {
    const c = document.createElement('canvas'); c.width = W * dpr; c.height = H * dpr;
    const b = c.getContext('2d'); b.setTransform(dpr, 0, 0, dpr, 0, 0); b.translate(6, H / 2);
    b.fillStyle = '#000'; b.strokeStyle = '#000'; b.lineWidth = 1;
    WB.paths[name](b, len, len * ratio / 2, 0, 0); b.fill(); b.stroke();
    const d = b.getImageData(0, 0, c.width, c.height).data, m = [];
    for (let i = 3; i < d.length; i += 4) m.push(d[i] > 0 ? 1 : 0);
    out[name] = m;
  }
  const pairs = {};
  for (let i = 0; i < names.length; i++) for (let j = i + 1; j < names.length; j++) {
    const a = out[names[i]], c2 = out[names[j]]; let either = 0, one = 0;
    for (let k = 0; k < a.length; k++) { if (a[k] || c2[k]) either++; if (a[k] !== c2[k]) one++; }
    pairs[names[i] + '|' + names[j]] = either ? one / either : 0;
  }
  return {pairs, ink: Object.fromEntries(names.map(n => [n, out[n].reduce((s, v) => s + v, 0)]))};
}"""


# a twig per habit, laid by the product's own placement with the twig along +x, drawn by its own
# drawLeaf on one common canvas, the ink read back as a mask
TWIG = """(spec) => {
  const [habits, exts, len, dpr, n] = spec, out = {};
  const twigs = {};
  let W = 0, H = 0;
  for (const hb of habits) {
    const files = [];
    for (let i = 0; i < n; i++) files.push({p: 'twig/f' + i + '.' + exts[hb], s: 'F', kind: 'authored', ln: len * len, ln0: len * len, mt: 0, t: 0, ch: 0, m: '', n: 1});
    const hits = [], L = Math.max(10, leafZoneNeed(files, 1) / (1 - LEAF_ZONE_START));
    placeLeaves(files, 0, 0, 0, L, hits, 1, 'twig');
    for (const g of hits) { g.wid = g.len * g.wr; g.r = Math.max(g.len, g.wid) / 2; W = Math.max(W, g.x + g.r, g.ax, L); H = Math.max(H, Math.abs(g.y) + g.r); }
    twigs[hb] = {hits, L};
  }
  W = Math.ceil(W + 8); H = Math.ceil(2 * H + 8);
  for (const hb of habits) {
    const c = document.createElement('canvas'); c.width = W * dpr; c.height = H * dpr;
    const b = c.getContext('2d'); b.setTransform(dpr, 0, 0, dpr, 4, H / 2);
    b.strokeStyle = '#000'; b.lineWidth = 1; b.beginPath(); b.moveTo(0, 0); b.lineTo(twigs[hb].L, 0); b.stroke();
    const was = {}; for (const k in CC) was[k] = CC[k]; for (const k in CC) CC[k] = '#000';
    for (const g of twigs[hb].hits) drawLeaf(b, g);
    for (const k in was) CC[k] = was[k];
    const d = b.getImageData(0, 0, c.width, c.height).data, m = [];
    for (let i = 3; i < d.length; i += 4) m.push(d[i] > 0 ? 1 : 0);
    out[hb] = m;
  }
  const pairs = {};
  for (let i = 0; i < habits.length; i++) for (let j = i + 1; j < habits.length; j++) {
    const a = out[habits[i]], c2 = out[habits[j]]; let either = 0, one = 0;
    for (let k = 0; k < a.length; k++) { if (a[k] || c2[k]) either++; if (a[k] !== c2[k]) one++; }
    pairs[habits[i] + '|' + habits[j]] = either ? one / either : 0;
  }
  return {pairs, ink: Object.fromEntries(habits.map(h => [h, out[h].reduce((s, v) => s + v, 0)])), size: [W, H]};
}"""


ROLE_FILES = {"source": "x/a.%s", "interface": None, "test": "tests/a.%s"}
ROLE_IFACE = {"broad": "x/a.pyi", "needle": "x/a.h", "frond": "x/a.d.ts", "scale": "x/a.proto"}

ROLES = """(spec) => {
  const [habits, exts, iface, len, dpr, brand] = spec, out = {};
  for (const hb of habits) {
    const files = {source: 'x/a.' + exts[hb], test: 'tests/a.' + exts[hb]};
    if (iface[hb]) files.interface = iface[hb];
    const wr = p => { const m = brand ? morphOf({p}) : 'lance'; return m === 'lance' ? LEAF_WID_RATIO : MORPH_WR[m]; };
    const W = Math.ceil(len + 16), H = Math.ceil(Math.max(12, len * 0.82 * 1.5 + 14)), pics = {};
    for (const role in files) {
      const c = document.createElement('canvas'); c.width = W * dpr; c.height = H * dpr;
      const b = c.getContext('2d'); b.setTransform(dpr, 0, 0, dpr, 8 * dpr, H / 2 * dpr);
      const f = {p: files[role], s: 'F', kind: 'authored', ln: 100, ln0: 100, nw: 0}, o = organOf(f, len, len * wr(f.p) / 2, 0);
      if (!brand) { o.t = null; o.m = 'lance'; }
      organ(b, o);
      pics[role] = b.getImageData(0, 0, c.width, c.height).data;
    }
    const pairs = {}, roles = Object.keys(pics);
    for (let i = 0; i < roles.length; i++) for (let j = i + 1; j < roles.length; j++) {
      const a = pics[roles[i]], c2 = pics[roles[j]]; let either = 0, one = 0;
      for (let k = 0; k < a.length; k += 4) {
        if (!a[k + 3] && !c2[k + 3]) continue; either++;
        if (Math.max(Math.abs(a[k] - c2[k]), Math.abs(a[k + 1] - c2[k + 1]), Math.abs(a[k + 2] - c2[k + 2]), Math.abs(a[k + 3] - c2[k + 3])) > 24) one++; }
      pairs[roles[i] + '|' + roles[j]] = either ? one / either : 0;
    }
    out[hb] = pairs;
  }
  return out;
}"""


def role_report(browser, scale, dpr, brand=False):
    page = workbench.build_page(tree_watch.static_page(EMPTY), True)
    where = OUTCOMES / "gate_e"
    where.mkdir(parents=True, exist_ok=True)
    path = where / "roles.html"
    path.write_text(page, encoding="utf-8")
    pg, errs = opened(browser, path, dpr)
    pg.evaluate("() => relayout()")
    got = pg.evaluate(ROLES, [list(HABITS), HABIT_EXT, ROLE_IFACE, scale, dpr, brand])
    pg.close()
    if errs:
        raise SystemExit("roles: %s" % errs[0])
    print("scale %.1f px, %s   share of differing pixels between the organs of two roles, per habit"
          % (scale, "the technology's own organ" if brand else "the unknown technology's lance"))
    print("%-8s%18s%20s%20s" % ("habit", "source / test", "source / interface", "interface / test"))
    short = []
    for hb in HABITS:
        pairs = got[hb]
        cells = []
        for key in ("source|test", "source|interface", "interface|test"):
            v = pairs.get(key, pairs.get("|".join(key.split("|")[::-1])))
            cells.append("%s" % ("-" if v is None else "%.2f" % v))
            if v is not None and v < BAR:
                short.append("%s %s" % (hb, key.replace("|", "/")))
        print("%-8s%18s%20s%20s" % (hb, *cells))
    print("GATE E″ at %.1f px  %s — every role pair at least %.2f apart%s\n"
          % (scale, "PASS" if not short else "FAIL", BAR, ("; short: " + ", ".join(short)) if short else ""))


def habit_matrix(browser, scale, dpr, leaves=12):
    page = workbench.build_page(tree_watch.static_page(EMPTY), True)
    where = OUTCOMES / "gate_e"
    where.mkdir(parents=True, exist_ok=True)
    path = where / "habits.html"
    path.write_text(page, encoding="utf-8")
    pg, errs = opened(browser, path, dpr)
    pg.evaluate("() => relayout()")
    got = pg.evaluate(TWIG, [list(HABITS), HABIT_EXT, scale, dpr, leaves])
    pg.close()
    if errs:
        raise SystemExit("habits: %s" % errs[0])
    return got


def habit_report(scale, got):
    pairs = got["pairs"]
    print("scale %.1f px, twelve leaves a twig, canvas %dx%d  ink: %s"
          % (scale, got["size"][0], got["size"][1], "  ".join("%s %d" % kv for kv in got["ink"].items())))
    print("%-8s" % "" + "".join("%8s" % h for h in HABITS))
    for a in HABITS:
        row = []
        for b in HABITS:
            if a == b:
                row.append("%8s" % "-")
            else:
                k = a + "|" + b if HABITS.index(a) < HABITS.index(b) else b + "|" + a
                row.append("%8.2f" % pairs[k])
        print("%-8s%s" % (a, "".join(row)))
    low = min(pairs.items(), key=lambda kv: kv[1])
    short = [k for k, v in pairs.items() if v < BAR]
    print("closest pair %s at %.2f; %d of %d pairs under %.2f%s"
          % (low[0].replace("|", " / "), low[1], len(short), len(pairs), BAR,
             (": " + ", ".join(k.replace("|", "/") for k in short)) if short else ""))
    print("GATE E′ at %.1f px  %s — six habits told apart on a twig, bar %.2f" % (scale, "PASS" if not short else "FAIL", BAR))
    return not short


def scales(browser):
    out = {}
    for name, snap in snapshots():
        path = page_file(snap, OUTCOMES / "gate_e", name)
        pg, errs = opened(browser, path)
        pg.evaluate("() => relayout()")
        lens = pg.evaluate(LENGTHS)
        pg.close()
        if errs:
            raise SystemExit("%s: %s" % (name, errs[0]))
        q = st.quantiles(lens, n=4) if len(lens) > 3 else [lens[0]] * 3
        out[name] = {"n": len(lens), "q1": q[0], "median": st.median(lens), "q3": q[2]}
    return out


def matrix(browser, scale, dpr, ratio):
    page = workbench.build_page(tree_watch.static_page(EMPTY), True)
    where = OUTCOMES / "gate_e"
    where.mkdir(parents=True, exist_ok=True)
    path = where / "blades.html"
    path.write_text(page, encoding="utf-8")
    pg, errs = opened(browser, path, dpr)
    got = pg.evaluate(INK, [list(BLADES), scale, ratio, dpr])
    pg.close()
    if errs:
        raise SystemExit("blades: %s" % errs[0])
    return got


def report(scale, got, verdict=True):
    pairs = got["pairs"]
    print("\nscale %.1f px  ink per blade: %s" % (scale, "  ".join("%s %d" % kv for kv in got["ink"].items())))
    print("%-9s" % "" + "".join("%9s" % b for b in BLADES))
    for a in BLADES:
        row = []
        for b in BLADES:
            if a == b:
                row.append("%9s" % "-")
            else:
                k = a + "|" + b if BLADES.index(a) < BLADES.index(b) else b + "|" + a
                row.append("%9.2f" % pairs[k])
        print("%-9s%s" % (a, "".join(row)))
    low = min(pairs.items(), key=lambda kv: kv[1])
    short = sorted((k for k, v in pairs.items() if v < BAR), key=lambda k: pairs[k])
    print("closest pair %s at %.2f; %d of %d pairs under %.2f%s"
          % (low[0].replace("|", " / "), low[1], len(short), len(pairs), BAR,
             (": " + ", ".join(k.replace("|", "/") for k in short[:6])) if short else ""))
    if verdict:
        print("GATE E at %.1f px  %s" % (scale, "PASS" if not short else "FAIL"))
    return not short


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", type=float)
    ap.add_argument("--scan", action="store_true")
    ap.add_argument("--habits", action="store_true")
    ap.add_argument("--roles", action="store_true")
    ap.add_argument("--dpr", type=int, default=1)
    args = ap.parse_args()
    ratio = float(workbench.re.search(r"LEAF_WID_RATIO=([0-9.]+)",
                                      pathlib.Path(tree_watch.PAGE_PATH).read_text(encoding="utf-8")).group(1))
    with launched() as browser:
        if args.habits:
            for scale in ((args.scale,) if args.scale else (8.0, 16.0)):
                habit_report(scale, habit_matrix(browser, scale, args.dpr))
                print()
            return
        if args.roles:
            for scale in ((args.scale,) if args.scale else (16.0, 34.0)):
                for brand in (False, True):
                    role_report(browser, scale, args.dpr, brand)
            return
        if args.scale:
            report(args.scale, matrix(browser, args.scale, args.dpr, ratio))
            return
        if args.scan:
            print("%-7s%9s%8s   %s" % ("px", "closest", "short", "the pair"))
            first = None
            for scale in range(8, 36, 2):
                pairs = matrix(browser, scale, args.dpr, ratio)["pairs"]
                low = min(pairs.items(), key=lambda kv: kv[1])
                short = sum(1 for v in pairs.values() if v < BAR)
                if first is None and not short:
                    first = scale
                print("%-7d%9.2f%8d   %s" % (scale, low[1], short, low[0].replace("|", " / ")))
            print("\nall 28 pairs clear %.2f from %s px%s" % (BAR, first if first else "no scale up to 34",
                  "; the product clamps leaves between 8 and 34 px" if first else ""))
            return
        sc = scales(browser)
        print("%-10s%7s%8s%9s%8s" % ("repo", "leaves", "q1 px", "median", "q3 px"))
        for name in sorted(sc, key=lambda n: sc[n]["median"]):
            s = sc[name]
            print("%-10s%7d%8.1f%9.1f%8.1f" % (name, s["n"], s["q1"], s["median"], s["q3"]))
        gate = st.median(s["median"] for s in sc.values())
        print("\nthe corpus median of the per-repository medians is %.1f px" % gate)
        for name in sorted(sc, key=lambda n: sc[n]["median"]):
            report(sc[name]["median"], matrix(browser, sc[name]["median"], args.dpr, ratio), verdict=False)
        ok = report(gate, matrix(browser, gate, args.dpr, ratio), verdict=False)
        print("\nGATE E  %s — every pair at least %.2f apart at the corpus's own canopy scale, %.1f px"
              % ("PASS" if ok else "FAIL", BAR, gate))


if __name__ == "__main__":
    main()
