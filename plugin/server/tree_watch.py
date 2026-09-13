"""Serve the repo's file tree, colour-coded by git state, live over SSE."""
import argparse, json, os, pathlib, threading, time
import http.server
from growing_tree import Config, Tree
PAGE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tree_watch.html")
STATE = {"data": None, "hash": None, "version": 0}
LOCK = threading.Lock()
TREE = None
BOOT = "fetch('/data').then(r=>r.json()).then(receive);const es=new EventSource('/events');es.onmessage=e=>receive(JSON.parse(e.data));\nes.onerror=()=>{connlost.hidden=false;cv.classList.add('dim');};"
def static_page(data):
    page = pathlib.Path(PAGE_PATH).read_text(encoding="utf-8")
    if BOOT not in page: raise SystemExit("tree_watch.html no longer carries the boot line static_page replaces")
    return page.replace(BOOT, "const SNAP=" + json.dumps(data, separators=(",", ":")).replace("<", "\\u003c") + ";receive(SNAP);")
def updater():
    while True:
        try:
            data = TREE.snapshot(); h = TREE.snap_hash(data)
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
    global TREE
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--config")
    ap.add_argument("--port", type=int)
    ap.add_argument("--start")
    ap.add_argument("--facts", action="store_true")
    ap.add_argument("--static", action="store_true")
    args = ap.parse_args()
    cfg = Config.load(args.repo, args.config, args.port, args.start)
    TREE = Tree(cfg)
    if args.facts:
        print(json.dumps(TREE.facts(TREE.snapshot()), indent=1)); return
    if args.static:
        print(static_page(TREE.snapshot()), end=""); return
    threading.Thread(target=updater, daemon=True).start()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", cfg.port), Handler)
    print(f"tree_watch on http://127.0.0.1:{cfg.port}")
    try: server.serve_forever()
    except KeyboardInterrupt: pass

if __name__ == "__main__": main()
