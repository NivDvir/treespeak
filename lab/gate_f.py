"""Gate F′ — the scrambled control: is the shape held, or only looked at?

    python3 lab/gate_f.py --build DIR [--repo PATH] [--unfamiliar NAME] [--trials 6]
    python3 lab/gate_f.py --dry [--repo PATH]        build under lab/outcomes, answer by the harness, check the scoring
    python3 lab/gate_f.py --score FILE
    python3 lab/gate_f.py --scramble [--repo PATH]   one scrambled snapshot as JSON, to look at or to draw

Chase and Simon's design (KNOWLEDGE_BASE.md G1): masters reconstruct a real position far better
than beginners, and the advantage nearly vanishes on a random one. The equivalent here, after
weeks of exposure and never minutes: two drawings of a repository the reader lives in, one true
and one scrambled — identical files, identical line counts, identical colours, identical total
mass, the parts reassigned to the wrong branches. Then the same pair for a repository the
reader has never opened.

  own         the repository at --repo, live from git, drawn as the product draws it
  unfamiliar  a corpus manifest, serilog unless told otherwise, chosen away from the six that
              Gate 0 showed
  scramble    every file keeps its path; what moves is its substance — lines, lines at start,
              state, kind, times, commit count, subject — permuted over the files with a seeded
              derangement that sends each file's substance to a different directory wherever
              one is available. Directory file counts, the multiset of states and the total
              mass are unchanged by construction; branch thickness and canopy mass are what move.

Each trial page shows the two drawings side by side, the true one on a seeded side, and asks
which is the true tree. The time to the click and the correctness are recorded in the page and
handed back through index.html as JSON for --score.

Pre-registered (2026-10-07), before any sitting:

  trials   six pairs per repository, each pair scrambled under its own seed, the twelve
           interleaved in a seeded order
  PASS     own: at least 5 of 6 right; unfamiliar: no more than 4 of 6 right; and the median
           time on own below the median time on unfamiliar. All three are needed: the second
           is the control that says the difference is learned, not drawn.
  FAIL     own under 5 of 6, or unfamiliar above 4 of 6, or own not faster
  VOID     a --dry file, or fewer than six answers in either set
  n = 1    the owner, judging his own tool: a pass licenses a study, never concludes one

Exposure is the prerequisite and the harness cannot supply it: index.html states the
repository's growth start and asks that the gate be sat weeks after real use, not minutes.
"""

import argparse, json, pathlib, random, statistics as st, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lab import browser  # puts the product's server directory on the path
import tree_watch
from growing_tree import Config, Tree
from channels import CORPUS2, docs_in

OUT = browser.OUTCOMES / "gate_f"
SEED = 20261007
UNFAMILIAR = "serilog"
SUBSTANCE = ("ln", "ln0", "s", "kind", "mt", "t", "ch", "m", "n")

def dir_of(p):
    return p.rsplit("/", 1)[0] if "/" in p else ""

def derangement(dirs, rng):
    """A permutation that sends each slot's substance to a different directory where it can."""
    n = len(dirs)
    perm = list(range(n))
    rng.shuffle(perm)
    for i in range(n):
        if dirs[perm[i]] != dirs[i]:
            continue
        for j in range(i + 1, n):
            if dirs[perm[j]] != dirs[i] and dirs[perm[i]] != dirs[j]:
                perm[i], perm[j] = perm[j], perm[i]
                break
    return perm

def scramble(snap, seed):
    """The same snapshot with every file's substance moved to another file's path."""
    files = snap["files"]
    dirs = [dir_of(f["p"]) for f in files]
    perm = derangement(dirs, random.Random(seed))
    out = []
    for i, f in enumerate(files):
        src = files[perm[i]]
        g = dict(f)
        for k in SUBSTANCE:
            if k in src:
                g[k] = src[k]
            else:
                g.pop(k, None)
        out.append(g)
    twin = dict(snap, files=out)
    twin["moved"] = sum(1 for i in range(len(files)) if dirs[perm[i]] != dirs[i]) / (len(files) or 1)
    return twin

def own_snapshot(repo):
    return Tree(Config.load(repo, None, None, None)).snapshot()

def unfamiliar_snapshot(name):
    docs = dict(docs_in(CORPUS2))
    if name not in docs:
        raise SystemExit("no manifest named %s in lab/corpus2" % name)
    return browser.snapshot_from(docs[name])

def plan(own, other, trials):
    rng = random.Random(SEED)
    rows = []
    for k in range(trials):
        for kind, snap in (("own", own), ("unfamiliar", other)):
            seed = SEED + 100 * k + (1 if kind == "own" else 2)
            rows.append({"kind": kind, "repo": snap["name"], "seed": seed,
                         "true": "left" if rng.random() < 0.5 else "right", "snap": snap})
    rng.shuffle(rows)
    return rows

QUIET = "\n<style>aside,#stamp,#treestats,.foot,#treelist-toggle,.zoomctl{display:none!important}.wrap{padding:8px 10px}</style>"

