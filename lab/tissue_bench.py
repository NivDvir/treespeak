"""What Tissue costs to draw, on a real repository with its real outlines.

    python3 lab/tissue_bench.py --repo ~/src/django
    python3 lab/tissue_bench.py --repo . --dpr 2 --reps 9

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
"""

import argparse, json, pathlib, statistics as st, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from browser import OUTCOMES, launched, opened
import tree_watch
from treespeak import Config, Tree
from workbench import build_page, outline

RECIPE = json.loads((HERE / "strategies" / "tissue" / "strategy.json").read_text(encoding="utf-8"))["recipe"]

TIME = """(reps) => {
  const inner = window.drawBase; let ms = 0;
  window.drawBase = function (b) { const t = performance.now(); try { return inner.call(this, b); } finally { ms += performance.now() - t; } };
  const out = {relayout: [], drawBase: []};
  for (let i = 0; i <= reps; i++) { ms = 0; const t = performance.now(); relayout(); out.relayout.push(performance.now() - t); out.drawBase.push(ms); }
  window.drawBase = inner; out.relayout.shift(); out.drawBase.shift(); return out;
}"""

ZOOM = """([s, reps]) => {
  const big = HITS.filter(g => g.t === 'l').sort((p, q) => q.len - p.len)[0];
  VIEW.s = s; VIEW.x = W / 2 - big.x * s; VIEW.y = H / 2 - big.y * s;
  const out = []; for (let i = 0; i <= reps; i++) { const t = performance.now(); paint(); out.push(performance.now() - t); }
  const vector = VIEW.s > VECTOR_ZOOM && HITS.length <= VECTOR_HITS;
  VIEW.s = 1; VIEW.x = 0; VIEW.y = 0; paint(); out.shift(); return {ms: out, vector};
}"""


def page(repo):
    cfg = Config.load(str(repo), None, None, None)
    snap = Tree(cfg).snapshot()
    veins = outline(cfg.repo, [f["p"] for f in snap["files"]])
    where = OUTCOMES / "tissue_bench"
    where.mkdir(parents=True, exist_ok=True)
    path = where / (pathlib.Path(repo).name + ".html")
    path.write_text(build_page(tree_watch.static_page(snap), True, veins), encoding="utf-8")
    return path, len(snap["files"]), len(veins)


def run(browser, path, dpr, reps, recipe):
    pg, errs = opened(browser, path, dpr=dpr)
    if recipe:
        pg.evaluate("(r) => WB.applyRecipe(r)", recipe)
        pg.wait_for_timeout(100)
    t = pg.evaluate(TIME, reps)
    hits = pg.evaluate("() => HITS.length")
    zoom = {s: pg.evaluate(ZOOM, [s, reps]) for s in (2, 4, 8)}
    pg.close()
    if errs:
        raise SystemExit(errs[0])
    return {"relayout": st.median(t["relayout"]), "drawBase": st.median(t["drawBase"]), "hits": hits,
            "zoom": {s: st.median(z["ms"]) for s, z in zoom.items()}, "vector": zoom[8]["vector"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dpr", type=int, action="append")
    ap.add_argument("--reps", type=int, default=5)
    args = ap.parse_args()
    repo = pathlib.Path(args.repo).expanduser().resolve()
    path, files, outlined = page(repo)
    print("%s: %d files, %d outlined" % (repo.name, files, outlined))
    print("%-6s%-8s%7s%11s%10s%9s%9s%9s   %s" % ("dpr", "page", "hits", "relayout", "drawBase", "zoom 2", "zoom 4", "zoom 8", "zoomed frame"))
    with launched() as browser:
        for dpr in args.dpr or [1, 2]:
            for label, recipe in (("bench", None), ("tissue", RECIPE)):
                r = run(browser, path, dpr, args.reps, recipe)
                print("%-6d%-8s%7d%9.0f ms%7.0f ms%6.0f ms%6.0f ms%6.0f ms   %s" % (dpr, label, r["hits"], r["relayout"], r["drawBase"],
                      r["zoom"][2], r["zoom"][4], r["zoom"][8], "vector" if r["vector"] else "bitmap"))


if __name__ == "__main__":
    main()
