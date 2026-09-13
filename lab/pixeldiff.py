"""Prove a change to the product page left the drawing alone.

    python3 lab/pixeldiff.py --save      before the change: record every canvas
    python3 lab/pixeldiff.py             after it: compare, and count what differs

Every corpus snapshot, at device pixel ratios 1, 2 and 3. Exit status is 1 if any
canvas differs, so it can gate a commit.
"""

import argparse, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from browser import OUTCOMES, launched, opened, page_file, snapshots

SHOTS = OUTCOMES / "pixeldiff"
RATIOS = (1, 2, 3)

# both images are decoded and read back rather than compared as PNG bytes: two encodings
# of one bitmap can differ, and a bitmap that differs by one channel step still matters
DIFF = """async (before) => {
  const load = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
  const now = cv.toDataURL();
  if (now === before) return {same: true, pixels: 0, worst: 0, size: [cv.width, cv.height]};
  const [a, b] = await Promise.all([load(before), load(now)]);
  if (a.width !== b.width || a.height !== b.height)
    return {same: false, pixels: -1, worst: -1, size: [b.width, b.height], resized: [a.width, a.height]};
  const grab = img => { const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
    c.getContext('2d').drawImage(img, 0, 0); return c.getContext('2d').getImageData(0, 0, c.width, c.height).data; };
  const p = grab(a), q = grab(b);
  let pixels = 0, worst = 0;
  for (let i = 0; i < p.length; i += 4) {
    let d = 0;
    for (let k = 0; k < 4; k++) d = Math.max(d, Math.abs(p[i + k] - q[i + k]));
    if (d) { pixels++; if (d > worst) worst = d; }
  }
  return {same: false, pixels, worst, size: [b.width, b.height]};
}"""


def shot_path(name, dpr):
    return SHOTS / ("%s-dpr%d.txt" % (name, dpr))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="record the baseline instead of comparing")
    ap.add_argument("--repo")
    ap.add_argument("--dpr", type=int, action="append")
    args = ap.parse_args()
    ratios = args.dpr or RATIOS

    picks = list(snapshots(args.repo))
    if not picks:
        raise SystemExit("no snapshot in lab/corpus" + (" named " + args.repo if args.repo else ""))
    SHOTS.mkdir(parents=True, exist_ok=True)

    missing = [(n, d) for n, _ in picks for d in ratios if not args.save and not shot_path(n, d).exists()]
    if missing:
        raise SystemExit("no baseline for %s — run --save on the unchanged page first"
                         % ", ".join("%s dpr%d" % m for m in missing))

    bad = 0
    with launched() as browser:
        for name, snap in picks:
            path = page_file(snap, SHOTS / "pages", name)
            for dpr in ratios:
                pg, errs = opened(browser, path, dpr)
                pg.evaluate("() => relayout()")
                if args.save:
                    shot_path(name, dpr).write_text(pg.evaluate("() => cv.toDataURL()"), encoding="utf-8")
                    got = None
                else:
                    got = pg.evaluate(DIFF, shot_path(name, dpr).read_text(encoding="utf-8"))
                pg.close()
                if errs:
                    raise SystemExit("%s dpr%d: %s" % (name, dpr, errs[0]))
                if args.save:
                    print("saved  %-10s dpr %d" % (name, dpr))
                elif got["same"]:
                    print("same   %-10s dpr %d  %dx%d" % (name, dpr, *got["size"]))
                elif got["pixels"] < 0:
                    bad += 1
                    print("SIZE   %-10s dpr %d  %dx%d was %dx%d" % (name, dpr, *got["size"], *got["resized"]))
                else:
                    bad += 1
                    total = got["size"][0] * got["size"][1]
                    print("DIFFER %-10s dpr %d  %d of %d pixels (%.4f%%), worst channel step %d"
                          % (name, dpr, got["pixels"], total, 100 * got["pixels"] / total, got["worst"]))

    if args.save:
        print("\nbaseline in %s" % SHOTS)
        return
    print("\n%s" % ("%d canvases differ" % bad if bad else "every canvas is identical"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