PAGE = """<!doctype html><meta charset="utf-8"><title>gate F′ · %(n)02d of %(total)d</title>
<style>body{margin:0;background:#15151a;color:#f0f0f3;font:500 16px/1.3 system-ui,sans-serif}
#gf{height:58px;display:flex;gap:14px;align-items:center;padding:0 18px;box-shadow:0 1px 0 #2b2b33}
#gf .n{color:#8b8f99;font-variant-numeric:tabular-nums;font-size:14px}
#gf button{font:500 15px system-ui,sans-serif;padding:8px 16px;border-radius:8px;border:1px solid #3a3a44;background:#22222a;color:#f0f0f3;cursor:pointer}
#gf button:hover{background:#2e2e38;border-color:#c8752e}
.pair{display:flex;height:calc(100vh - 58px)}.pair iframe{flex:1 1 0;border:0;border-right:1px solid #2b2b33;background:#fff}
@media (max-width:700px){.pair{flex-direction:column}.pair iframe{border-right:0;border-bottom:1px solid #2b2b33}}</style>
<div id="gf"><span class="n">%(n)d / %(total)d</span><b>Which is the true tree of %(repo)s?</b>
<button data-side="left">left</button><button data-side="right">right</button></div>
<div class="pair"><iframe src="%(stem)s-a.html"></iframe><iframe src="%(stem)s-b.html"></iframe></div>
<script>(function(){const M=%(meta)s,t0=performance.now();
 for(const b of document.querySelectorAll('#gf button'))b.onclick=()=>{const pick=b.dataset.side;
  const row={trial:M.trial,kind:M.kind,repo:M.repo,seed:M.seed,true_side:M.true,pick:pick,right:pick===M.true,ms:Math.round(performance.now()-t0)};
  const all=JSON.parse(localStorage.getItem('gf')||'[]');all.push(row);localStorage.setItem('gf',JSON.stringify(all));
  window.__GF_LAST=row;location.href=M.next;};})();</script>
"""

INDEX = """<!doctype html><meta charset="utf-8"><title>gate F′</title>
<style>body{margin:0;background:#15151a;color:#f0f0f3;font:16px/1.5 system-ui,sans-serif}main{max-width:70ch;margin:0 auto;padding:40px 20px}
h1{font-size:22px;font-weight:600}p{max-width:62ch}a.go,button{display:inline-block;font:500 15px system-ui,sans-serif;padding:9px 18px;border-radius:8px;border:1px solid #3a3a44;background:#22222a;color:#f0f0f3;text-decoration:none;cursor:pointer}
textarea{width:100%%;height:200px;background:#0f0f12;color:#e6e6ea;border:1px solid #2b2b33;border-radius:8px;font:12px ui-monospace,monospace}
.note{color:#8b8f99}</style>
<main><h1>Gate F′ — the scrambled control</h1>
<p>%(total)d pairs. In each, one drawing is the true tree of the repository named at the top and the other is the same
tree with every file's substance moved to another branch: the same files, the same line counts, the same colours,
the same total mass. Pick the true one. Answer at a glance; the time to the click is recorded.</p>
<p class="note">%(repo)s has been growing since %(start)s. This gate asks for weeks of real use before it is sat;
a sitting before that measures the picture, not what you hold of the code. The unfamiliar repository is %(other)s.</p>
<p><a class="go" id="start" href="t01.html">Start</a> <button id="clear">Clear earlier answers</button></p>
<div id="done" hidden><h1>Done</h1><p>Save this as <code>lab/runs/gatef-&lt;date&gt;.json</code> and run
<code>python3 lab/gate_f.py --score</code> on it.</p><textarea id="out" readonly></textarea></div>
<script>(function(){const all=JSON.parse(localStorage.getItem('gf')||'[]');
 if(location.hash==='#done'&&all.length){document.getElementById('done').hidden=false;
  document.getElementById('out').value=JSON.stringify({dry:false,built:%(built)s,answers:all},null,1);}
 document.getElementById('clear').onclick=()=>{localStorage.removeItem('gf');location.hash='';location.reload();};
 document.getElementById('start').onclick=()=>{localStorage.removeItem('gf');};})();</script></main>
"""

def build(where, own, other, trials):
    where.mkdir(parents=True, exist_ok=True)
    rows = plan(own, other, trials)
    total = len(rows)
    for k, row in enumerate(rows, 1):
        stem = "t%02d" % k
        true, twin = row["snap"], scramble(row["snap"], row["seed"])
        a, b = (true, twin) if row["true"] == "left" else (twin, true)
        for tag, snap in (("a", a), ("b", b)):
            (where / ("%s-%s.html" % (stem, tag))).write_text(tree_watch.static_page(snap) + QUIET, encoding="utf-8")
        meta = {"trial": k, "kind": row["kind"], "repo": row["repo"], "seed": row["seed"], "true": row["true"],
                "next": "t%02d.html" % (k + 1) if k < total else "index.html#done"}
        (where / (stem + ".html")).write_text(PAGE % {"n": k, "total": total, "repo": row["repo"], "stem": stem,
                                                       "meta": json.dumps(meta)}, encoding="utf-8")
        row["moved"] = twin["moved"]
    start = time.strftime("%Y-%m-%d", time.localtime(own["start"])) if own.get("start") else "an unknown date"
    (where / "index.html").write_text(INDEX % {"total": total, "repo": own["name"], "start": start,
                                              "other": other["name"], "built": json.dumps(time.strftime("%Y-%m-%d"))},
                                     encoding="utf-8")
    return rows

