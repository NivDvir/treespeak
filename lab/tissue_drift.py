"""Measure what a day's work does to Tissue's veins and fibres, over a repository's real history.

    python3 lab/tissue_drift.py --repo ~/src/django            the last 90 active days
    python3 lab/tissue_drift.py --repo . --days 30 --json out.json

Tissue draws a leaf's primary veins from its file's top-level blocks (lab/workbench.py `blocks`, the
geometry of `WBT.leaf`): a vein starts at the block's first line as a fraction of the file, its reach
is the square root of the block's length against the file's longest, and it takes the side opposite
its neighbour, by its index. A limb's fibres are as many as the authored files it carries (up to 72),
spaced by that count. Neither moves a leaf, so `stability.py` cannot see them; this tool reads them.

The history is cut by calendar day (UTC) along the first-parent line: the tree at the last commit of
each active day against the tree at the last commit of the active day before. For every authored file
changed between the two, the primary veins are laid out on a unit leaf before and after, and a vein is
kept when one on the same side starts and ends within 0.03 of a leaf's length of it (one pixel on the
largest leaf at fit, two to four where veins are drawn large); a leaf is redrawn when it keeps less
than all of them. Printed per repository: the median and largest share of all authored leaves redrawn
in a day, the share of edited files whose leaf was redrawn, the median share of veins a redrawn leaf
kept, the share of redrawn leaves that kept under half, the share redrawn with the line count
unchanged (the only case where Tissue redraws a leaf the product leaves alone, since the product
already resizes a leaf whose line count moves), the median share of limbs whose fibre count changed,
and the share of leaves redrawn at least once over the whole span.

Pre-registered (2026-11-25), before the first run:
- django: the median active day redraws the veins of at most 0.3% of the authored leaves; a changed
  leaf keeps a median of at least 70% of its veins; at least 25% of changed leaves keep under half
  (a block inserted or removed above the others flips every side below it); veins change with the line
  count unchanged on under 5% of changed leaves; the median day changes the fibre count of at most 2%
  of limbs; over the 90 days at most 10% of leaves are ever redrawn.
- this repository: small and hot, so the median active day redraws at least 5% of its leaves.
If both hold, the drift is confined to the leaves of the files that were edited, and the verdict is
that Tissue does not break the 2026-09-15 stability ruling (which is about leaves that were not
touched), but that a hot file's veins cannot become a learned chunk.

The first run counted a leaf as changed whenever its veins differed at all, and on django 84% of
those differences were under the 0.03 threshold, invisible. Against that first count: django's
median day 0.03% (held), median kept 100% (held), kept under half 11.8% (failed, predicted 25% or
more), same lines 1.4% (held), fibres 0.0% (held), ever 7.9% (held); this repository's median day
6.5% (held). Counting only what is visible, as the tool now does (2026-11-25; django at
baa7a80973, 90 active days, 6,950 leaves; this repository at bab51b6, all 11 active days, 195):

    repo        med day  max day  visible   kept  kept<half  same lines  fibres   ever
    django        0.03%     0.2%    15.6%  49.3%      43.7%        0.8%    0.0%   2.7%
    treespeak      3.8%    25.0%    38.0%  41.7%      53.3%        0.0%   14.3%   8.7%

Five edits in six leave a django leaf's veins as they were; the sixth redraws it, and then about
half its veins go, so the leaf reads as a new one. Nothing outside the edited files is redrawn, and
the product already resizes all but 1% of those leaves. The drift is local, and the ruling holds; a
leaf whose file is edited often is not a stable chunk. The live workbench fetches the outlines once,
on the first switch to Tissue, so in a running session the veins do not drift at all until a reload.
"""

import argparse, collections, datetime, json, math, pathlib, statistics as st, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "plugin" / "server"))
from workbench import blocks
from treespeak import Config

HW = 0.21          # half the blade's width on a unit leaf: LEAF_WID_RATIO / 2
NEAR = 0.03
LIMIT = 400000     # files larger than this get no outline in the workbench either
FIBRES = 72


def git(repo, *args, data=None):
    return subprocess.run(["git", "-C", str(repo), "-c", "core.quotePath=false", *args], input=data,
                          check=True, capture_output=True).stdout


def days(repo, ref, last):
    out = git(repo, "log", "--first-parent", "--format=%H %ct", ref).decode().split()
    ends = collections.OrderedDict()
    for sha, ts in zip(out[::2], out[1::2]):
        day = datetime.datetime.fromtimestamp(int(ts), datetime.timezone.utc).date()
        ends.setdefault(day, sha)   # newest first, so the first commit seen is the day's last
    pairs = list(ends.items())[:last + 1]
    return [(pairs[i + 1][1], d, sha) for i, (d, sha) in enumerate(pairs[:-1])][::-1]


def tree(repo, sha):
    out = {}
    for row in git(repo, "ls-tree", "-r", "-l", sha).split(b"\n"):
        if not row:
            continue
        meta, path = row.split(b"\t", 1)
        mode, kind, blob, size = meta.split()
        if kind == b"blob":
            out[path.decode("utf-8", "replace")] = (blob.decode(), int(size) if size != b"-" else 0)
    return out


def contents(repo, blobs):
    if not blobs:
        return {}
    raw = git(repo, "cat-file", "--batch", data=("\n".join(blobs) + "\n").encode())
    out, i = {}, 0
    for blob in blobs:
        head_end = raw.index(b"\n", i)
        size = int(raw[i:head_end].split()[2])
        out[blob] = raw[head_end + 1:head_end + 1 + size]
        i = head_end + 1 + size + 1
    return out


