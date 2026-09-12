"""Clone a fixed corpus of public repos, snapshot each with growing_tree, and settle it for the lab."""
import argparse, datetime, json, pathlib, shutil, statistics, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugin" / "server"))
from growing_tree import Config, Tree

CORPUS = [
 ("requests",  "psf/requests",       "flat micro-library",  "one package, two levels, a few dozen leaves"),
 ("express",   "expressjs/express",  "flat JS library",     "lib/ beside a large test folder, almost no nesting"),
 ("gin",       "gin-gonic/gin",      "flat Go package",     "nearly every file at the root, extreme flatness"),
 ("flask",     "pallets/flask",      "layered framework",   "src, tests and docs as three even limbs"),
 ("django",    "django/django",      "deep framework",      "many apps, deep nesting, mass spread wide"),
 ("react",     "facebook/react",     "monorepo of peers",   "packages/* repeats one shape many times"),
]
CLONE_TIMEOUT = 600
SETTLED = 30 * 86400

def dir_mb(path):
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file()) / (1024 * 1024)

def clone(url, dest):
    r = subprocess.run(["git", "clone", "--depth", "1", "--quiet", url, str(dest)],
                        capture_output=True, text=True, timeout=CLONE_TIMEOUT)
    if r.returncode:
        lines = (r.stderr or r.stdout or "").strip().splitlines()
        raise RuntimeError(lines[-1] if lines else "git clone exited %d" % r.returncode)

def git_out(clone_dir, *args):
    return subprocess.run(["git", "-C", str(clone_dir)] + list(args),
                           capture_output=True, text=True, check=True).stdout.strip()

def shape(files):
    paths = [f["p"] for f in files]
    dircount = {}
    for p in paths:
        if "/" in p:
            d = p.rsplit("/", 1)[0]
            dircount[d] = dircount.get(d, 0) + 1
    top_dirs = {p.split("/", 1)[0] for p in paths if "/" in p}
    limb_lines, total_lines = {}, 0
    for f in files:
        if f["kind"] != "authored": continue
        key = f["p"].split("/", 1)[0] if "/" in f["p"] else f["p"]
        limb_lines[key] = limb_lines.get(key, 0) + f["ln"]
        total_lines += f["ln"]
    return {
        "files": len(files),
        "dirs": len(dircount),
        "depth": max((p.count("/") + 1 for p in paths), default=0),
        "limbs": len(top_dirs),
        "fanout": round(float(statistics.median(dircount.values())), 1) if dircount else 0.0,
        "concentration": round(max(limb_lines.values()) / total_lines, 2) if total_lines else 0.0,
        "lines": total_lines,
    }

def fetch_one(name, slug, archetype, note, out, max_mb):
    tmpbase = tempfile.mkdtemp(prefix="corpus-")
    clone_dir = pathlib.Path(tmpbase) / name
    try:
        try:
            clone("https://github.com/%s.git" % slug, clone_dir)
        except subprocess.TimeoutExpired:
            print("SKIP %s: timeout after %ds" % (name, CLONE_TIMEOUT)); return None
        except RuntimeError as e:
            print("SKIP %s: %s" % (name, e)); return None

        mb = dir_mb(clone_dir)
        if mb > max_mb:
            print("SKIP %s: %d MB over cap" % (name, round(mb - max_mb))); return None

        try:
            snap = Tree(Config.load(str(clone_dir), None, None, None)).snapshot()
        except Exception as e:
            # growing_tree's cat-file parsing chokes on paths with spaces (e.g. express test fixtures)
            print("SKIP %s: snapshot failed: %s" % (name, e)); return None
        ht = int(git_out(clone_dir, "log", "-1", "--format=%ct"))
        sha = git_out(clone_dir, "rev-parse", "HEAD")

        snap["name"] = slug
        for f in snap["files"]:
            f["s"], f["ln0"], f["ch"], f["m"], f["t"], f["n"], f["mt"] = "F", f["ln"], 0, "", 0, 1, ht
        # every mt equals the commit time, so a generated equal to it makes age 0 and the page
        # glows every leaf as just-touched; read the corpus a month later instead (2026-09-12)
        snap["start"], snap["generated"] = ht, ht + SETTLED
        snap["changed"], snap["start_tracked"] = 0, snap["tracked"]

        (out / (name + ".json")).write_text(json.dumps(snap, separators=(",", ":")), encoding="utf-8")
        m = shape(snap["files"])
        entry = {"name": name, "title": slug, "archetype": archetype, "note": note,
                  "commit": sha[:7], "file": name + ".json", **m}
        print("%-10s %4d files  %3d dirs  depth %2d  %2d limbs  fanout %-4s  concentration %.2f  %6d lines"
              % (name, m["files"], m["dirs"], m["depth"], m["limbs"], m["fanout"], m["concentration"], m["lines"]))
        return entry
    finally:
        shutil.rmtree(tmpbase, ignore_errors=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="+", default=[])
    ap.add_argument("--max-mb", type=float, default=600)
    ap.add_argument("--out", default=str(ROOT / "lab" / "corpus"))
    args = ap.parse_args()
    out = pathlib.Path(args.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)

    picks = [e for e in CORPUS if not args.only or e[0] in args.only]
    entries = []
    for name, slug, archetype, note in picks:
        entry = fetch_one(name, slug, archetype, note, out, args.max_mb)
        if entry: entries.append(entry)

    kept = {}
    prior = out / "index.json"
    if prior.exists(): kept = {e["name"]: e for e in json.loads(prior.read_text(encoding="utf-8"))["entries"]}
    kept.update({e["name"]: e for e in entries})
    index = {"generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             "entries": [kept[n] for n, _, _, _ in CORPUS if n in kept]}
    (out / "index.json").write_text(json.dumps(index, separators=(",", ":")), encoding="utf-8")

    total = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print("%s: %d bytes total" % (out, total))

if __name__ == "__main__": main()
