"""Build Gate 0 as a bundle of pages that can be sat in a browser, with no install.

    python3 lab/gate0_web.py OUT_DIR

The local runner (lab/gate0.py --run) needs a checkout and playwright. This emits the same
twelve blocks as plain files: index.html to start and to finish, and t01..t12, each one the
product page for that repository and condition with the question bar on top. A page keeps its
answers in localStorage and navigates to the next; the last returns to index, which hands the
whole run to the artifact's store. Same questions, same order, same seed — only the delivery
changes (2026-09-14).
"""

import json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lab import browser  # puts the product's server directory on the path
import tree_watch
import gate0

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600&display=swap');
#g0{position:fixed;left:0;right:0;top:0;z-index:9999;background:#15151a;color:#f0f0f3;
 padding:12px 18px;display:flex;gap:14px;align-items:center;flex-wrap:wrap;
 font:500 16px/1.3 'Instrument Sans',system-ui,sans-serif;box-shadow:0 1px 0 #2b2b33}
#g0 .n{color:#8b8f99;font-variant-numeric:tabular-nums;font-size:14px;letter-spacing:.04em}
#g0 b{font-weight:600}
#g0 button{font:500 15px 'Instrument Sans',system-ui,sans-serif;padding:8px 16px;border-radius:8px;
 border:1px solid #3a3a44;background:#22222a;color:#f0f0f3;cursor:pointer}
#g0 button:hover{background:#2e2e38;border-color:#c8752e}
#g0 button:focus-visible{outline:2px solid #c8752e;outline-offset:2px}
body{padding-top:62px}
#treelist-toggle,.zoomctl{display:none!important}
#stamp,#treestats,aside .card:nth-child(-n+3){display:none!important}
body.g0-list #cv{visibility:hidden!important}
</style>"""

JS = """<script>
(function(){const Q=window.__G0Q,M=window.__G0M,out=[];let i=-1,t0=0;
 document.body.classList.add('g0-'+M.condition);
 const n=document.getElementById('g0n'),q=document.getElementById('g0q'),o=document.getElementById('g0o');
 function save(){const all=JSON.parse(localStorage.getItem('g0')||'[]');
  localStorage.setItem('g0',JSON.stringify(all.concat(out)));location.href=M.next;}
 function next(){i++;if(i>=Q.length){q.textContent='\\u2026';o.textContent='';return save();}
  const x=Q[i];n.textContent=M.at+i+' / '+M.total;q.textContent=x.text;o.textContent='';
  for(const c of x.options){const b=document.createElement('button');b.textContent=c;
   b.onclick=()=>{out.push({id:x.id,kind:x.kind,repo:M.repo,condition:M.condition,
    pick:c,right:c===x.answer,ms:Math.round(performance.now()-t0)});next();};
   o.appendChild(b);}
  t0=performance.now();}
 addEventListener('load',()=>{try{treelist.mount();}catch(e){}setTimeout(next,350);});})();
</script>"""

BAR = '<div id="g0"><span class="n" id="g0n"></span><b id="g0q">loading</b><span id="g0o"></span></div>'


def main():
    out = pathlib.Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    plan = gate0.blocks()
    total = sum(len(b["questions"]) for b in plan)
    at = 1
    for k, b in enumerate(plan, 1):
        nxt = "t%02d.html" % (k + 1) if k < len(plan) else "index.html#done"
        meta = {"repo": b["repo"], "condition": b["condition"], "next": nxt,
                "at": at, "total": total}
        at += len(b["questions"])
        html = tree_watch.static_page(b["snap"])
        html += "\n<script>window.__G0Q=%s;window.__G0M=%s;</script>\n%s\n%s\n%s" % (
            json.dumps(b["questions"]), json.dumps(meta), CSS, BAR, JS)
        (out / ("t%02d.html" % k)).write_text(html, encoding="utf-8")
    print("%d trial pages, %d questions, in %s" % (len(plan), total, out))


if __name__ == "__main__":
    main()
