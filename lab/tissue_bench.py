"""What Tissue costs to draw, on a real repository with its real outlines.

    python3 lab/tissue_bench.py --repo ~/src/django
    python3 lab/tissue_bench.py --repo . --dpr 2 --reps 9
    python3 lab/tissue_bench.py --repo ~/src/django --save     record Tissue's canvases before a change
    python3 lab/tissue_bench.py --repo ~/src/django --same     after it: count the pixels that differ

The workbench's static page is built for the repository exactly as `workbench.py --static` builds it
(the snapshot plus every file's outline), and opened at 1280 x 900. Timed, as medians over the reps
after one warm pass: a full relayout and the drawBase inside it, first on the bare bench, then with
the Tissue recipe from lab/strategies/tissue/strategy.json; then one paint at zoom 2, 4 and 8 centred
on the biggest leaf, which is what every frame of a pan or pinch costs. The product paints vectors
when zoomed only while the drawing holds at most VECTOR_HITS things; above that a zoomed frame is a
scaled bitmap, and the table says which.

Pre-registered (2026-11-25), before the first run, against two budgets (a relayout runs on every
snapshot change and must stay under 500 ms; a pan frame over 50 ms is visibly janky):
- django (about 7,000 leaves, above VECTOR_HITS): Tissue's relayout costs 3 to 10 times the bare
  bench's and stays under 1 s at ratio 1; its zoomed frames cost what the bare bench's do, a bitmap.
- this repository (about 200 leaves, vector zoom): a Tissue frame at zoom 8 exceeds 50 ms, where the
  bare bench's stays under 16 ms.

Measured (2026-11-25, headless Chromium in a cloud container, software canvas, medians of 5):

    repo       dpr  page     hits  relayout  drawBase  zoom 2  zoom 4  zoom 8  zoomed frame
    django       1  bench   10297   1121 ms    170 ms       0       0       0  bitmap
    django       1  tissue  10297   3475 ms   2519 ms       0       0       0  bitmap
    django       2  bench   10297   1225 ms    236 ms       0       0       0  bitmap
    django       2  tissue  10297   5685 ms   4750 ms       0       0       0  bitmap
    treespeak    1  bench     223     11 ms      2 ms    1 ms    1 ms    1 ms  vector
    treespeak    1  tissue    223     43 ms     27 ms   40 ms   13 ms   20 ms  vector
    treespeak    2  tissue    223     74 ms     48 ms   39 ms   23 ms   20 ms  vector

Both predictions failed. On django Tissue's drawBase is 15 times the bench's at ratio 1 and 20 at
ratio 2, and the relayout takes 3.5 to 5.7 s, over the 500 ms budget by seven to eleven times; pans
stay free because the frame is a bitmap. Of one 3.8 s relayout, 1.6 s was WBT.leaf (four gradients
per leaf, at fit, where no vein is drawn) and 0.6 s WBT.bend, which tests every leaf against every
limb. On this repository every Tissue frame stayed under 50 ms, so the small case is fine.

Correction (2026-11-25): at fit the veins are drawn, on every leaf of 10 device pixels or more. On
django at ratio 1 that is 1,915 of 6,950 leaves, and they hold 1.76 s of WBT.leaf's 2.0 s; the
5,035 leaves under 10 pixels, gradients and all, cost 0.22 s. Each vein is its own beginPath and
stroke, twice (shadow pass, then colour), so the cost is the number of stroke calls.

Speed work, pre-registered (2026-11-25), before any change, against django at baa7a80973 in this
container (ratio 1: relayout 4,465 ms, bend 636, leaf 1,992; ratio 2: relayout 7,012, leaf 4,591;
the bare bench 1,431 and 1,542 ms, the product's own layout, frozen and out of reach):
- bend indexes the limbs on a grid, so a leaf is tested only against limbs near it, in the same
  order: bend under 40 ms, and the canvas identical to the pixel.
- each blade path and limb rail is built once per draw, not twice: identical to the pixel.
- a leaf wholly off the canvas is not drawn: identical to the pixel, and on this repository a
  vector frame at zoom 8 drops from about 30 ms to under 20.
- a leaf's veins are batched, one path per pass and line width instead of one per vein: leaf under
  0.7 s at ratio 1 and under 1.5 s at ratio 2. This is not exact, since where two veins of the
  shadow pass (alpha 0.4) overlap they now darken once: under 1% of the canvas's pixels differ at
  fit, worst channel step under 60.
- together: django's Tissue relayout under 2.4 s at ratio 1 and under 3.5 s at ratio 2.

Measured the same day, after the changes (medians of 5; the record of every canvas taken before
any change, compared with --same):

    repo       dpr  page    first  relayout  drawBase   bend   leaf  zoom 8
    django       1  bench  1636 ms  1457 ms    213 ms
    django       1  tissue 2500 ms  2373 ms   1177 ms  30 ms  527 ms
    django       2  bench  1807 ms  1601 ms    309 ms
    django       2  tissue 3082 ms  2847 ms   1662 ms  24 ms 1062 ms
    treespeak    1  tissue   41 ms    32 ms      9 ms   0 ms    7 ms   19 ms
    treespeak    2  tissue   51 ms    57 ms     12 ms   1 ms    8 ms   21 ms

Every canvas, at fit and at zoom 4, both ratios, both repositories, identical to the pixel.
- bend: 636 to 30 ms, held. The grid's cell is 4 drawing units; at 32 a cell held hundreds of limbs
  and bend took 105 ms.
- blade and rail once per draw, and off-canvas leaves skipped: identical, held. Zoom 8 on this
  repository went from 30 to 19 ms at ratio 1, held; from 31 to 21 at ratio 2, failed by a hair.
- vein batching: failed at its premise. It saved 30 ms of 1.9 s, since the stroke calls were not the
  cost, and it moved 34 pixels by 2 steps, so it was taken out. A profile of WBT.leaf found the cost:
  1.67 s of it was WBT.mark, the brand's mark drawn in the blade's own cells, on 1,263 leaves, and
  1.54 s of that was WBT.hexes working out and jittering the six corners of every cell of the blade
  (two string hashes per corner) when only the cells inside the mark are drawn. The corners are now
  worked out only for a cell that is drawn, and a leaf's cells are kept by file, keyed by everything
  they are drawn from (size, angle, ratio, badge, role, theme), so a later relayout samples again
  only a leaf whose file or size changed: about 0.25 s of a relayout at ratio 1 on django.
- together: 4,465 to 2,373 ms at ratio 1 and 7,012 to 2,847 at ratio 2, both held. What Tissue
  adds to the bare bench went from 3.0 s to 0.9 s and from 5.5 s to 1.2 s. The 500 ms budget is
  still missed, because the bench's own relayout, the product's layout, is 1.5 s on django and is
  frozen with the look.

`first` is the first relayout after the page and recipe load, before any warm pass. The `bend` and `leaf` columns split a Tissue relayout: the time in WBT.bend and in WBT.leaf.
With --save the Tissue canvas at fit and at zoom 4 is recorded for each ratio; with --same it is
compared against that record, pixel by pixel, as lab/pixeldiff.py compares the product's.
"""

