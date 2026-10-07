"""Gate 0 — does the tree complete the file list, at no cost to reading it.

    python3 lab/gate0.py --dry            build every page, answer correctly, check the harness
    python3 lab/gate0.py --run            sit the gate, one block at a time, headed browser
    python3 lab/gate0.py --score FILE     the table and the verdict
    python3 lab/gate0.py --cover          how much of the list actually sits over the drawing

The first version of this gate was a competition: plant against list, one panel or the other.
That was the wrong question, and Niv said so (2026-09-14): he never expected the tree to beat
the list, and half expected the opposite. What he expects is that the tree **completes** what
the list under-serves at a glance — and that its final form is a watermark, the drawing lying
behind the ordinary file tree rather than beside it.

So the two conditions are the list alone and the list over the tree. Same panel, same rows,
same reading. Only the layer behind the text changes.

  list    the file tree, the canvas hidden. Layout untouched, so the rows sit identically.
  behind  the same file tree with the drawing under it. This is the product as it ships from
          0.5.12: the list floats over the canvas, the drawing is no longer pushed aside, it
          sits at --wm opacity (0.38 dark, 0.45 light) and every row carries a halo. The lab
          adds nothing to this condition — it only takes the drawing away for the control.

This is also the right way to face the one documented failure of this class of tool — subjects
slower with the richer, more natural tree, the gap widening with branching factor, while
reporting it felt better (KNOWLEDGE_BASE.md D5). That failure was a *replacement*. A layer that
costs nothing is a different bet, and this gate measures both halves of it: what it adds, and
what it costs.

Pre-registered, 2026-09-14, before any trial was run:

  Population  six repositories, frozen below, none of them Niv's own and none famous enough to
              answer from memory: sinatra, Slim, quartznet, mdBook, chi, gson.
  Design      each repository seen once per condition, with disjoint question sets, in a seeded
              order that never puts a repository's two blocks together.
  Measure     milliseconds from the question appearing to the answer being clicked, taken by
              the machine; correctness scored against the manifest.
  Asymmetry   the list's rows carry numbers, and which number decides who is handed the answer.
              A folder row shows a FILE COUNT, never a line count; the root row shows the
              repository's file count.

                O1 most code by lines      the list does not state it: folders must be opened
                O2 over half by lines      the list does not state it
                O3 most changed lately     the list does not state it, and its folders start
                                           closed
                O4 how many files          the list states it, in the root row
                P1 does a file exist       neither states it
                P2 files directly inside   the list states it, in that folder's row

  GAIN        on O1, O2 and O3 — the three the list does not answer — the watermark is at least
              20% faster on at least two of them.
  COST        on O4, P1 and P2 — the three the list answers in a row — the watermark is no more
              than 10% slower than the bare list on any of them.
  PASS        gain and cost both met, and overview correctness no more than 10 points below the
              bare list.
  VOID        overview correctness under 50%, or a --dry file.
  Leaks       the stamp, the stats line and the three count cards are hidden in both
              conditions. They state the file count and the touched count in words.
  Blinding    there is none and none is possible: the condition is the stimulus. The machine
              takes the time and the manifest scores the answer, so the observer cannot report
              a number he prefers — but he can trade speed for accuracy, and he wants one
              result. n=1, three trials per question per condition, no variance estimate: a
              pass is a reason to run a real study, never a result.

  SAT 2026-09-14, 36 answers, and the verdict is VOID — because the instrument failed, not
  because the tree did. Three errors, all mine, recorded here so the next version does not
  repeat them:

    1. The control could not answer either. From the file list alone, overview correctness was
       17% — below the 25% a four-way guess gives. A comparison whose baseline is guessing
       measures nothing. The questions ask about lines while the list shows file counts, and
       its folders start closed, so O1, O2 and O3 are not answerable at a glance from either
       panel. Times ran 6 to 87 seconds: that is puzzle-solving, not a glance.
    2. Every question-by-condition cell holds three DIFFERENT repositories, and the two cells
       never share one — O1 behind was quartznet, chi, sinatra while O1 list was gson, Slim,
       mdBook. Any difference is confounded with how hard those repositories are. Blocks were
       counterbalanced; the materials inside them were not.
    3. The instructions and the void rule contradict each other. The page said "answer fast,
       not carefully" and "don't worry about a wrong answer", and then the rule voided the run
       for correctness under 50%. He did what he was told.

  What survived: in the watermark condition he was both faster on the two questions the list
  cannot answer (O1 +31%, O2 +15%) and 25 points more correct across the overview set, 42%
  against 17%. At n=12 per cell that difference is not significant (Fisher p ~ 0.19) and it
  rides on the confound above. It is a reason to rebuild the gate, not a result.

  Expected, before any trial: a gain on O1 and O2, because canopy mass is what the list makes
  you open folders to see, and on O3 because the state colours survive dimming better than the
  wood does. Little or no cost, because the text layer is unchanged and the halo protects it.
  A cost that does appear is the finding that matters most: a watermark that distracts is worse
  than no watermark, however pretty.
"""

