"""Serve the repo's file tree, colour-coded by git state, live over SSE."""
import argparse, hashlib, json, os, pathlib, subprocess, threading, time
import http.server
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tree_watch.html")
START_STR = "2026-09-05 17:40"
START_EPOCH = int(time.mktime(time.strptime(START_STR, "%Y-%m-%d %H:%M")))
SKIP_DIRS = ("angular/node_modules/", "swift/.build/", ".git/", "angular/dist/", "angular/.angular/")
STATE = {"data": None, "hash": None, "version": 0}
LOCK = threading.Lock()
LS_CACHE = {"mtime": None, "files": set()}
LOG_CACHE = {"head": None, "history": {}, "ch": {}}
LN_CACHE = {}
MAX_READ = 2 * 1024 * 1024
# kind rules: (kind, test(path, filename, dir_segments)) -> first match wins, else "authored"
KIND_RULES = [("generated", lambda p, n, d: n in ("package-lock.json", "Package.resolved") or n.endswith((".lock", ".min.js", ".min.css")) or "dist" in d or ".angular" in d),
    ("vendored", lambda p, n, d: p.startswith((".vale/styles/ai-tells/", ".vale/styles/ai-tells-commits/", "angular/tools/"))),
    ("data", lambda p, n, d: p.startswith(("corpus/", "data/", "tests/fixtures/")) or n.endswith((".png", ".jpg", ".pdf")))]
def classify(p):
    d = p.split("/")[:-1]; n = p.rsplit("/", 1)[-1]
    for kind, test in KIND_RULES:
        if test(p, n, d): return kind
    return "authored"

def run(a):
    return subprocess.run(["git"] + a, cwd=REPO, capture_output=True, text=True).stdout
def skip(p):
    if p.startswith("data/"):
        parts = p.split("/"); return not (len(parts) >= 3 and parts[2] == "baseline")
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
    if head == LOG_CACHE["head"]: return LOG_CACHE["history"], LOG_CACHE["ch"]
    out = run(["log", "--since=" + START_STR, "--name-status", "--format=@@%h|%ct|%s"])
    history, ch, ctime, subj = {}, {}, None, None
    for line in out.splitlines():
        if line.startswith("@@"):
            _, ctime_s, subj = line[2:].split("|", 2)
            ctime = int(ctime_s)
        elif "\t" in line and ctime is not None:
            path = line.split("\t")[-1]
            if path not in history: history[path] = (ctime, hist_letter(line.split("\t")[0]), subj)
            ch[path] = ch.get(path, 0) + 1
    LOG_CACHE["head"], LOG_CACHE["history"], LOG_CACHE["ch"] = head, history, ch
    return history, ch
def wt_letter(code):
    return "U" if code == "??" else "D" if "D" in code else "R" if "R" in code else ("A" if "A" in code else "M")
def count_lines(b):
    if not b or b"\x00" in b[:8192]: return 0
    n = b.count(b"\n"); return n if b.endswith(b"\n") else n + 1
def file_stat(p):
    try:
        st = os.stat(os.path.join(REPO, p)); return int(st.st_mtime), st.st_size
    except OSError: return 0, 0
def line_count(p, mt, size):
    hit = LN_CACHE.get(p)
    if hit and hit[0] == mt and hit[1] == size: return hit[2]
    try:
        with open(os.path.join(REPO, p), "rb") as fh: data = fh.read(MAX_READ)
    except OSError: data = b""
    n = count_lines(data); LN_CACHE[p] = (mt, size, n); return n
_sha = run(["rev-list", "-1", "--before=" + START_STR, "HEAD"]).strip()
START_TRACKED = len(run(["ls-tree", "-r", "--name-only", _sha]).splitlines()) if _sha else 0
def build_ln0():
    return {} if not _sha else {p: subprocess.run(["git", "show", f"{_sha}:{p}"], cwd=REPO, capture_output=True).stdout.count(b"\n")
        for p in run(["ls-tree", "-r", "--name-only", _sha]).splitlines() if not skip(p)}
LN0 = build_ln0()
def file_entry(path, letter, when, subj, ch):
    mt, sz = (0, 0) if letter == "D" else file_stat(path)
    ln = 0 if letter == "D" else line_count(path, mt, sz)
    return {"p": path, "s": letter, "t": when, "n": 1, "m": subj, "mt": mt, "ln": ln, "ln0": LN0.get(path, 0), "ch": ch, "kind": classify(path)}
def snapshot():
    tracked, wt = refresh_tracked(), {}
    history, ch_map = refresh_log()
    for line in run(["status", "--porcelain", "--untracked-files=all"]).splitlines():
        if not line: continue
        code, rest = line[:2], line[3:]
        wt[rest.split(" -> ", 1)[-1].strip().strip('"')] = wt_letter(code)
    now, files, seen = int(time.time()), [], set()
    for path, letter in wt.items():
        if skip(path): continue
        h = history.get(path)
        files.append(file_entry(path, letter, h[0] if h else now, h[2] if h else "", ch_map.get(path, 0)))
        seen.add(path)
    for path in tracked:
        if path in seen or skip(path): continue
        h = history.get(path)
        letter = h[1] if h else "F"
        files.append(file_entry(path, letter, h[0] if h else 0, h[2] if h else "", ch_map.get(path, 0)))
        seen.add(path)
    for path, h in history.items():
        if path in seen or path in tracked or skip(path) or h[1] != "D": continue
        files.append(file_entry(path, "D", h[0], h[2], ch_map.get(path, 0)))
        seen.add(path)
    changed = sum(1 for f in files if f["s"] != "F")
    return {"generated": now, "start": START_EPOCH, "tracked": len(tracked), "start_tracked": START_TRACKED, "changed": changed, "files": files, "name": os.path.basename(REPO)}
def snap_hash(data):
    key = sorted((f["p"], f["s"], f["t"], f["mt"], f["ln"]) for f in data["files"])
    return hashlib.sha1(repr(key).encode()).hexdigest()
def updater():
    while True:
        try:
            data = snapshot(); h = snap_hash(data)
            with LOCK:
                STATE["data"] = data
                if h != STATE["hash"]: STATE["hash"], STATE["version"] = h, STATE["version"] + 1
        except Exception: pass
        time.sleep(1)

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, ctype, body):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path == "/": self._send(200, "text/html; charset=utf-8", pathlib.Path(PAGE_PATH).read_text(encoding="utf-8").encode())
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