import argparse, json, pathlib, statistics as st, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from browser import OUTCOMES, launched, opened
from pixeldiff import DIFF
import tree_watch
from treespeak import Config, Tree
from workbench import build_page, outline

RECIPE = json.loads((HERE / "strategies" / "tissue" / "strategy.json").read_text(encoding="utf-8"))["recipe"]

TIME = """(reps) => {
  const inner = window.drawBase; let ms = 0; const part = {bend: 0, leaf: 0}, held = {};
  if (typeof WBT === "object" && WB.state.tissue) for (const k in part) { const f = held[k] = WBT[k];
    WBT[k] = function () { const t = performance.now(); try { return f.apply(this, arguments); } finally { part[k] += performance.now() - t; } }; }
  window.drawBase = function (b) { const t = performance.now(); try { return inner.call(this, b); } finally { ms += performance.now() - t; } };
  const out = {relayout: [], drawBase: [], bend: [], leaf: []};
  for (let i = 0; i <= reps; i++) { ms = 0; for (const k in part) part[k] = 0; const t = performance.now(); relayout();
    out.relayout.push(performance.now() - t); out.drawBase.push(ms); for (const k in part) out[k].push(part[k]); }
  window.drawBase = inner; if (typeof WBT === "object") Object.assign(WBT, held); out.first = out.relayout[0]; for (const k in out) if (k !== 'first') out[k].shift(); return out;
}"""

ZOOM = """([s, reps]) => {
  const big = HITS.filter(g => g.t === 'l').sort((p, q) => q.len - p.len)[0];
  VIEW.s = s; VIEW.x = W / 2 - big.x * s; VIEW.y = H / 2 - big.y * s;
  const out = []; for (let i = 0; i <= reps; i++) { const t = performance.now(); paint(); out.push(performance.now() - t); }
  const vector = VIEW.s > VECTOR_ZOOM && HITS.length <= VECTOR_HITS;
  VIEW.s = 1; VIEW.x = 0; VIEW.y = 0; paint(); out.shift(); return {ms: out, vector};
}"""


