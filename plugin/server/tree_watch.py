"""Serve the repo's file tree, colour-coded by git state, live over SSE."""
import argparse, hashlib, json, os, subprocess, threading, time
import http.server
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START_STR = "2026-09-05 17:40"
START_EPOCH = int(time.mktime(time.strptime(START_STR, "%Y-%m-%d %H:%M")))
SKIP_DIRS = ("node_modules/", ".build/", ".git/", "console-app/dist/", "console-app/.angular/")
STATE = {"data": None, "hash": None, "version": 0}
LOCK = threading.Lock()
LS_CACHE = {"mtime": None, "files": set()}
LOG_CACHE = {"head": None, "history": {}}

def run(a):
    return subprocess.run(["git"] + a, cwd=REPO, capture_output=True, text=True).stdout
def skip(p):
    if p.startswith("data/"):
        parts = p.split("/")
        return not (len(parts) >= 3 and parts[2] == "baseline")
    return any(p.startswith(d) for d in SKIP_DIRS)
def refresh_tracked():
    try: mt = os.path.getmtime(os.path.join(REPO, ".git", "index"))
    except OSError: mt = None
    if mt == LS_CACHE["mtime"]: return LS_CACHE["files"]
    LS_CACHE["mtime"], LS_CACHE["files"] = mt, set(run(["ls-files"]).splitlines())
    return LS_CACHE["files"]
def hist_letter(code):
    return code[0] if code[0] in "AMDR" else "M"
def refresh_log():
    head = run(["rev-parse", "HEAD"]).strip()
    if head == LOG_CACHE["head"]: return LOG_CACHE["history"]
    out = run(["log", "--since=" + START_STR, "--name-status", "--format=@@%h|%ct|%s"])
    history, ctime, subj = {}, None, None
    for line in out.splitlines():
        if line.startswith("@@"):
            _, ctime_s, subj = line[2:].split("|", 2)
            ctime = int(ctime_s)
        elif "\t" in line and ctime is not None:
            path = line.split("\t")[-1]
            if path not in history: history[path] = (ctime, hist_letter(line.split("\t")[0]), subj)
    LOG_CACHE["head"], LOG_CACHE["history"] = head, history
    return history
def wt_letter(code):
    if code == "??": return "U"
    if "D" in code: return "D"
    if "R" in code: return "R"
    return "A" if "A" in code else "M"
def file_mtime(p):
    try: return int(os.stat(os.path.join(REPO, p)).st_mtime)
    except OSError: return 0
_sha = run(["rev-list", "-1", "--before=" + START_STR, "HEAD"]).strip()
START_TRACKED = len(run(["ls-tree", "-r", "--name-only", _sha]).splitlines()) if _sha else 0
def snapshot():
    tracked, history, wt = refresh_tracked(), refresh_log(), {}
    for line in run(["status", "--porcelain", "--untracked-files=all"]).splitlines():
        if not line: continue
        code, rest = line[:2], line[3:]
        wt[rest.split(" -> ", 1)[-1].strip().strip('"')] = wt_letter(code)
    now, files, seen = int(time.time()), [], set()
    for path, letter in wt.items():
        if skip(path): continue
        h = history.get(path)
        files.append({"p": path, "s": letter, "t": h[0] if h else now, "n": 1, "m": h[2] if h else "", "mt": 0 if letter == "D" else file_mtime(path)})
        seen.add(path)
    for path in tracked:
        if path in seen or skip(path): continue
        h = history.get(path)
        letter = h[1] if h else "F"
        files.append({"p": path, "s": letter, "t": h[0] if h else 0, "n": 1, "m": h[2] if h else "", "mt": 0 if letter == "D" else file_mtime(path)})
        seen.add(path)
    for path, h in history.items():
        if path in seen or path in tracked or skip(path) or h[1] != "D": continue
        files.append({"p": path, "s": "D", "t": h[0], "n": 1, "m": h[2], "mt": 0})
        seen.add(path)
    changed = sum(1 for f in files if f["s"] != "F")
    return {"generated": now, "start": START_EPOCH, "tracked": len(tracked), "start_tracked": START_TRACKED, "changed": changed, "files": files, "name": os.path.basename(REPO)}
def snap_hash(data):
    key = sorted((f["p"], f["s"], f["t"], f["mt"]) for f in data["files"])
    return hashlib.sha1(repr(key).encode()).hexdigest()
