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
    return {"generated": now, "start": START_EPOCH, "tracked": len(tracked), "start_tracked": START_TRACKED, "changed": changed, "files": files}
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
:root{--bg:#fff;--surface:#f7f7f9;--ink:#1d1d1f;--muted:#6b7280;--line:#e5e7eb;--orange:#f07a1d;--frozen:#c7cbd1;--added:#2f9e5f;--mod:#d98b13;--ren:#4b78c9;--del:#c0392b;--flight:#f07a1d} @media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#121214;--surface:#1b1b1f;--ink:#f2f2f4;--muted:#9a9ea8;--line:#2a2a30;--orange:#ff9340;--frozen:#4a4d55;--added:#5ec98a;--mod:#f0b04a;--ren:#7ea2e8;--del:#ef7d70;--flight:#ff9340}} :root[data-theme="dark"]{--bg:#121214;--surface:#1b1b1f;--ink:#f2f2f4;--muted:#9a9ea8;--line:#2a2a30;--orange:#ff9340;--frozen:#4a4d55;--added:#5ec98a;--mod:#f0b04a;--ren:#7ea2e8;--del:#ef7d70;--flight:#ff9340}
*{box-sizing:border-box} body{background:var(--bg);color:var(--ink);font:14px/1.4 -apple-system,system-ui,sans-serif;margin:0;font-variant-numeric:tabular-nums} .wrap{max-width:1320px;margin:0 auto;padding:20px 22px 50px} header{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px 24px;border-bottom:1px solid var(--line);padding-bottom:12px;margin-bottom:12px} h1{font-size:19px;font-weight:600;margin:0} .sub{color:var(--muted);font-size:13px}
nav.crumb{margin:0 0 12px;font-size:13px} nav.crumb button{font:inherit;border:none;background:none;color:var(--ink);cursor:pointer;padding:2px 4px;border-radius:4px} nav.crumb button:hover{background:var(--surface)} .legend{display:flex;flex-wrap:wrap;gap:6px 14px;margin:0 0 14px;font-size:12.5px;color:var(--muted)} .sw{display:inline-block;width:11px;height:11px;border-radius:3px;vertical-align:-1px;margin-right:5px;border:1px solid var(--line)}
.layout{display:grid;grid-template-columns:minmax(0,1fr) 290px;gap:20px} @media (max-width:900px){.layout{grid-template-columns:1fr}} .map{display:flex;flex-wrap:wrap;gap:10px;align-content:flex-start} .tile{display:flex;flex-direction:column;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:8px 10px;min-width:150px;flex-basis:150px;cursor:pointer;font:inherit;color:inherit;text-align:left} .tile:hover{border-color:var(--ink)} .tile.frozen{opacity:.55} .tile h3{margin:0;font-size:12.5px;font-weight:600;display:flex;gap:6px;align-items:center} .tile .n{color:var(--muted);font-weight:400}
.mini{display:flex;height:5px;border-radius:3px;overflow:hidden;margin:5px 0 7px;background:var(--bg)} .mini i{display:block;height:100%} .cells{display:flex;flex-wrap:wrap;gap:2px;align-content:flex-start} .cell.sq{width:10px;height:10px;border-radius:2px;border:1px solid rgba(0,0,0,.08)} .cell.chip{display:inline-flex;align-items:center;gap:5px;padding:2px 7px 2px 5px;border-radius:999px;border:1px solid var(--line);background:var(--bg);font-size:11px;max-width:180px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap} .cell.chip .dot{width:7px;height:7px;border-radius:50%;flex:none}
.cell.sq.s-F,.cell.chip .dot.s-F{background:var(--frozen)} .cell.sq.s-A,.cell.chip .dot.s-A{background:var(--added)} .cell.sq.s-M,.cell.chip .dot.s-M{background:var(--mod)} .cell.sq.s-R,.cell.chip .dot.s-R{background:var(--ren)} .cell.sq.s-U,.cell.chip .dot.s-U{background:var(--flight)} .cell.sq.s-D{background:transparent;border-color:var(--del)} .cell.chip .dot.s-D{background:transparent;border:1.5px solid var(--del)}
.cell.hot{box-shadow:0 0 0 2px var(--orange);animation:pulse 1s ease-in-out infinite} .cell.warm{box-shadow:0 0 0 1px var(--orange)} @keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.4)}} @media (prefers-reduced-motion: reduce){.cell.hot{animation:none}}
aside{position:sticky;top:12px;align-self:start;display:flex;flex-direction:column;gap:12px} .card{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 14px} .card h2{font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:0 0 8px;font-weight:600} .kv{display:grid;grid-template-columns:1fr auto;gap:3px 10px} .kv b{font-weight:600}
.recent{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:2px} .recent li{display:flex;gap:6px;align-items:baseline;font-size:12px} .recent button{font:inherit;border:none;background:none;color:var(--ink);cursor:pointer;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;padding:1px 0;flex:1} .recent button:hover{text-decoration:underline} .recent .age{color:var(--muted);font-size:11px;flex:none}
.ctl{display:flex;flex-wrap:wrap;gap:6px} button.pill{font:inherit;font-size:12px;padding:3px 9px;border:1px solid var(--line);border-radius:999px;background:var(--bg);color:var(--ink);cursor:pointer} button.pill[aria-pressed="true"]{background:var(--ink);color:var(--bg);border-color:var(--ink)} .foot{color:var(--muted);font-size:11.5px;margin-top:18px}
</style>
<div class="wrap"><header><h1>reticle-access &middot; the tree, growing</h1><span class="sub" id="stamp"></span></header>
<div class="legend"><span><i class="sw" style="background:var(--frozen)"></i>frozen</span><span><i class="sw" style="background:var(--added)"></i>added</span><span><i class="sw" style="background:var(--mod)"></i>modified</span><span><i class="sw" style="background:var(--ren)"></i>moved</span><span><i class="sw" style="background:var(--del)"></i>deleted</span><span><i class="sw" style="background:var(--flight)"></i>in flight</span><span>pulsing = written in the last 10 s</span></div>
<nav class="crumb" id="crumb"></nav>
<div class="layout"><div class="map" id="map" role="list"></div>
<aside><div class="card"><h2>Counts</h2><div class="kv" id="counts"></div></div><div class="card"><h2>Since start</h2><div class="kv" id="since"></div></div><div class="card"><h2>Last 60 s</h2><ul class="recent" id="recent"></ul></div><div class="card"><h2>Show</h2><div class="ctl" id="ctl"></div></div></aside></div>
<div class="foot">Live over SSE, 1&nbsp;s ticks. Generated data under <code>data/</code> is omitted except the tracked baseline.</div></div>
<script>
let DATA=null,OFFSET=0,FOCUS=null,CHIPMODE=false,CELLS=[];
const NAMES={F:'frozen',A:'added',M:'modified',R:'moved',D:'deleted',U:'in flight'};const ORDER=['A','M','R','D','U','F'];const filters={F:true,A:true,M:true,R:true,D:true,U:true};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));const nowSrv=()=>Date.now()/1000-OFFSET;const ringOp=a=>Math.max(.15,1-(a-10)/50).toFixed(2);
function fmt(t){if(!t)return '';return new Date(t*1000).toLocaleString('en-GB',{day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit'});}
function bar(stats,total){let h='';for(const k of ORDER){if(!stats[k])continue;const c={F:'var(--frozen)',A:'var(--added)',M:'var(--mod)',R:'var(--ren)',D:'var(--del)',U:'var(--flight)'}[k];h+=`<i style="width:${100*stats[k]/total}%;background:${c}"></i>`;}return h;}
function stats(list){const s={};for(const f of list)s[f.s]=(s[f.s]||0)+1;return s;}
function children(prefix){const dirs={},files=[];const plen=prefix?prefix.length+1:0;for(const f of DATA.files){if(!filters[f.s])continue;if(prefix&&!(f.p===prefix||f.p.startsWith(prefix+'/')))continue;const rest=prefix?f.p.slice(plen):f.p;const parts=rest.split('/');if(parts.length===1)files.push(f);else(dirs[parts[0]]=dirs[parts[0]]||[]).push(f);}return {dirs,files};}
function age(f){return (f.s==='D'||!f.mt)?1e9:nowSrv()-f.mt;}
function cellCls(a){return a<10?'hot':a<60?'warm':'';}
function cellsHtml(list){const sorted=list.slice().sort((a,b)=>a.p.localeCompare(b.p));let h='';for(const f of sorted){const a=age(f),cls=cellCls(a),st=cls==='warm'?` style="opacity:${ringOp(a)}"`:'';const label=f.m||(f.s==='U'?'in flight':NAMES[f.s]);const t=`${f.p} · ${NAMES[f.s]} · ${label} · ${a>1e8?'-':Math.max(0,Math.round(a))}s`;
h+=CHIPMODE?`<span class="cell chip s-${f.s} ${cls}" data-mt="${f.mt}" data-s="${f.s}"${st} title="${esc(t)}"><i class="dot s-${f.s}"></i>${esc(f.p.split('/').pop())}</span>`:`<span class="cell sq s-${f.s} ${cls}" data-mt="${f.mt}" data-s="${f.s}"${st} title="${esc(t)}"></span>`;}return h;}
function tile(name,list,path){const st=stats(list),total=list.length,frozen=total>0&&total===(st.F||0);return `<button class="tile${frozen?' frozen':''}" style="flex-grow:${Math.sqrt(total)||1}"${path===null?'':` data-p="${esc(path)}"`}><h3>${esc(name)} <span class="n">${total}</span></h3><span class="mini">${bar(st,total)}</span><span class="cells">${cellsHtml(list)}</span></button>`;}
function crumb(prefix){const parts=prefix?prefix.split('/'):[];let h='<button data-p="">root</button>',acc='';for(const p of parts){acc=acc?acc+'/'+p:p;h+=` › <button data-p="${esc(acc)}">${esc(p)}</button>`;}document.getElementById('crumb').innerHTML=h;}
function since(){const s=stats(DATA.files);document.getElementById('since').innerHTML=`<span>added</span><b>${s.A||0}</b><span>modified</span><b>${s.M||0}</b><span>deleted</span><b>${s.D||0}</b><span>tree</span><b>${DATA.tracked} files, was ${DATA.start_tracked}</b>`;}
function recent(){const all=DATA.files.filter(f=>f.s!=='D'&&f.mt&&nowSrv()-f.mt<60).slice().sort((a,b)=>b.mt-a.mt).slice(0,12);document.getElementById('recent').innerHTML=all.map(f=>{const dir=f.p.includes('/')?f.p.split('/').slice(0,-1).join('/'):'';return `<li><button data-p="${esc(dir)}" title="${esc(f.p)}">${esc(f.p.split('/').pop())}</button><span class="age">${Math.max(0,Math.round(nowSrv()-f.mt))}s</span></li>`;}).join('');}
function counts(){const s=stats(DATA.files.filter(f=>filters[f.s]));let h='';for(const k of ORDER){if(!(k in s))continue;h+=`<span>${NAMES[k]}</span><b>${s[k]}</b>`;}document.getElementById('counts').innerHTML=h;}
function render(){if(FOCUS&&!DATA.files.some(f=>f.p===FOCUS||f.p.startsWith(FOCUS+'/')))FOCUS=null;const prefix=FOCUS||'';const {dirs,files}=children(prefix);const total=files.length+Object.values(dirs).reduce((a,l)=>a+l.length,0);CHIPMODE=!!FOCUS&&total<=150;let h='';for(const n of Object.keys(dirs).sort())h+=tile(n,dirs[n],prefix?prefix+'/'+n:n);if(files.length||!Object.keys(dirs).length)h+=tile('·',files,null);const map=document.getElementById('map');map.innerHTML=h;CELLS=[...map.querySelectorAll('.cell')];crumb(prefix);counts();since();recent();document.getElementById('stamp').textContent=`snapshot ${fmt(DATA.generated)} · ${DATA.tracked} tracked · ${DATA.changed} touched since ${fmt(DATA.start)}`;}
function tick(){if(!DATA)return;for(const el of CELLS){const a=(el.dataset.s==='D'||!+el.dataset.mt)?1e9:nowSrv()-(+el.dataset.mt);const cls=cellCls(a);el.classList.remove('hot','warm');if(cls)el.classList.add(cls);el.style.opacity=cls==='warm'?ringOp(a):'';}recent();}
function setFocus(p){FOCUS=p||null;render();}
document.addEventListener('click',e=>{const b=e.target.closest('[data-p]');if(b)setFocus(b.dataset.p);});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&FOCUS)setFocus(FOCUS.includes('/')?FOCUS.split('/').slice(0,-1).join('/'):null);});
function controls(){const c=document.getElementById('ctl');c.innerHTML=ORDER.map(k=>`<button class="pill" aria-pressed="true" data-k="${k}">${NAMES[k]}</button>`).join('');c.addEventListener('click',e=>{const b=e.target.closest('button[data-k]');if(!b)return;const k=b.dataset.k;filters[k]=!filters[k];b.setAttribute('aria-pressed',String(filters[k]));render();});}
function receive(d){DATA=d;OFFSET=Date.now()/1000-d.generated;render();}
controls();fetch('/data').then(r=>r.json()).then(receive);const es=new EventSource('/events');es.onmessage=e=>receive(JSON.parse(e.data));setInterval(tick,1000);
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
