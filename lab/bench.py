"""What relayout costs, per repo, per pixel ratio.

    python3 lab/bench.py                      every corpus snapshot, ratios 1 and 2
    python3 lab/bench.py --repo django --dpr 2
    python3 lab/bench.py --reps 9 --quiet

Writes lab/outcomes/bench-<host>-<stamp>.json beside the table it prints.
"""

import argparse, json, pathlib, platform, socket, statistics, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugin" / "server"))
import tree_watch

CORPUS = ROOT / "lab" / "corpus"
OUTCOMES = ROOT / "lab" / "outcomes"
CHROMIUM = "/opt/pw-browsers/chromium"

# every method and setter on the 2d context, counted through one proxy; the proxy itself
# costs time, so a counting run is never a timing run (2026-09-13)
COUNT = """
  const real = HTMLCanvasElement.prototype.getContext;
  window.__calls = 0;
  HTMLCanvasElement.prototype.getContext = function (kind, ...rest) {
    const ctx = real.call(this, kind, ...rest);
    if (kind !== '2d') return ctx;
    return new Proxy(ctx, {
      get(t, k) { const v = t[k]; if (typeof v === 'function') { return (...a) => { window.__calls++; return v.apply(t, a); }; } return typeof v === 'object' && v !== null ? v : v; },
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


def snapshots(only):
    for path in sorted(CORPUS.glob("*.json")):
        if path.stem == "index" or (only and path.stem != only):
            continue
        yield path.stem, json.loads(path.read_text(encoding="utf-8"))


def measure(browser, page_html, tmp, dpr, reps):
    path = tmp / ("bench-%s.html" % dpr)
    path.write_text(page_html, encoding="utf-8")
    row = {}
    for counting in (True, False):
        pg = browser.new_page(viewport={"width": 1280, "height": 900},
                              device_scale_factor=dpr, color_scheme="dark")
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        if counting:
            pg.add_init_script(COUNT)
        pg.goto(path.as_uri())
        pg.wait_for_timeout(400)
        pg.evaluate("() => { halos = () => {}; }")  # halos read the wall clock (2026-09-12)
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

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise SystemExit("lab/bench.py needs playwright: pip install -r lab/requirements.txt")

    picks = list(snapshots(args.repo))
    if not picks:
        raise SystemExit("no snapshot in %s%s" % (CORPUS, " named " + args.repo if args.repo else ""))

    tmp = OUTCOMES / "bench"
    tmp.mkdir(parents=True, exist_ok=True)
    rows = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROMIUM, args=["--no-proxy-server"])
        for name, snap in picks:
            html = tree_watch.static_page(snap)
            for dpr in ratios:
                row = dict(repo=name, files=len(snap.get("files", [])), dpr=dpr,
                           **measure(browser, html, tmp, dpr, args.reps))
                rows.append(row)
                if not args.quiet:
                    print("%-10s %5d files  dpr %d  relayout %9.2fms  calls %8d"
                          % (name, row["files"], dpr, row["relayout"], row["calls"]))
                    parts = [(n, row[n]) for n in PHASES if row[n] >= 0.5]
                    parts.append(("leaf loop", row["leaves"]))
                    print("           " + "  ".join(
                        "%s %.1fms (%.0f%%)" % (n, v, 100 * v / (row["relayout"] or 1))
                        for n, v in sorted(parts, key=lambda p: -p[1])))
        browser.close()

    host = socket.gethostname()
    out = OUTCOMES / ("bench-%s-%s.json" % (host, time.strftime("%Y%m%d-%H%M%S")))
    out.write_text(json.dumps({
        "host": host, "platform": platform.platform(), "reps": args.reps,
        "generated": int(time.time()), "rows": rows}, indent=1), encoding="utf-8")
    print("\nwrote %s" % out.relative_to(ROOT))


if __name__ == "__main__":
    main()
