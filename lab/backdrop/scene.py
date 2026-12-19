"""The two steps of the backdrop's refresh that need Python, with no browser.

    python3 lab/backdrop/scene.py snap <cwd>     print {root, id, dir, page_sha, placement, snapshot}
    python3 lab/backdrop/scene.py store <dir> [--no-lean]
                                                 pack the drawn list read on stdin into <dir>/scene.svg

`snap` reads the repository and writes nothing anywhere: no growth start is remembered for it and
git takes no optional lock. The snapshot is `Tree.snapshot()`'s with its files sorted by path. It exits
3, printing nothing, where there is nothing to draw.
`store` packs as `capture.py --center 0.9 --install` does, as one layer reduced without loss,
else with the lines inside an organ dropped (lean, unless --no-lean), else at the coarser tiers `pixel`
and `coarse` of `tiers.py` (not with --no-lean), and writes only a scene the app accepts and only when it
differs from the one there. The report names the tier written or, for a refused scene, the last one tried.
"""

import hashlib, json, os, pathlib, re, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
SERVER = HERE.parents[1] / "plugin" / "server"
NOTHING = 3
OPACITY = 0.9


def git(args, cwd):
    return subprocess.run(["git", "-c", "core.quotePath=false", "-C", cwd] + args, capture_output=True, text=True)


def excluded(top):
    if os.path.basename(top).lower() == "serilog":
        return True
    remotes = git(["remote", "-v"], top).stdout.lower()
    return "serilog" in remotes


def snap(cwd):
    os.environ["GIT_OPTIONAL_LOCKS"] = "0"
    top = git(["rev-parse", "--show-toplevel"], cwd)
    if top.returncode or not top.stdout.strip():
        return NOTHING
    root = top.stdout.strip()
    if excluded(root):
        return NOTHING
    sys.path.insert(0, str(SERVER))
    import treespeak
    rid = treespeak.repo_id(root)
    state = os.path.join(os.path.expanduser("~"), ".treespeak", rid)
    now = time.strftime("%Y-%m-%d %H:%M")

    def kept_start(repo):
        try:
            with open(os.path.join(state, "start"), encoding="utf-8") as fh:
                return fh.read().strip() or now
        except OSError:
            return now

    treespeak.remembered_start = kept_start
    cfg = treespeak.Config.load(root)
    snapshot = treespeak.Tree(cfg).snapshot()
    # 2026-11-27: Tree.snapshot() lists files in a set's order, new in every process, and the draw list follows it
    snapshot["files"].sort(key=lambda f: f["p"])
    where = os.path.join(state, "backdrop")
    try:
        with open(os.path.join(where, "placement.json"), encoding="utf-8") as fh:
            placement = json.load(fh)
    except (OSError, ValueError):
        placement = None
    page = SERVER / "tree_watch.html"
    out = {"root": root, "id": rid, "dir": where, "page_sha": hashlib.sha1(page.read_bytes()).hexdigest(),
           "placement": placement, "snapshot": snapshot}
    sys.stdout.write(json.dumps(out, separators=(",", ":")))
    return 0


def replace(path, text):
    tmp = "%s.%d.tmp" % (path, os.getpid())
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    os.replace(tmp, path)


def ladder(scene, wrap, lean=True):
    """The first tier whose one Svg passes `capture.check`: full (lossless, else lean), then pixel, then coarse.
    A coarser tier is tried only for a scene refused for being over the app's limits and nothing else. Without lean only full is tried. Returns (tier, file text, uncentered layer, lean used, items packed, problems);
    when none passes, the last tier tried with its problems."""
    import capture, tiers
    text, flat, thin, problems = capture.one_layer(scene, wrap, lean)
    items = [it for it in scene["items"] if not (thin and capture.lean_drops(it))]
    tier = "full"
    for coarser in ("pixel", "coarse") if lean else ():
        if not problems or not all(re.search(r"over \d+$", p) for p in problems):
            break
        tier, sc = coarser, tiers.at(coarser, scene)
        text, flat, _, problems = capture.one_layer(sc, wrap, False)
        items, thin = sc["items"], True
    return tier, text, flat, thin, items, problems


def store(where, lean=True):
    sys.path.insert(0, str(HERE))
    import capture
    drawn = json.load(sys.stdin)
    w, h = drawn["W"], drawn["H"]
    capture.MIDDLE = drawn["middle"]
    tier, text, flat, thin, items, problems = ladder(drawn["list"], lambda s: capture.centered(s, w, h, opacity=OPACITY), lean)
    recorded = sum(capture.subpaths(it["d"]) if it["tag"] == "path" else 1 for it in items)
    kept = capture.painted(flat)
    if kept != recorded:
        problems.append("%d subpaths lost in packing" % (recorded - kept))
    path = os.path.join(where, "scene.svg")
    report = {"changed": False, "path": path, "tier": tier, "escaped": capture.escaped(text),
              "rewritten": capture.REWRITTEN_COUNT(capture.rewritten(text)), "lean": thin and not problems,
              "recorded": recorded, "kept": kept, "problems": problems}
    if not problems:
        try:
            with open(path, encoding="utf-8", newline="") as fh:
                same = fh.read() == text
        except OSError:
            same = False
        if not same:
            os.makedirs(where, exist_ok=True)
            replace(path, text)
            replace(os.path.join(where, "placement.json"), json.dumps(drawn.get("placement"), separators=(",", ":")))
            report["changed"] = True
    sys.stdout.write(json.dumps(report))
    return 0


def main(argv):
    if len(argv) not in (3, 4) or argv[1] not in ("snap", "store") or argv[3:] not in ([], ["--no-lean"]) \
            or (argv[1] == "snap" and len(argv) == 4):
        sys.exit(__doc__)
    return snap(argv[2]) if argv[1] == "snap" else store(argv[2], argv[3:] != ["--no-lean"])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