def updater():
    while True:
        try:
            data = snapshot()
            h = snap_hash(data)
            with LOCK:
                STATE["data"] = data
                if h != STATE["hash"]: STATE["hash"], STATE["version"] = h, STATE["version"] + 1
        except Exception: pass
        time.sleep(1)

PAGE = """<!doctype html><meta charset="utf-8"><title>reticle-access tree</title><meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{--bg:#fff;--surface:#f7f7f9;--ink:#1d1d1f;--muted:#6b7280;--line:#e5e7eb;--wood:#8a6a4a;--orange:#f07a1d;--frozen:#c7cbd1;--added:#2f9e5f;--mod:#d98b13;--ren:#4b78c9;--del:#c0392b;--flight:#f07a1d}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#121214;--surface:#1b1b1f;--ink:#f2f2f4;--muted:#9a9ea8;--line:#2a2a30;--wood:#b08a5e;--orange:#ff9340;--frozen:#4a4d55;--added:#5ec98a;--mod:#f0b04a;--ren:#7ea2e8;--del:#ef7d70;--flight:#ff9340}}
:root[data-theme="dark"]{--bg:#121214;--surface:#1b1b1f;--ink:#f2f2f4;--muted:#9a9ea8;--line:#2a2a30;--wood:#b08a5e;--orange:#ff9340;--frozen:#4a4d55;--added:#5ec98a;--mod:#f0b04a;--ren:#7ea2e8;--del:#ef7d70;--flight:#ff9340}
*{box-sizing:border-box} body{background:var(--bg);color:var(--ink);font:14px/1.4 -apple-system,system-ui,sans-serif;margin:0;font-variant-numeric:tabular-nums} .wrap{max-width:1320px;margin:0 auto;padding:20px 22px 40px} header{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px 24px;border-bottom:1px solid var(--line);padding-bottom:12px;margin-bottom:12px} h1{font-size:19px;font-weight:600;margin:0} .sub{color:var(--muted);font-size:13px}
nav.crumb{margin:0 0 8px;font-size:13px;color:var(--muted)} nav.crumb button{font:inherit;border:none;background:none;color:var(--ink);cursor:pointer;padding:2px 5px;border-radius:4px} nav.crumb button:hover{background:var(--surface)}
.layout{display:grid;grid-template-columns:minmax(0,1fr) 290px;gap:20px} @media (max-width:900px){.layout{grid-template-columns:1fr}} #cv{width:100%;height:70vh;display:block;background:var(--surface);border:1px solid var(--line);border-radius:12px;touch-action:none} #cv:focus{outline:none} #cv:focus-visible{outline:2px solid var(--orange);outline-offset:2px}
.tip{position:fixed;z-index:9;display:none;width:300px;box-sizing:border-box;background:var(--surface);border:1px solid var(--line);border-radius:8px;padding:10px 12px;pointer-events:none;box-shadow:0 6px 18px rgba(0,0,0,.16);text-align:left} .tip .name{font-size:13px;font-weight:700;overflow-wrap:anywhere} .tip .path{font-size:11px;color:var(--muted);font-family:ui-monospace,monospace;overflow-wrap:anywhere;margin-top:2px} .tip .state{display:flex;align-items:baseline;justify-content:space-between;gap:8px;margin-top:5px;font-size:12px} .tip .dot{width:8px;height:8px;border-radius:50%;display:inline-block;margin-right:5px} .tip .when{color:var(--muted)} .tip .subject{font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:5px} .tip .files{font-size:12px;margin-top:5px} .tip .tally{font-size:12px;margin-top:5px} .tip .tally span{margin-right:8px}
aside{position:sticky;top:12px;align-self:start;display:flex;flex-direction:column;gap:12px} .card{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 14px} .card h2{font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:0 0 8px;font-weight:600} .kv{display:grid;grid-template-columns:1fr auto;gap:3px 10px} .kv b{font-weight:600}
.recent{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:2px} .recent li{display:flex;gap:6px;align-items:baseline;font-size:12px} .recent button{font:inherit;border:none;background:none;color:var(--ink);cursor:pointer;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;padding:1px 0;flex:1} .recent button:hover{text-decoration:underline} .recent .age{color:var(--muted);font-size:11px;flex:none}
.ctl{display:flex;flex-wrap:wrap;gap:6px} button.pill{font:inherit;font-size:12px;padding:3px 9px;border:1px solid var(--line);border-radius:999px;background:var(--bg);color:var(--ink);cursor:pointer;display:inline-flex;align-items:center;gap:5px} button.pill[aria-pressed="false"]{opacity:.45} .sw{width:9px;height:9px;border-radius:50%;display:inline-block} .foot{color:var(--muted);font-size:11.5px;margin-top:16px}
</style>
<div class="wrap"><header><h1>reticle-access &middot; the tree, growing</h1><span class="sub" id="stamp"></span></header>
<div class="layout"><div><nav class="crumb" id="crumb"></nav><canvas id="cv" tabindex="0"></canvas></div>
<aside><div class="card"><h2>Counts</h2><div class="kv" id="counts"></div></div><div class="card"><h2>Since start</h2><div class="kv" id="since"></div></div><div class="card"><h2>Last 60 s</h2><ul class="recent" id="recent"></ul></div><div class="card"><h2>Show</h2><div class="ctl" id="ctl"></div></div></aside></div>
<div class="foot">Hover a leaf or a branch for its name. Click a branch to zoom in, Escape to go up.</div></div>
<div class="tip" id="tip"></div>
<script>
const NAMES={F:'frozen',A:'added',M:'modified',R:'moved',D:'deleted',U:'in flight'},ORDER=['A','M','R','D','U','F'],KEY={F:'frozen',A:'added',M:'mod',R:'ren',D:'del',U:'flight'},filters={F:1,A:1,M:1,R:1,D:1,U:1};
let DATA=null,OFFSET=0,FOCUS=null,HITS=[],BASE=null,HOVER=null,TABI=-1,CC={};
const cv=document.getElementById('cv'),X=cv.getContext('2d'),tip=document.getElementById('tip'),RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const nowSrv=()=>Date.now()/1000-OFFSET,cssv=k=>getComputedStyle(document.body).getPropertyValue('--'+k).trim(),TAU=Math.PI*2;
const age=f=>(f.s==='D'||!f.mt)?1e9:Math.max(0,nowSrv()-f.mt);
const ago=a=>a>1e8?'--':a<60?Math.round(a)+' s':a<3600?Math.round(a/60)+' min':Math.round(a/3600)+' h';
const dirOf=p=>p.includes('/')?p.slice(0,p.lastIndexOf('/')):'';
const fmt=t=>t?new Date(t*1000).toLocaleString('en-GB',{day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit'}):'';
function hash(s){let h=2166136261;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619);}return (h>>>0)/4294967296;}
function build(files){const root={n:'root',p:'',d:{},f:[],c:0,h:0,st:{}};for(const f of files){const parts=f.p.split('/');let node=root;const chain=[root];for(let i=0;i<parts.length-1;i++){const k=parts[i];node=node.d[k]||(node.d[k]={n:k,p:parts.slice(0,i+1).join('/'),d:{},f:[],c:0,h:0,st:{}});chain.push(node);}node.f.push(f);for(const up of chain){up.c++;if(f.s!=='F')up.h=1;up.st[f.s]=(up.st[f.s]||0)+1;}}return root;}
function sub(root,path){if(!path)return root;let n=root;for(const k of path.split('/')){n=n.d[k];if(!n)return null;}return n;}
function layout(n,x,y,ang,depth,out){
  const L=Math.max(12,30*Math.pow(0.8,depth)*Math.log2(n.c+1)),w=1.25*Math.sqrt(n.c)+0.8,tx=x+L*Math.cos(ang),ty=y+L*Math.sin(ang);
  out.push({t:'b',p:n.p,n:n.n,c:n.c,st:n.st,hot:!!n.h,x1:x,y1:y,x2:tx,y2:ty,w:w});
  const fs=n.f.slice().sort((a,b)=>a.p<b.p?-1:1),m=fs.length,perp=ang+Math.PI/2,fit=m?0.6*L/m>=6:true;
  const rings=fit?null:(()=>{const a=[];let r=6,i=0;while(i<m){const cap=Math.floor(TAU*r/6)||1;for(let k=0;k<cap&&i<m;k++,i++)a.push([r,k,cap]);r+=6;}return a;})();
  for(let i=0;i<m;i++){let px,py;
    if(fit){const t=0.4+0.6*(i+0.5)/m,side=i%2?1:-1,off=w/2+4.5;px=x+L*t*Math.cos(ang)+side*off*Math.cos(perp);py=y+L*t*Math.sin(ang)+side*off*Math.sin(perp);}
    else{const[rr,k,cap]=rings[i],aa=ang+TAU*(k+0.5)/cap+(hash(n.p+rr)-0.5)*(TAU/cap)*0.6;px=tx+rr*Math.cos(aa);py=ty+rr*Math.sin(aa);}
    out.push({t:'l',p:fs[i].p,f:fs[i],x:px,y:py,r:3.1,a:ang});}
  const ks=Object.keys(n.d).sort((a,b)=>hash(n.d[a].p)-hash(n.d[b].p)),tot=ks.reduce((s,k)=>s+Math.sqrt(n.d[k].c),0)||1;
  const SP=(depth===0?150:depth===1?90:60)*Math.PI/180;let cum=0;
  for(const k of ks){const sp=SP*Math.sqrt(n.d[k].c)/tot,j=(hash(n.d[k].p+'*')-0.5)*0.3*sp;layout(n.d[k],tx,ty,ang-SP/2+cum+sp/2+j,depth+1,out);cum+=sp;}}
function fitBox(out,W,H){let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
  for(const g of out)for(const q of (g.t==='b'?[[g.x1,g.y1],[g.x2,g.y2]]:[[g.x,g.y]])){x0=Math.min(x0,q[0]);x1=Math.max(x1,q[0]);y0=Math.min(y0,q[1]);y1=Math.max(y1,q[1]);}
  const pad=22,s=Math.min(2.5,(W-2*pad)/Math.max(1,x1-x0),(H-2*pad)/Math.max(1,y1-y0)),ox=(W-(x1-x0)*s)/2-x0*s,oy=H-pad-y1*s;
  for(const g of out){if(g.t==='b'){g.x1=g.x1*s+ox;g.y1=g.y1*s+oy;g.x2=g.x2*s+ox;g.y2=g.y2*s+oy;g.w=Math.max(0.8,Math.min(18,g.w*s));}else{g.x=g.x*s+ox;g.y=g.y*s+oy;g.r=Math.max(2.2,Math.min(4.6,g.r*Math.max(s,0.75)));}}}
function drawLeaf(b,g){const s=g.f.s,c=CC[s];b.save();b.translate(g.x,g.y);b.rotate(g.a);b.beginPath();b.ellipse(0,0,g.r*1.4,g.r*0.85,0,0,TAU);
  if(s==='D'||s==='F'||!filters[s]){b.strokeStyle=c;b.lineWidth=s==='F'?0.8:1.2;b.globalAlpha=s==='F'?0.8:1;b.stroke();}else{b.fillStyle=c;b.fill();}b.globalAlpha=1;b.restore();}
function drawBase(b){b.lineCap='round';
  for(const g of HITS)if(g.t==='b'){b.globalAlpha=g.hot?1:0.38;b.lineWidth=g.hot?g.w:g.w*0.55;b.strokeStyle=CC.wood;b.beginPath();b.moveTo(g.x1,g.y1);b.lineTo(g.x2,g.y2);b.stroke();}
  b.globalAlpha=1;for(const g of HITS)if(g.t==='l')drawLeaf(b,g);}
function halos(){const t=Date.now()/1000;
  for(const g of HITS){if(g.t!=='l')continue;const a=age(g.f);if(a>60)continue;
    const osc=RM?0.6:0.5+0.5*Math.sin(t*3.2+g.x*0.07);const rad=a<10?g.r*(2.1+osc*1.3):g.r*2.1;
    X.globalAlpha=a<10?0.45:Math.max(0.08,0.42*(1-(a-10)/50));X.fillStyle=CC[g.f.s];X.beginPath();X.arc(g.x,g.y,rad,0,TAU);X.fill();}X.globalAlpha=1;}
function hilite(){if(!HOVER)return;const rp=FOCUS||'',tp=HOVER.t==='l'?dirOf(HOVER.p):HOVER.p;X.strokeStyle=CC.accent;X.lineCap='round';
  for(const g of HITS)if(g.t==='b'&&(g.p===rp||tp===g.p||tp.startsWith(g.p+'/'))){X.beginPath();X.moveTo(g.x1,g.y1);X.lineTo(g.x2,g.y2);X.globalAlpha=0.3;X.lineWidth=g.w+6;X.stroke();X.globalAlpha=1;X.lineWidth=Math.min(2.2,g.w*0.5+0.6);X.stroke();}
  X.lineWidth=1.6;X.beginPath();if(HOVER.t==='l')X.arc(HOVER.x,HOVER.y,HOVER.r*2.4,0,TAU);else X.arc(HOVER.x2,HOVER.y2,5,0,TAU);X.stroke();}
function paint(){const r=cv.getBoundingClientRect();X.clearRect(0,0,r.width,r.height);if(BASE)X.drawImage(BASE,0,0,r.width,r.height);halos();hilite();}
function relayout(){if(!DATA)return;const r=cv.getBoundingClientRect(),W=Math.max(240,r.width),H=Math.max(240,r.height),D=devicePixelRatio||1;
  cv.width=W*D;cv.height=H*D;X.setTransform(D,0,0,D,0,0);CC={wood:cssv('wood'),accent:cssv('orange')};for(const k in KEY)CC[k]=cssv(KEY[k]);
  const tree=build(DATA.files);let root=sub(tree,FOCUS);if(!root){FOCUS=null;root=tree;}
  HITS=[];layout(root,0,0,-Math.PI/2,0,HITS);fitBox(HITS,W,H);window.__hits=HITS;
  BASE=document.createElement('canvas');BASE.width=W*D;BASE.height=H*D;const b=BASE.getContext('2d');b.setTransform(D,0,0,D,0,0);drawBase(b);crumb();paint();}
function segd(mx,my,g){const dx=g.x2-g.x1,dy=g.y2-g.y1,L=dx*dx+dy*dy;let t=L?((mx-g.x1)*dx+(my-g.y1)*dy)/L:0;t=Math.max(0,Math.min(1,t));return Math.hypot(mx-(g.x1+t*dx),my-(g.y1+t*dy));}
function hitTest(mx,my){let best=null,bd=6;for(const g of HITS){const d=g.t==='l'?Math.hypot(mx-g.x,my-g.y)-g.r:segd(mx,my,g)-g.w/2;if(d<bd){bd=d;best=g;}}return best;}
function subjectLine(f){let s=f.m||'';if(!s)return '';const dir=dirOf(f.p),pfx=s.startsWith(f.p+': ')?f.p+': ':(dir&&s.startsWith(dir+': ')?dir+': ':null);return pfx?s.slice(pfx.length):s;}
function tallyHTML(st){return ORDER.filter(k=>k!=='F'&&st[k]).map(k=>'<span><i class="dot" style="background:'+CC[k]+'"></i>'+st[k]+'</span>').join('');}
function showTip(g,px,py){if(!g){tip.style.display='none';return;}
  let html;
  if(g.t==='l'){const f=g.f,dir=dirOf(f.p),name=f.p.split('/').pop(),subject=subjectLine(f);
    html='<div class="name">'+esc(name)+'</div><div class="path">'+esc(dir)+'</div><div class="state"><span><i class="dot" style="background:'+CC[f.s]+'"></i>'+NAMES[f.s]+'</span>'+(f.s==='F'?'':'<span class="when">'+ago(age(f))+'</span>')+'</div>'+(subject?'<div class="subject">'+esc(subject)+'</div>':'');
  }else{html='<div class="name">'+esc(g.p?g.n:DATA.name)+'</div><div class="path">'+esc(g.p)+'</div><div class="files">'+g.c+' files</div><div class="tally">'+tallyHTML(g.st||{})+'</div>';}
  tip.innerHTML=html;tip.style.display='block';
  const r=cv.getBoundingClientRect();let left=px+14,top=py+14;tip.style.left=left+'px';tip.style.top=top+'px';
  const tw=tip.offsetWidth,th=tip.offsetHeight;if(left+tw>r.right)left=px-14-tw;if(top+th>r.bottom)top=py-14-th;
  tip.style.left=left+'px';tip.style.top=top+'px';}
function crumb(){const parts=FOCUS?FOCUS.split('/'):[];let h='<button data-p="">'+esc(DATA.name)+'</button>',acc='';for(const p of parts){acc=acc?acc+'/'+p:p;h+=' › <button data-p="'+esc(acc)+'">'+esc(p)+'</button>';}document.getElementById('crumb').innerHTML=h;}
function stats(list){const s={};for(const f of list)s[f.s]=(s[f.s]||0)+1;return s;}
function aside(){const s=stats(DATA.files);let h='';for(const k of ORDER)if(k in s)h+='<span>'+NAMES[k]+'</span><b>'+s[k]+'</b>';
  document.getElementById('counts').innerHTML=h;
  document.getElementById('since').innerHTML='<span>added</span><b>'+(s.A||0)+'</b><span>modified</span><b>'+(s.M||0)+'</b><span>deleted</span><b>'+(s.D||0)+'</b><span>tree</span><b>'+DATA.tracked+' files, was '+DATA.start_tracked+'</b>';
  document.getElementById('recent').innerHTML=DATA.files.filter(f=>age(f)<60).sort((a,b)=>b.mt-a.mt).slice(0,12).map(f=>'<li><button data-p="'+esc(dirOf(f.p))+'" title="'+esc(f.p)+'">'+esc(f.p.split('/').pop())+'</button><span class="age">'+ago(age(f))+'</span></li>').join('');
  document.getElementById('stamp').textContent='snapshot '+fmt(DATA.generated)+' · '+DATA.tracked+' tracked · '+DATA.changed+' touched since '+fmt(DATA.start);}
function setFocus(p){FOCUS=p||null;TABI=-1;HOVER=null;showTip(null);relayout();}
cv.addEventListener('mousemove',e=>{const r=cv.getBoundingClientRect();HOVER=hitTest(e.clientX-r.left,e.clientY-r.top);showTip(HOVER,e.clientX,e.clientY);cv.style.cursor=HOVER&&HOVER.t==='b'?'pointer':'default';paint();});
cv.addEventListener('mouseleave',()=>{HOVER=null;showTip(null);paint();});
cv.addEventListener('click',()=>{if(HOVER&&HOVER.t==='b')setFocus(HOVER.p);});
document.addEventListener('click',e=>{const b=e.target.closest('nav.crumb [data-p], .recent [data-p]');if(b)setFocus(b.dataset.p);});
addEventListener('keydown',e=>{if(e.key==='Escape'){setFocus(FOCUS?dirOf(FOCUS):null);}
  else if(e.key==='Tab'){const bs=HITS.filter(g=>g.t==='b');if(!bs.length)return;e.preventDefault();TABI=(TABI+(e.shiftKey?-1:1)+bs.length)%bs.length;HOVER=bs[TABI];const r=cv.getBoundingClientRect();showTip(HOVER,r.left+(HOVER.x1+HOVER.x2)/2,r.top+(HOVER.y1+HOVER.y2)/2);paint();}});
addEventListener('resize',relayout);
function controls(){const c=document.getElementById('ctl');c.innerHTML=ORDER.map(k=>'<button class="pill" aria-pressed="true" data-k="'+k+'"><i class="sw" style="background:var(--'+KEY[k]+')"></i>'+NAMES[k]+'</button>').join('');
  c.addEventListener('click',e=>{const b=e.target.closest('button[data-k]');if(!b)return;filters[b.dataset.k]=!filters[b.dataset.k];b.setAttribute('aria-pressed',String(!!filters[b.dataset.k]));relayout();});}
function receive(d){DATA=d;OFFSET=Date.now()/1000-d.generated;relayout();aside();}
controls();fetch('/data').then(r=>r.json()).then(receive);const es=new EventSource('/events');es.onmessage=e=>receive(JSON.parse(e.data));
setInterval(paint,250);setInterval(()=>{if(DATA)aside();},1000);
</script>
"""

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, ctype, body):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path == "/": self._send(200, "text/html; charset=utf-8", PAGE.encode())
        elif self.path == "/data":
            with LOCK: data = STATE["data"] or {}
            self._send(200, "application/json", json.dumps(data).encode())
        elif self.path == "/events": self._events()
        else: self._send(404, "text/plain", b"not found")
    def _events(self):
        self.send_response(200)
        for k, v in (("Content-Type", "text/event-stream"), ("Cache-Control", "no-cache"), ("Connection", "keep-alive")): self.send_header(k, v)
        self.end_headers()
        last, last_ping = None, time.time()
        try:
            while True:
                with LOCK: ver, data = STATE["version"], STATE["data"]
                if ver != last and data is not None:
                    self.wfile.write(("data: " + json.dumps(data) + "\n\n").encode()); self.wfile.flush(); last, last_ping = ver, time.time()
                elif time.time() - last_ping >= 15:
                    self.wfile.write(b": keep-alive\n\n"); self.wfile.flush(); last_ping = time.time()
                time.sleep(1)
        except (BrokenPipeError, ConnectionResetError): pass
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8770); args = ap.parse_args()
    threading.Thread(target=updater, daemon=True).start()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"tree_watch on http://127.0.0.1:{args.port}")
    try: server.serve_forever()
    except KeyboardInterrupt: pass

if __name__ == "__main__": main()
