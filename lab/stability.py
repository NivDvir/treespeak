"""Measure what a day's work does to the drawing: the lawfulness precondition, in numbers.

    python3 lab/stability.py                every corpus snapshot
    python3 lab/stability.py --repo gin     one of them
    python3 lab/stability.py --tissue       the same on the workbench page with the Tissue recipe applied
    python3 lab/stability.py --day          thirty new files, and which leaves change their shingled state

For each snapshot the page is laid out, then one 120-line file is added to the busiest
directory (the one holding the most files) and the page is laid out again as the live page
would be, with the order cache warm. Every leaf that was there before is matched by path and
its move in canvas pixels is read; the share that moved more than 2 px and the median move are
printed, and so is the share of limb segments whose direction turned by more than one degree.
A second layout with nothing changed must move nothing at all: that is the fixed-point check,
and the tool exits 1 if it fails.

Measured first on the golden-angle fan of 0.5.16, as the baseline: moved>2 px django 1.4%,
express 9.9%, flask 0.0%, gin 4.6%, react 0.5%, requests 12.8%; limbs turned express 11.6%,
gin 5.6%, the rest 0%. A first proportional fan, whose sectors were re-proportioned whenever
a sibling appeared, moved 100% of express and 87% of gin and turned 44% of gin's limbs: one
new twig re-cut every sector of its fan, and the fan's leader could change hands.

With the place cached by key, a known child kept its place and no limb turned anywhere, but a
newcomer that took the widest gap landed between gin's two biggest twigs, the foliage
repulsion re-cut their lengths, the fit rescaled the drawing and 100% of gin's leaves moved
by a median 35 px.

Pre-registered (2026-10-09) for the fan as built, where each child's place is a fraction of
the spread cached by key, a known child keeps its place, a newcomer takes the fan's outer
edge on the side with fewer children, and the fan is recomputed only when the directory's
lines change by a tenth: no limb turns by a degree or more on any corpus repository; leaves
moved more than 2 px stay under 15% everywhere and under 5% on django and react; the median
move stays under 1 px; and relayout stays a fixed point.

Measured with the newcomer at the edge: identical to the widest gap on gin, 100% and 35 px,
because the fan was never the cause there. The newcomer's foliage changed the order in which
the foliage repulsion settles the two big `go` twigs, one of them grew, the fit shrank the
whole drawing by 7% and every leaf moved with it. So the scale is kept between layouts: the
fit is computed afresh each time, the drawing is placed at 92% of it, and the previous scale
is kept while it still fits and is not under 78% of the fit. Pre-registered for that: gin's
share drops under 25% (the two `go` twigs' leaves and the newcomer's neighbours), every other
repository stays where it was or lower, no limb turns, relayout stays a fixed point.

With --tissue the page is the workbench's, the recipe in lab/strategies/tissue/strategy.json is
applied, and the leaves are read after the draw, since Tissue bends each limb from its parent's
tangent and carries its leaves onto the curve. Pre-registered (2026-11-25): relayout stays a fixed
point, no limb turns, and the share of leaves moved more than 2 px is within one point of the
product's on every corpus repository, because a bend is a function of limb ends the layout already
keeps still.

Measured the same day, the workbench page with nothing applied as the baseline (its canvas is
smaller than the product's, so its numbers are its own), then Tissue alone, then the full recipe:

    moved>2 px    django  express  flask    gin  react  requests
    bench bare      4.0%     0.0%   0.0%  15.4%   3.2%     10.4%
    Tissue alone    3.9%     0.0%   0.0%  15.4%   3.0%     11.2%
    recipe          3.8%     0.0%   0.0%  100%    3.0%     11.2%

Fixed point everywhere, no limb turned, and Tissue alone within a point of the bare bench: the
prediction held. The recipe's 100% on gin is its `fit: centre`, not the tissue: centred on its own
box, the drawing slides by a median 3.4 px whenever a newcomer widens the box. `pad` and `TRUNK_W`
alone leave gin at 15.4%.

With --day thirty files are added one at a time, three rounds of 40, 120 and 400 lines over the ten
busiest directories, and after each the leaves whose shoot went into or out of the shingled state
(1.0.3) are counted. The tool exits 1 if any leaf changes state twice. A first shingle, which
decided a shoot afresh at every layout from how its leaves collided and moved them along the limb,
moved 15.2% of requests on one new file, over the bound above. Pre-registered (2026-12-11) for the
shingle as built, where the stagger and the fit read each leaf where its habit puts it, a shoot is
measured before the stagger cuts it, and its state is kept between layouts (in above 1.1, out
under 0.9): on one new file every number is 1.0.2's, because the layout is 1.0.2's; no shoot
changes state on it; and over the day no leaf changes state twice.

Measured the same day: moved>2 px django 0.6%, express 10.8%, flask 0.0%, gin 0.0%, react 4.9%,
requests 6.4%, each equal to 1.0.2; no leaf changed state; no limb turned; fixed point everywhere.
Over the day no leaf changed twice; express's `test` shoot went in once (23 leaves), flask's
`tests` filled past the leaf cap and its two shoots came out shingled (24 leaves), the other four
changed nothing. Leaves lying shingled at rest: django 966 of 6,935, express 47 of 213, flask 53
of 230, gin 55 of 130, react 4,324 of 6,552, requests 0 of 125.
"""