def page(repo, pin=False):
    cfg = Config.load(str(repo), None, None, None)
    snap = Tree(cfg).snapshot()
    if pin:
        snap["generated"] = max(f.get("mt", 0) for f in snap["files"]) + 3600
        snap["files"].sort(key=lambda f: f["p"])
    veins = outline(cfg.repo, [f["p"] for f in snap["files"]])
    where = OUTCOMES / "tissue_bench"
    where.mkdir(parents=True, exist_ok=True)
    path = where / (pathlib.Path(repo).name + ".html")
    path.write_text(build_page(tree_watch.static_page(snap), True, veins), encoding="utf-8")
    return path, len(snap["files"]), len(veins)


def shots(repo, dpr):
    return OUTCOMES / "tissue_bench" / ("%s-dpr%d" % (pathlib.Path(repo).name, dpr))


def compare(pg, where, save):
    """The Tissue canvas at fit and at zoom 4, saved under `where` or compared against what is there."""
    out = {}
    for s in (1, 4):
        if s > 1:
            pg.evaluate("""(s) => { const big = HITS.filter(g => g.t === 'l').sort((p, q) => q.len - p.len)[0];
              VIEW.s = s; VIEW.x = W / 2 - big.x * s; VIEW.y = H / 2 - big.y * s; paint(); }""", s)
        else:
            pg.evaluate("() => relayout()")
        f = where.with_name(where.name + "-zoom%d.txt" % s)
        if save:
            f.write_text(pg.evaluate("() => cv.toDataURL()"), encoding="utf-8")
        else:
            out[s] = pg.evaluate(DIFF, f.read_text(encoding="utf-8"))
    pg.evaluate("() => { VIEW.s = 1; VIEW.x = 0; VIEW.y = 0; paint(); }")
    return out


# a leaf's age is the snapshot's time less the file's, read through the wall clock, and the snapshot lists
# its files in set order, which ties in the drawing follow, so a comparison pins all three (2026-11-25)
FROZEN = "Date.now = () => 1764000000000;"


def run(browser, path, dpr, reps, recipe, check=None):
    pg, errs = opened(browser, path, dpr=dpr, init=FROZEN if check else None)
    if recipe:
        pg.evaluate("(r) => WB.applyRecipe(r)", recipe)
        pg.wait_for_timeout(100)
    t = pg.evaluate(TIME, reps)
    hits = pg.evaluate("() => HITS.length")
    zoom = {s: pg.evaluate(ZOOM, [s, reps]) for s in (2, 4, 8)}
    same = compare(pg, *check) if check else None
    pg.close()
    if errs:
        raise SystemExit(errs[0])
    return {"first": t["first"], "relayout": st.median(t["relayout"]), "drawBase": st.median(t["drawBase"]), "hits": hits,
            "zoom": {s: st.median(z["ms"]) for s, z in zoom.items()}, "vector": zoom[8]["vector"],
            "bend": st.median(t["bend"]), "leaf": st.median(t["leaf"]), "same": same}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dpr", type=int, action="append")
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--save", action="store_true", help="record Tissue's canvases as the baseline")
    ap.add_argument("--same", action="store_true", help="compare Tissue's canvases against the baseline")
    args = ap.parse_args()
    repo = pathlib.Path(args.repo).expanduser().resolve()
    path, files, outlined = page(repo, args.save or args.same)
    print("%s: %d files, %d outlined" % (repo.name, files, outlined))
    print("%-6s%-8s%7s%11s%11s%10s%9s%9s%9s%9s%9s   %s" % ("dpr", "page", "hits", "first", "relayout", "drawBase", "bend", "leaf",
                                                    "zoom 2", "zoom 4", "zoom 8", "zoomed frame"))
    differ = False
    with launched() as browser:
        for dpr in args.dpr or [1, 2]:
            for label, recipe in (("bench", None), ("tissue", RECIPE)):
                check = (shots(repo, dpr), args.save) if recipe and (args.save or args.same) else None
                r = run(browser, path, dpr, args.reps, recipe, check)
                print("%-6d%-8s%7d%9.0f ms%9.0f ms%7.0f ms%6.0f ms%6.0f ms%6.0f ms%6.0f ms%6.0f ms   %s" % (dpr, label, r["hits"], r["first"], r["relayout"],
                      r["drawBase"], r["bend"], r["leaf"], r["zoom"][2], r["zoom"][4], r["zoom"][8], "vector" if r["vector"] else "bitmap"))
                for s, d in sorted((r["same"] or {}).items()):
                    differ = differ or not d["same"]
                    print("      zoom %d: %s" % (s, "same" if d["same"] else "%d pixels differ of %d, worst channel step %d"
                                                  % (d["pixels"], d["size"][0] * d["size"][1], d["worst"])))
    if differ:
        sys.exit(1)


if __name__ == "__main__":
    main()