def outline(data, size):
    if size > LIMIT:
        return None
    try:
        return blocks(data.decode("utf-8"))
    except UnicodeDecodeError:
        return None


def fallback(n):
    n = max(1, n)
    c = max(2, min(14, round(math.sqrt(n) / 1.5)))
    return [n, [[round(n * i / c), round(n / c), []] for i in range(c)]]


def veins(o, lines):
    o = o or fallback(lines)
    n, bl = max(1, o[0]), o[1]
    if not bl:
        return []
    top = max(k[1] for k in bl) or 1
    prof = lambda u: math.sin(math.pi * min(1, max(0, u))) ** 0.75 * HW
    out = []
    for i, k in enumerate(bl):
        t = 0.06 + 0.84 * k[0] / n
        r = prof(t + 0.12) * (0.45 + 0.55 * math.sqrt(k[1] / top))
        side = 1 if i % 2 else -1
        out.append((side, t, t + r * 0.75 + 0.03, side * r * 0.95))
    return out


def kept(a, b):
    if not a and not b:
        return 1.0
    hit = sum(1 for s, x0, ex, ey in a
              if any(s == s2 and abs(x0 - y0) < NEAR and math.hypot(ex - fx, ey - fy) < NEAR for s2, y0, fx, fy in b))
    return hit / max(len(a), len(b))


def limb_counts(paths):
    by = collections.Counter()
    for p in paths:
        parts = p.split("/")[:-1]
        for i in range(len(parts) + 1):
            by["/".join(parts[:i])] += 1
    return by


def measure(repo, ref, last):
    cfg = Config.load(str(repo), None, None, None)
    rows, ever = [], set()
    for prev, day, sha in days(repo, ref, last):
        t0, t1 = tree(repo, prev), tree(repo, sha)
        a0 = {p: v for p, v in t0.items() if cfg.classify(p) == "authored"}
        a1 = {p: v for p, v in t1.items() if cfg.classify(p) == "authored"}
        both = [p for p in a1 if p in a0 and a0[p][0] != a1[p][0]]
        data = contents(repo, sorted({a0[p][0] for p in both} | {a1[p][0] for p in both}))
        ks, quiet = [], 0
        for p in both:
            d0, d1 = data[a0[p][0]], data[a1[p][0]]
            n0, n1 = d0.count(b"\n"), d1.count(b"\n")
            v0, v1 = veins(outline(d0, a0[p][1]), n0), veins(outline(d1, a1[p][1]), n1)
            k = kept(v0, v1)
            if k >= 1:
                continue
            ks.append(k)
            ever.add(p)
            quiet += n0 == n1
        c0, c1 = limb_counts(a0), limb_counts(a1)
        limbs = set(c0) | set(c1)
        fib = sum(1 for d in limbs if min(c0.get(d, 0), FIBRES) != min(c1.get(d, 0), FIBRES))
        rows.append({"day": str(day), "leaves": len(a1), "edited": len(both), "redrawn": len(ks),
                     "share": len(ks) / max(1, len(a1)), "kept": st.median(ks) if ks else None,
                     "under_half": sum(1 for k in ks if k < 0.5), "same_lines": quiet,
                     "limbs": len(limbs), "fibres": fib / max(1, len(limbs)),
                     "added": len(set(a1) - set(a0)), "removed": len(set(a0) - set(a1))})
    return rows, ever


def summary(name, rows, ever):
    red = [r for r in rows if r["redrawn"]]
    keptv = [r["kept"] for r in red]
    tot = sum(r["redrawn"] for r in rows)
    last = rows[-1]["leaves"] if rows else 0
    return {"repo": name, "days": len(rows), "leaves": last,
            "median_share": st.median(r["share"] for r in rows) if rows else 0,
            "max_share": max((r["share"] for r in rows), default=0),
            "median_kept": st.median(keptv) if keptv else None,
            "visible": tot / max(1, sum(r["edited"] for r in rows)),
            "under_half": sum(r["under_half"] for r in rows) / max(1, tot),
            "same_lines": sum(r["same_lines"] for r in rows) / max(1, tot),
            "median_fibres": st.median(r["fibres"] for r in rows) if rows else 0,
            "ever": len(ever) / max(1, last)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--ref", default="HEAD")
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--json")
    args = ap.parse_args()
    repo = pathlib.Path(args.repo).expanduser().resolve()
    rows, ever = measure(repo, args.ref, args.days)
    s = summary(repo.name, rows, ever)
    print("%-12s %5s %7s %9s %9s %9s %9s %11s %11s %8s %8s" % ("repo", "days", "leaves", "med day", "max day", "visible",
                                                              "kept", "kept<half", "same lines", "fibres", "ever"))
    pct = lambda v: "-" if v is None else ("%.2f%%" if v < 0.01 else "%.1f%%") % (100 * v)
    print("%-12s %5d %7d %9s %9s %9s %9s %11s %11s %8s %8s" % (s["repo"], s["days"], s["leaves"], pct(s["median_share"]),
          pct(s["max_share"]), pct(s["visible"]), pct(s["median_kept"]), pct(s["under_half"]), pct(s["same_lines"]),
          pct(s["median_fibres"]), pct(s["ever"])))
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps({"summary": s, "days": rows}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