import argparse, json, pathlib, statistics as st, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from browser import OUTCOMES, launched, opened, page_file, snapshots
import tree_watch
from workbench import build_page

RECIPE = json.loads((HERE / "strategies" / "tissue" / "strategy.json").read_text(encoding="utf-8"))["recipe"]

LEAVES = """() => Object.fromEntries(HITS.filter(g => g.t === 'l').map(g => [g.p, [g.x, g.y]]))"""
LIMBS = """() => Object.fromEntries(HITS.filter(g => g.t === 'b').map(g => [g.p, Math.atan2(g.y2 - g.y1, g.x2 - g.x1)]))"""
BUSIEST = """() => { const by = {}; for (const f of DATA.files) { const d = f.p.split('/').slice(0, -1).join('/'); by[d] = (by[d] || 0) + 1; }
  return Object.keys(by).sort((a, b) => by[b] - by[a] || (a < b ? -1 : 1))[0]; }"""
BUSY = """(n) => { const by = {}; for (const f of DATA.files) { const d = f.p.split('/').slice(0, -1).join('/'); by[d] = (by[d] || 0) + 1; }
  return Object.keys(by).sort((a, b) => by[b] - by[a] || (a < b ? -1 : 1)).slice(0, n); }"""
LYING = """() => Object.fromEntries(HITS.filter(g => g.t === 'l').map(g => [g.p, g.sh ? 1 : 0]))"""
GROW = """([dir, name, ln]) => { DATA.files.push({p: (dir ? dir + '/' : '') + name, s: 'A', t: DATA.generated, n: 1, m: '', mt: DATA.generated, ln, ln0: 0, ch: 1, kind: 'authored'}); relayout(); }"""
ADD = """(dir) => { const p = (dir ? dir + '/' : '') + 'zz_added_today.py';
  DATA.files.push({p, s: 'A', t: DATA.generated, n: 1, m: '', mt: DATA.generated, ln: 120, ln0: 0, ch: 1, kind: 'authored'}); relayout(); return p; }"""


def moves(before, after):
    out = []
    for p, (x, y) in before.items():
        if p in after:
            out.append(((after[p][0] - x) ** 2 + (after[p][1] - y) ** 2) ** 0.5)
    return out


def turns(before, after):
    out = []
    for p, a in before.items():
        if p in after:
            d = abs(after[p] - a) % 6.283185307179586
            out.append(min(d, 6.283185307179586 - d) * 180 / 3.141592653589793)
    return out


