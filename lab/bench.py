"""What relayout costs, per repo, per pixel ratio.

    python3 lab/bench.py                      every corpus snapshot, ratios 1 and 2
    python3 lab/bench.py --repo django --dpr 2
    python3 lab/bench.py --reps 9 --quiet

Writes lab/outcomes/bench-<host>-<stamp>.json beside the table it prints.
"""

import argparse, json, pathlib, platform, socket, statistics, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from browser import ROOT, OUTCOMES, launched, opened, page_file, snapshots

# every method and setter on the 2d context, counted through one proxy; the proxy itself
# costs time, so a counting run is never a timing run (2026-09-13)
COUNT = """
  const real = HTMLCanvasElement.prototype.getContext;
  window.__calls = 0;
  HTMLCanvasElement.prototype.getContext = function (kind, ...rest) {
    const ctx = real.call(this, kind, ...rest);
    if (kind !== '2d') return ctx;
    return new Proxy(ctx, {
      get(t, k) { const v = t[k]; return typeof v === 'function' ? (...a) => { window.__calls++; return v.apply(t, a); } : v; },
      set(t, k, v) { window.__calls++; t[k] = v; return true; }});
  };
"""

# layout recurses, so only the outermost entry is timed; the rest are plain wrappers
PHASES = ("build", "layout", "stagger", "fitBox", "markHotspots", "tally",
          "drawBase", "indexHits", "paint")

TIME = """(spec) => {
  const [names, reps] = spec;
  window.__ms = {};
  for (const n of names) {
    if (typeof window[n] !== 'function') continue;
    const inner = window[n];
    let depth = 0, t0 = 0;
    window[n] = function (...a) {
      if (depth++ === 0) t0 = performance.now();
      try { return inner.apply(this, a); }
      finally { if (--depth === 0) window.__ms[n] = (window.__ms[n] || 0) + performance.now() - t0; }
    };
  }
  const out = {relayout: []}; for (const n of names) out[n] = [];
  for (let i = 0; i <= reps; i++) {
    window.__ms = {};
    const t = performance.now(); relayout(); out.relayout.push(performance.now() - t);
    for (const n of names) out[n].push(window.__ms[n] || 0);
  }
  for (const k in out) out[k].shift();          // the first pass warms the page
  return out;
}"""

LEAFLOOP = """(reps) => {
  const drawn = drawLeaf, got = {full: [], bare: []};
  const b = document.createElement('canvas');
  b.width = cv.width; b.height = cv.height;
  const c = b.getContext('2d');
  c.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
  for (let i = 0; i <= reps; i++) {
    let t = performance.now(); drawBase(c); got.full.push(performance.now() - t);
    drawLeaf = () => {};
    t = performance.now(); drawBase(c); got.bare.push(performance.now() - t);
    drawLeaf = drawn;
  }
  got.full.shift(); got.bare.shift();
  return got;
}"""


def median(xs):
    return round(statistics.median(xs), 3)


def measure(browser, path, dpr, reps):
    row = {}
    for counting in (True, False):
        pg, errs = opened(browser, path, dpr, init=COUNT if counting else None)
        if counting:
            pg.evaluate("() => { window.__calls = 0; relayout(); }")
            row["calls"] = pg.evaluate("() => window.__calls")
        else:
            got = pg.evaluate(TIME, [list(PHASES), reps])
            row["relayout"] = median(got["relayout"])
            for name in PHASES:
                row[name] = median(got[name])
            loop = pg.evaluate(LEAFLOOP, reps)
            row["leaves"] = median([f - b for f, b in zip(loop["full"], loop["bare"])])
        pg.close()
        if errs:
            raise SystemExit("%s: %s" % (path.name, errs[0]))
    row["leaf_share"] = round(row["leaves"] / row["relayout"], 3) if row["relayout"] else 0.0
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo")
    ap.add_argument("--dpr", type=int, action="append")
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    ratios = args.dpr or [1, 2]

    picks = list(snapshots(args.repo))
    if not picks:
        raise SystemExit("no snapshot in lab/corpus" + (" named " + args.repo if args.repo else ""))

    rows = []
    with launched() as browser:
        for name, snap in picks:
            path = page_file(snap, OUTCOMES / "bench", name)
            for dpr in ratios:
                row = dict(repo=name, files=len(snap.get("files", [])), dpr=dpr,
                           **measure(browser, path, dpr, args.reps))
                rows.append(row)
                if not args.quiet:
                    print("%-10s %5d files  dpr %d  relayout %9.2fms  calls %8d"
                          % (name, row["files"], dpr, row["relayout"], row["calls"]))
                    parts = [(n, row[n]) for n in PHASES if row[n] >= 0.5]
                    parts.append(("leaf loop", row["leaves"]))
                    print("           " + "  ".join(
                        "%s %.1fms (%.0f%%)" % (n, v, 100 * v / (row["relayout"] or 1))
                        for n, v in sorted(parts, key=lambda p: -p[1])))

    host = socket.gethostname()
    out = OUTCOMES / ("bench-%s-%s.json" % (host, time.strftime("%Y%m%d-%H%M%S")))
    out.write_text(json.dumps({
        "host": host, "platform": platform.platform(), "reps": args.reps,
        "generated": int(time.time()), "rows": rows}, indent=1), encoding="utf-8")
    print("\nwrote %s" % out.relative_to(ROOT))


if __name__ == "__main__":
    main()