def sit_dry(where, rows):
    """The harness answers itself, so the pages, the storage and the scoring are checked."""
    out = []
    with browser.launched() as br:
        ctx = br.new_context(viewport={"width": 1280, "height": 900})
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        for k, row in enumerate(rows, 1):
            pg.goto((where / ("t%02d.html" % k)).as_uri())
            pg.wait_for_timeout(500)
            pg.click('#gf button[data-side="%s"]' % row["true"])
            pg.wait_for_timeout(200)
        pg.wait_for_url(lambda u: u.endswith("#done"), timeout=10000)
        out = json.loads(pg.evaluate("() => localStorage.getItem('gf') || '[]'"))
        ctx.close()
    if errs:
        raise SystemExit("page error: " + errs[0])
    return out

def score(path):
    doc = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    rows = doc["answers"] if isinstance(doc, dict) else doc
    dry = isinstance(doc, dict) and doc.get("dry")
    sets = {}
    for r in rows:
        sets.setdefault(r["kind"], []).append(r)
    print("%-12s%6s%8s%12s" % ("set", "n", "right", "median ms"))
    stat = {}
    for kind in ("own", "unfamiliar"):
        g = sets.get(kind, [])
        if not g:
            continue
        right = sum(1 for r in g if r["right"])
        med = st.median(r["ms"] for r in g)
        stat[kind] = (len(g), right, med)
        print("%-12s%6d%8d%12.0f" % (kind, len(g), right, med))
    if dry:
        print("\nGATE F′  VOID — a --dry file: the harness answered itself, correctly and at once")
        return
    if any(stat.get(k, (0,))[0] < 6 for k in ("own", "unfamiliar")):
        print("\nGATE F′  VOID — fewer than six answers in a set")
        return
    n_own, r_own, t_own = stat["own"]
    n_oth, r_oth, t_oth = stat["unfamiliar"]
    own_ok, oth_ok, fast = r_own >= 5, r_oth <= 4, t_own < t_oth
    print("\n    own %d of %d right, needs 5 of 6  ->  %s" % (r_own, n_own, "ok" if own_ok else "SHORT"))
    print("    unfamiliar %d of %d right, at most 4 of 6  ->  %s" % (r_oth, n_oth, "ok" if oth_ok else "TOO MANY"))
    print("    own median %.0f ms against unfamiliar %.0f ms  ->  %s" % (t_own, t_oth, "faster" if fast else "NOT FASTER"))
    verdict = "PASS" if own_ok and oth_ok and fast else "FAIL"
    print("\nGATE F′  %s — %s" % (verdict,
          "the difference is learned: a pass licenses a study, never concludes one" if verdict == "PASS"
          else "either the shape is not held, or whatever is read is a property of the picture"))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", metavar="DIR")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--score", metavar="FILE")
    ap.add_argument("--scramble", action="store_true")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--unfamiliar", default=UNFAMILIAR)
    ap.add_argument("--trials", type=int, default=6)
    ap.add_argument("--seed", type=int, default=SEED)
    args = ap.parse_args()
    if args.score:
        score(args.score)
        return
    if args.scramble:
        twin = scramble(own_snapshot(args.repo), args.seed)
        print(json.dumps(twin, separators=(",", ":")))
        return
    own, other = own_snapshot(args.repo), unfamiliar_snapshot(args.unfamiliar)
    if args.build:
        where = pathlib.Path(args.build).expanduser().resolve()
        rows = build(where, own, other, args.trials)
        print("%d trial pages in %s; substance moved across directories in %.0f%% to %.0f%% of files"
              % (len(rows), where, 100 * min(r["moved"] for r in rows), 100 * max(r["moved"] for r in rows)))
        print("open %s" % (where / "index.html"))
        return
    if args.dry:
        where = OUT / time.strftime("%Y%m%d-%H%M%S")
        rows = build(where, own, other, args.trials)
        answers = sit_dry(where, rows)
        out = where / "answers.json"
        out.write_text(json.dumps({"dry": True, "answers": answers}, indent=1), encoding="utf-8")
        print("%d answers in %s\n" % (len(answers), out))
        score(out)
        return
    for k, row in enumerate(plan(own, other, args.trials), 1):
        print("t%02d  %-11s%-12s seed %d  true on the %s" % (k, row["kind"], row["repo"], row["seed"], row["true"]))

if __name__ == "__main__":
    main()