def tissue_file(snap, where, name):
    where.mkdir(parents=True, exist_ok=True)
    path = where / (name + "-tissue.html")
    path.write_text(build_page(tree_watch.static_page(snap), True), encoding="utf-8")
    return path


def measure(browser, name, snap, tissue=False):
    path = (tissue_file if tissue else page_file)(snap, OUTCOMES / "stability", name)
    pg, errs = opened(browser, path)
    if tissue:
        pg.evaluate("(r) => WB.applyRecipe(r)", RECIPE)
    pg.evaluate("() => relayout()")
    leaves0, limbs0 = pg.evaluate(LEAVES), pg.evaluate(LIMBS)
    pg.evaluate("() => relayout()")
    fixed = pg.evaluate(LEAVES) == leaves0 and pg.evaluate(LIMBS) == limbs0
    busiest = pg.evaluate(BUSIEST)
    pg.evaluate(ADD, busiest)
    leaves1, limbs1 = pg.evaluate(LEAVES), pg.evaluate(LIMBS)
    pg.close()
    if errs:
        raise SystemExit("%s: %s" % (name, errs[0]))
    mv, tn = moves(leaves0, leaves1), turns(limbs0, limbs1)
    return {"n": len(mv), "moved": sum(1 for d in mv if d > 2) / max(1, len(mv)), "median": st.median(mv) if mv else 0.0,
            "limbs": len(tn), "turned": sum(1 for d in tn if d >= 1) / max(1, len(tn)), "fixed": fixed, "busiest": busiest or "/"}


def day(browser, name, snap):
    pg, errs = opened(browser, page_file(snap, OUTCOMES / "stability", name))
    pg.evaluate("() => relayout()")
    was, per, steps = pg.evaluate(LYING), {}, 0
    rest = sum(was.values())
    for rnd, ln in enumerate((40, 120, 400)):
        for d in pg.evaluate(BUSY, 10):
            pg.evaluate(GROW, [d, "zz_day_%d.py" % rnd, ln])
            now, steps = pg.evaluate(LYING), steps + 1
            for p, lying in now.items():
                if p in was and was[p] != lying:
                    per[p] = per.get(p, 0) + 1
            was = now
    pg.close()
    if errs:
        raise SystemExit("%s: %s" % (name, errs[0]))
    return {"n": len(was), "rest": rest, "steps": steps, "once": len(per), "again": sum(1 for n in per.values() if n > 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo")
    ap.add_argument("--tissue", action="store_true")
    ap.add_argument("--day", action="store_true")
    args = ap.parse_args()
    ok = True
    if args.day:
        print("%-10s%7s%9s%7s%15s%15s" % ("repo", "leaves", "shingled", "files", "changed state", "changed twice"))
        with launched() as browser:
            for name, snap in snapshots(args.repo):
                r = day(browser, name, snap)
                ok = ok and not r["again"]
                print("%-10s%7d%9d%7d%15d%15d" % (name, r["n"], r["rest"], r["steps"], r["once"], r["again"]))
        print("\nno leaf changed its shingled state twice" if ok else "\na leaf changed its shingled state twice in one day")
        sys.exit(0 if ok else 1)
    print("%-10s%7s%9s%10s%8s%9s   %s" % ("repo", "leaves", "moved>2", "median px", "limbs", "turned", "busiest directory"))
    with launched() as browser:
        for name, snap in snapshots(args.repo):
            r = measure(browser, name, snap, args.tissue)
            ok = ok and r["fixed"]
            print("%-10s%7d%8.1f%%%9.2f%8d%8.1f%%   %s%s" % (name, r["n"], 100 * r["moved"], r["median"], r["limbs"], 100 * r["turned"],
                                                           r["busiest"], "" if r["fixed"] else "   NOT A FIXED POINT"))
    print("\nrelayout is a fixed point on every snapshot" if ok else "\nrelayout moved something with nothing changed")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
