"""Gate 0 — does the plant beat the file list already on the screen beside it.

    python3 lab/gate0.py --dry            build every page, answer correctly, check the harness
    python3 lab/gate0.py --run            sit the gate, one block at a time, headed browser
    python3 lab/gate0.py --score FILE     the table and the verdict

Every gate before this one is internal: whether the code separates, whether a channel adds
bits, whether the drawing holds still. None of them can see the failure the literature has
already documented — Cockburn & McKenzie 2000 found subjects *slower* with the richer, more
natural tree, the gap widening with branching factor, while reporting it felt better
(KNOWLEDGE_BASE.md D5). This gate is the answer to that, and it runs before anything is built
on top of the plant, because it can void everything after it.

The baseline is not a new tool. It is the file list the product already draws beside the
canvas: same data, same page, same reader. Only the panel changes.

Pre-registered, 2026-09-14, before any trial was run:

  Population  six repositories, frozen below, none of them the owner's own work and none of
              them famous enough to answer from memory.
  Design      each repository seen twice, once per condition, with disjoint question sets, in
              a seeded order that never puts a repository's two blocks together.
  Measure     milliseconds from the question appearing to the answer being clicked, taken by
              the machine; correctness scored against the manifest. An observer's enthusiasm
              cannot move either number, which is what makes N=1 worth running at all.
  Asymmetry   stated rather than pretended away, because the first version of this gate hid
              it. The list's rows carry numbers, and which number decides who is handed the
              answer: a folder row shows a FILE COUNT, never a line count, and the root row
              shows the repository's file count.

                O1 most code by lines      the list does not state it: folders must be opened
                O2 over half by lines      the list does not state it
                O3 most changed lately     the list does not state it, and its folders start
                                           closed, so it is the plant's easiest question
                O4 how many files          THE LIST STATES IT, in the root row
                P1 does a file exist       neither states it
                P2 files directly inside   the list states it, in that folder's row

  PASS        the plant is at least 20% faster by median on EACH of O1, O2 and O3 — every
              overview question that is not already conceded — and the four-question overview
              pool is no more than 10 points below the list on correctness.
  FAIL        anything less. O4 is conceded to the list by construction and is excluded from
              the speed rule; its correctness still counts.
  VOID        plant correctness below 50% — the plant is not answering these questions and
              the speed number means nothing. Also void on a --dry file.
  Recorded    the two precise questions are not part of the verdict. C1 says the metaphor
              loses there and the list should win; if the plant wins those too, the questions
              were too easy and the gate is rerun, not passed.
  Leaks       the stamp, the stats line and the three count cards are hidden in both
              conditions. They state the file count and the touched count in words, which is
              O4 and half of O3, and a question answered from a caption measures nothing.
  Blinding    there is none, and none is possible: the condition is the stimulus. The machine
              takes the time and the manifest scores the answer, so the observer cannot report
              a number he prefers — but he can trade speed for accuracy, and he wants one
              result. This is the bias KNOWLEDGE_BASE.md C1 names in CodeCity, where the
              tool's own author was one of the experimenters. n=1 with 3 trials per question
              per panel, and no variance estimate: a pass here is a reason to run a real
              study, never a result.

  Expected, written before any trial and revised twice — once after looking at what the list
  shows, once after an adversarial review found the first pass rule rigged: the plant takes
  O1, O2 and O3, the list takes O4 and both precise questions. Under the per-question rule
  the prediction is a PASS, and that prediction is worth much less than the earlier one,
  because the three questions the plant must win are the three the list does not answer in a
  row. What the gate can still show is the size of the margin and whether correctness holds.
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
body{padding-top:56px}body.g0-plant #treelist-toggle{display:none!important}
/* both panels lose the chrome that answers the questions outright: the stamp says how many
   files are tracked and how many were touched, the stats line repeats it, and the count cards
   spell it out. The legend card stays, because a plant without it is a different test. */
#stamp,#treestats,aside .card:nth-child(-n+3){display:none!important}
body.g0-list #cv,body.g0-list .zoomctl,body.g0-list #treelist-toggle{display:none!important}
body.g0-list nav#treelist{position:static!important;width:auto!important;max-width:none!important;
 height:auto!important;max-height:none!important;inset:auto!important}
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
        for cond in (("plant", "list") if i % 2 == 0 else ("list", "plant")):
            which = SETS[(i + (0 if cond == "plant" else 1)) % 2]
            plan.append({"repo": name, "condition": cond, "snap": snap,
                         "questions": [qs[k] for k in which]})
    rng.shuffle(plan)
    for a in range(1, len(plan)):
        if plan[a]["repo"] == plan[a - 1]["repo"]:
            plan[a], plan[(a + 2) % len(plan)] = plan[(a + 2) % len(plan)], plan[a]
    return plan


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
            pg.evaluate("() => { treelist.%s(); }" % ("mount" if b["condition"] == "list" else "unmount"))
            pg.wait_for_timeout(200)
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
        for cond in ("plant", "list"):
            g = cut(kind, cond)
            if not g:
                continue
            med = st.median(r["ms"] for r in g)
            acc = sum(1 for r in g if r["right"]) / len(g)
            stat[(kind, cond)] = (med, acc, len(g))
            print("%-10s%-8s%6d%10.0f%8.0f%%" % (kind, cond, len(g), med, 100 * acc))
    if ("overview", "plant") not in stat or ("overview", "list") not in stat:
        raise SystemExit("both panels are needed for a verdict")
    print("\n%-4s%10s%10s%10s%9s" % ("", "plant ms", "list ms", "faster", "counts"))
    decided = True
    for qid in ("O1", "O2", "O3", "O4", "P1", "P2"):
        a, b = per(qid, "plant"), per(qid, "list")
        if not a or not b:
            continue
        pm, lm = st.median(r["ms"] for r in a), st.median(r["ms"] for r in b)
        gain = 100 * (1 - pm / lm)
        counts = qid in ("O1", "O2", "O3")
        if counts and gain < 20:
            decided = False
        print("%-4s%10.0f%10.0f%9.0f%%%9s" % (qid, pm, lm, gain, "yes" if counts else "-"))
    pa, la = stat[("overview", "plant")][1], stat[("overview", "list")][1]
    print("\n    overview correctness: plant %.0f%%, list %.0f%% (%+.0f points)"
          % (100 * pa, 100 * la, 100 * (pa - la)))
    if dry:
        print("\nGATE 0  VOID — this is a --dry file: the harness answered itself, correctly"
              " and instantly")
        return
    if pa < 0.5:
        print("\nGATE 0  VOID — the plant answered %.0f%% of the overview questions" % (100 * pa))
        return
    ok = decided and (pa - la) >= -0.10
    print("\nGATE 0  %s — pass needs 20%% faster on each of O1, O2 and O3, and overview"
          " correctness no more than 10 points below the list" % ("PASS" if ok else "FAIL"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--score", metavar="FILE")
    args = ap.parse_args()
    if args.score:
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