import argparse, json, pathlib, random, statistics as st, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lab import browser  # puts the product's server directory on the path
import tree_watch
from channels import CORPUS2, docs_in

OUT = browser.OUTCOMES / "gate0"
SEED = 20260914

# Frozen with the pre-registration. One per family, chosen away from the owner's own ecosystem
# and away from the repositories a reader answers from memory.
REPOS = ["sinatra", "Slim", "quartznet", "mdBook", "chi", "gson"]

SETS = (("O1", "O3", "P1"), ("O2", "O4", "P2"))


def tops(snap):
    d = {}
    for f in snap["files"]:
        top = f["p"].split("/")[0] if "/" in f["p"] else "(root)"
        e = d.setdefault(top, {"ln": 0, "n": 0, "fresh": 0, "direct": 0})
        e["ln"] += f["ln"]
        e["n"] += 1
        if f["s"] == "M":
            e["fresh"] += 1
        if f["p"].count("/") == 1:
            e["direct"] += 1
    return d


def questions(snap, rng):
    t = tops(snap)
    by_ln = sorted(t, key=lambda k: -t[k]["ln"])
    by_n = sorted(t, key=lambda k: -t[k]["n"])
    total = sum(e["ln"] for e in t.values()) or 1
    n = len(snap["files"])
    names = [f["p"].rsplit("/", 1)[-1] for f in snap["files"]]
    real = rng.choice(names)
    fake = "".join(reversed(real.split(".")[0])) + "." + (real.split(".")[-1] if "." in real else "txt")
    hit = rng.random() < 0.5
    dir_q = by_n[min(1, len(by_n) - 1)]
    direct = t[dir_q]["direct"]
    counts = sorted({direct, max(0, direct // 2), direct * 2 + 1, direct + max(3, direct // 3)})
    q = {
        "O1": ("overview", "Which top-level folder holds the most code?",
               by_ln[:4], by_ln[0]),
        "O2": ("overview", "Is more than half of this repository's code under one top-level folder?",
               ["yes", "no"], "yes" if t[by_ln[0]]["ln"] / total > 0.5 else "no"),
        "O3": ("overview", "Which top-level folder has had the most files changed lately?",
               by_n[:4], max(t, key=lambda k: t[k]["fresh"])),
        "O4": ("overview", "About how many files are in this repository?",
               ["under 250", "250 to 600", "600 to 2000", "over 2000"],
               "under 250" if n < 250 else "250 to 600" if n < 600 else "600 to 2000" if n < 2000 else "over 2000"),
        "P1": ("precise", "Is there a file called %s anywhere in this repository?"
               % (real if hit else fake), ["yes", "no"], "yes" if hit else "no"),
        "P2": ("precise", "How many files sit directly inside %s/ ?" % dir_q,
               [str(c) for c in counts], str(direct)),
    }
    out = {}
    for k, (kind, text, opts, ans) in q.items():
        opts = list(dict.fromkeys(opts))
        if ans not in opts:
            opts = [ans] + opts[:3]
        rng.shuffle(opts)
        out[k] = {"id": k, "kind": kind, "text": text, "options": opts, "answer": ans}
    return out


BAR = """
<style>#g0{position:fixed;left:0;right:0;top:0;z-index:9999;background:#1b1b20;color:#eee;
 padding:10px 14px;font:15px system-ui;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
#g0 b{font-weight:600}#g0 button{font:14px system-ui;padding:6px 12px;border-radius:6px;
 border:1px solid #555;background:#2a2a31;color:#eee;cursor:pointer}#g0 button:hover{background:#3a3a44}
body{padding-top:56px}#treelist-toggle,.zoomctl{display:none!important}
/* Both conditions lose the chrome that answers the questions outright: the stamp says how many
   files are tracked and how many were touched, the stats line repeats it, and the count cards
   spell it out. The legend card stays, because a plant without it is a different test. */
#stamp,#treestats,aside .card:nth-child(-n+3){display:none!important}
/* The watermark is the product's own now (0.5.12): the drawing lies under the list at --wm
   opacity and is no longer pushed aside. All the lab does is take it away for the control,
   and it takes it away with visibility so the rows do not move (2026-09-14). */
body.g0-list #cv{visibility:hidden!important}
</style>
<div id="g0"><span id="g0n"></span><b id="g0q"></b><span id="g0o"></span></div>
<script>
(function(){const Q=window.__G0Q,out=[];let i=-1,t0=0;
 document.body.classList.add('g0-'+window.__G0COND);
 const bar=document.getElementById('g0'),qn=document.getElementById('g0n'),qt=document.getElementById('g0q'),qo=document.getElementById('g0o');
 function next(){i++;if(i>=Q.length){window.__G0DONE=out;bar.textContent='done';return;}
  const q=Q[i];qn.textContent=(i+1)+' / '+Q.length;qt.textContent=q.text;qo.textContent='';
  for(const o of q.options){const b=document.createElement('button');b.textContent=o;
   b.onclick=()=>{out.push({id:q.id,kind:q.kind,pick:o,right:o===q.answer,ms:Math.round(performance.now()-t0)});next();};
   qo.appendChild(b);}
  t0=performance.now();}
 window.__G0START=next;})();
</script>
"""


def build(snap, condition, qs, where):
    where.mkdir(parents=True, exist_ok=True)
    html = tree_watch.static_page(snap)
    html += "\n<script>window.__G0Q=%s;window.__G0COND=%s;</script>\n%s" % (
        json.dumps(qs), json.dumps(condition), BAR)
    path = where / ("%s-%s.html" % (snap["name"].replace("/", "_"), condition))
    path.write_text(html, encoding="utf-8")
    return path


def blocks():
    rng = random.Random(SEED)
    docs = dict(docs_in(CORPUS2))
    plan = []
    for i, name in enumerate(REPOS):
        snap = browser.snapshot_from(docs[name])
        qs = questions(snap, random.Random(SEED + i))
        # the set has to follow the condition, not the block order, or every question is asked
        # of one panel only and there is nothing to compare (2026-09-14)
        for cond in (("behind", "list") if i % 2 == 0 else ("list", "behind")):
            which = SETS[(i + (0 if cond == "behind" else 1)) % 2]
            plan.append({"repo": name, "condition": cond, "snap": snap,
                         "questions": [qs[k] for k in which]})
    rng.shuffle(plan)
    for a in range(1, len(plan)):
        if plan[a]["repo"] == plan[a - 1]["repo"]:
            plan[a], plan[(a + 2) % len(plan)] = plan[(a + 2) % len(plan)], plan[a]
    return plan


# How much of the list actually sits over the drawing. The watermark is only a watermark where
# the canopy reaches that far left, and on four of the six it does not reach at all — so this is
# what tells us, afterwards, which repositories could have carried a cost (2026-09-14).
COVER = """() => {
  const cr = cv.getBoundingClientRect();
  const toX = px => (px - cr.left - VIEW.x) / VIEW.s, toY = py => (py - cr.top - VIEW.y) / VIEW.s;
  const rows = [...document.querySelectorAll('nav#treelist .row')].map(el => {
    const r = el.getBoundingClientRect();
    return {x0: toX(r.left), x1: toX(r.right), y0: toY(r.top), y1: toY(r.bottom)};
  });
  const hit = (r, x, y, pad) => x >= r.x0 - pad && x <= r.x1 + pad && y >= r.y0 - pad && y <= r.y1 + pad;
  let over = 0;
  for (const r of rows) {
    let ink = false;
    for (const g of HITS) {
      if (g.t === 'l') { if (hit(r, g.x, g.y, g.r)) { ink = true; break; } }
      else { for (let t = 0; t <= 1.0001; t += 0.05) {
        if (hit(r, g.x1 + (g.x2 - g.x1) * t, g.y1 + (g.y2 - g.y1) * t, g.w / 2)) { ink = true; break; } }
        if (ink) break; }
    }
    if (ink) over++;
  }
  return [rows.length, over];
}"""


def cover():
    plan = {b["repo"]: b for b in blocks() if b["condition"] == "behind"}
    where = OUT / "cover"
    print("%-10s%8s%8s%24s" % ("repo", "files", "rows", "rows over the drawing"))
    with browser.launched() as br:
        for name in sorted(plan, key=lambda n: len(plan[n]["snap"]["files"])):
            b = plan[name]
            pg = br.new_page(viewport={"width": 1280, "height": 900}, color_scheme="dark")
            pg.goto(build(b["snap"], "behind", b["questions"], where).as_uri())
            pg.wait_for_timeout(700)
            pg.evaluate("() => { halos = () => {}; treelist.mount(); }")
            pg.wait_for_timeout(300)
            n, over = pg.evaluate(COVER)
            pg.close()
            print("%-10s%8d%8d%18d (%2.0f%%)"
                  % (name, len(b["snap"]["files"]), n, over, 100.0 * over / max(1, n)))

def sit(headed):
    plan = blocks()
    where = OUT / time.strftime("%Y%m%d-%H%M%S")
    rows = []
    with browser.launched() as br:
        for b in plan:
            path = build(b["snap"], b["condition"], b["questions"], where)
            pg = br.new_page(viewport={"width": 1280, "height": 900}, color_scheme="dark")
            pg.goto(path.as_uri())
            pg.wait_for_timeout(600)
            pg.evaluate("() => { treelist.mount(); }")
            pg.wait_for_timeout(300)
            pg.evaluate("() => window.__G0START()")
            if not headed:
                for q in b["questions"]:
                    pg.click("#g0o >> text=\"%s\"" % q["answer"])
            pg.wait_for_function("() => window.__G0DONE", timeout=0 if headed else 30000)
            for r in pg.evaluate("() => window.__G0DONE"):
                rows.append(dict(r, repo=b["repo"], condition=b["condition"]))
            pg.close()
    where.mkdir(parents=True, exist_ok=True)
    out = where / "answers.json"
    out.write_text(json.dumps({"dry": not headed, "answers": rows}, indent=1), encoding="utf-8")
    print("%d answers in %s" % (len(rows), out))
    return out


def score(path):
    doc = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    dry = isinstance(doc, dict) and doc.get("dry")
    rows = doc["answers"] if isinstance(doc, dict) else doc
    def cut(kind, cond):
        return [r for r in rows if r["kind"] == kind and r["condition"] == cond]
    def per(qid, cond):
        return [r for r in rows if r["id"] == qid and r["condition"] == cond]
    print("%-10s%-8s%6s%10s%9s" % ("questions", "panel", "n", "median ms", "correct"))
    stat = {}
    for kind in ("overview", "precise"):
        for cond in ("behind", "list"):
            g = cut(kind, cond)
            if not g:
                continue
            med = st.median(r["ms"] for r in g)
            acc = sum(1 for r in g if r["right"]) / len(g)
            stat[(kind, cond)] = (med, acc, len(g))
            print("%-10s%-8s%6d%10.0f%8.0f%%" % (kind, cond, len(g), med, 100 * acc))
    if ("overview", "behind") not in stat or ("overview", "list") not in stat:
        raise SystemExit("both panels are needed for a verdict")
    print("\n%-4s%12s%10s%10s%22s" % ("", "watermark", "list", "faster", "what it decides"))
    gains, costs = [], []
    for qid in ("O1", "O2", "O3", "O4", "P1", "P2"):
        a, b = per(qid, "behind"), per(qid, "list")
        if not a or not b:
            continue
        pm, lm = st.median(r["ms"] for r in a), st.median(r["ms"] for r in b)
        faster = 100 * (1 - pm / lm)
        adds = qid in ("O1", "O2", "O3")
        (gains if adds else costs).append(faster)
        print("%-4s%12.0f%10.0f%9.0f%%%22s"
              % (qid, pm, lm, faster, "the gain" if adds else "the cost"))
    gain_ok = sum(1 for g in gains if g >= 20) >= 2
    cost_ok = all(c >= -10 for c in costs)
    print("\n    gain: %d of %d questions the list does not answer are 20%% faster, needs 2"
          % (sum(1 for g in gains if g >= 20), len(gains)))
    print("    cost: worst slowdown on the ones it does answer is %.0f%%, ceiling 10%%"
          % max(0.0, -min(costs) if costs else 0.0))
    pa, la = stat[("overview", "behind")][1], stat[("overview", "list")][1]
    print("\n    overview correctness: watermark %.0f%%, list %.0f%% (%+.0f points)"
          % (100 * pa, 100 * la, 100 * (pa - la)))
    if dry:
        print("\nGATE 0  VOID — this is a --dry file: the harness answered itself, correctly"
              " and instantly")
        return
    if pa < 0.5:
        print("\nGATE 0  VOID — the plant answered %.0f%% of the overview questions" % (100 * pa))
        return
    ok = gain_ok and cost_ok and (pa - la) >= -0.10
    print("\nGATE 0  %s — the tree has to add something the list does not give, and cost"
          " nothing where the list already answers" % ("PASS" if ok else "FAIL"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--score", metavar="FILE")
    ap.add_argument("--cover", action="store_true")
    args = ap.parse_args()
    if args.cover:
        cover()
    elif args.score:
        score(args.score)
    elif args.run:
        score(sit(True))
    elif args.dry:
        score(sit(False))
    else:
        for b in blocks():
            print("%-12s%-7s%s" % (b["repo"], b["condition"], " ".join(q["id"] for q in b["questions"])))


if __name__ == "__main__":
    main()
