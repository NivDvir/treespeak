"""Serve the repo's file tree, colour-coded by git state, live over SSE."""
import argparse, json, os, pathlib, platform, shutil, subprocess, sys, tempfile, threading, time
import http.server, urllib.parse
from treespeak import Config, Tree, propose
PAGE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tree_watch.html")
STATE = {"data": None, "hash": None, "version": 0, "taken": None}
LOCK = threading.Lock()
SNAPPING = threading.RLock()
DEMAND = {"last": None}
IDLE_AFTER = 30
FRESH_FOR = 2
TREE = None
BOOT = "fetch('/data').then(r=>r.json()).then(receive);const es=new EventSource('/events');es.onmessage=e=>receive(JSON.parse(e.data));\nes.onerror=()=>{connlost.hidden=false;cv.classList.add('dim');};"
BUDGET_MS = 5000
def static_page(data):
    page = pathlib.Path(PAGE_PATH).read_text(encoding="utf-8")
    if BOOT not in page: raise SystemExit("tree_watch.html no longer carries the boot line static_page replaces")
    return page.replace(BOOT, "const SNAP=" + json.dumps(data, separators=(",", ":")).replace("<", "\\u003c") + ";receive(SNAP);")
def demand():
    DEMAND["last"] = time.monotonic()
def wanted():
    last = DEMAND["last"]
    return last is not None and time.monotonic() - last < IDLE_AFTER
def refresh():
    with SNAPPING:
        data = TREE.snapshot(); h = TREE.snap_hash(data)
        with LOCK:
            STATE["data"], STATE["taken"] = data, time.monotonic()
            if h != STATE["hash"]: STATE["hash"], STATE["version"] = h, STATE["version"] + 1
def fresh():
    with LOCK: taken = STATE["taken"]
    if taken is not None and time.monotonic() - taken < FRESH_FOR: return
    with SNAPPING:
        with LOCK: taken = STATE["taken"]
        if taken is not None and time.monotonic() - taken < FRESH_FOR: return
        refresh()
def updater():
    first = True
    while True:
        if first or wanted():
            try: refresh()
            except Exception: pass
        first = False
        time.sleep(1)

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, ctype, body):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        demand()
        if urllib.parse.urlsplit(self.path).path == "/": self._send(200, "text/html; charset=utf-8", pathlib.Path(PAGE_PATH).read_text(encoding="utf-8").encode())
        elif self.path == "/data":
            try: fresh()
            except Exception: pass
            with LOCK: data = STATE["data"] or {}
            self._send(200, "application/json", json.dumps(data).encode())
        elif self.path == "/events": self._events()
        else: self._send(404, "text/plain", b"not found")
    def _events(self):
        self.send_response(200)
        for k, v in (("Content-Type", "text/event-stream"), ("Cache-Control", "no-cache"), ("Connection", "keep-alive")): self.send_header(k, v)
        self.end_headers()
        last, last_ping = None, time.time()
        try: fresh()
        except Exception: pass
        try:
            while True:
                demand()
                with LOCK: ver, data = STATE["version"], STATE["data"]
                if ver != last and data is not None:
                    self.wfile.write(("data: " + json.dumps(data) + "\n\n").encode()); self.wfile.flush(); last, last_ping = ver, time.time()
                elif time.time() - last_ping >= 15:
                    self.wfile.write(b": keep-alive\n\n"); self.wfile.flush(); last_ping = time.time()
                time.sleep(1)
        except (BrokenPipeError, ConnectionResetError): pass
BROWSERS_MAC = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                "/Applications/Chromium.app/Contents/MacOS/Chromium")
BROWSERS_PATH = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")
BROWSERS_WINDOWS = (("Google", "Chrome", "Application", "chrome.exe"), ("Microsoft", "Edge", "Application", "msedge.exe"))
BROWSER_LAB = "/opt/pw-browsers/chromium"
NO_BROWSER = ("no Chrome or Chromium found: set TREESPEAK_BROWSER to one, "
              "or use the PNG button on the page")
def find_browser():
    named = os.environ.get("TREESPEAK_BROWSER")
    if named: return named if os.access(named, os.X_OK) else None
    if platform.system() == "Darwin":
        for path in BROWSERS_MAC:
            if os.access(path, os.X_OK): return path
    if platform.system() == "Windows":
        for parts in BROWSERS_WINDOWS:
            for var in ("ProgramFiles", "ProgramFiles(x86)", "LocalAppData"):
                root = os.environ.get(var)
                if root and os.path.isfile(os.path.join(root, *parts)): return os.path.join(root, *parts)
    for name in BROWSERS_PATH:
        found = shutil.which(name)
        if found: return found
    return BROWSER_LAB if os.access(BROWSER_LAB, os.X_OK) else None
def page_url(base, theme=None, focus=None):
    query = [("bare", "1"), ("specimen", "1")] + [(k, v) for k, v in (("theme", theme), ("focus", focus)) if v]
    return base.rstrip("/") + "/?" + urllib.parse.urlencode(query)
# the live page's EventSource is a fetch that never ends, and headless Chrome's virtual clock
# waits for pending fetches, so the export serves the snapshot page instead (2026-10-16)
def serve(data):
    """Serve the snapshot page of data on a free loopback port, in a thread; the caller shuts it down."""
    page = static_page(data).encode()
    class Snapshot(Handler):
        def do_GET(self):
            if urllib.parse.urlsplit(self.path).path == "/": self._send(200, "text/html; charset=utf-8", page)
            else: self._send(404, "text/plain", b"not found")
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Snapshot)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
def screenshot(url, out, width=1600, height=1000, scale=2, budget=BUDGET_MS):
    """Render the page at url to a PNG of width*scale by height*scale; None, or the reason it failed."""
    browser = find_browser()
    if not browser: return NO_BROWSER
    out = os.path.abspath(out)
    try:
        os.remove(out)
    except OSError: pass
    root = hasattr(os, "geteuid") and os.geteuid() == 0
    tries = [["--no-sandbox"]] if root else [[], ["--no-sandbox"]] if platform.system() == "Linux" else [[]]
    # Ubuntu 24.04 forbids the user namespaces Chrome's sandbox needs and the browser dies before
    # drawing, so on Linux a sandboxed try that writes nothing is retried once without it (2026-11-25)
    for flags in tries:
        with tempfile.TemporaryDirectory() as profile:
            try: done = subprocess.run([browser, "--headless=new", "--screenshot=" + out, "--window-size=%d,%d" % (width, height),
                                   "--force-device-scale-factor=%g" % scale, "--hide-scrollbars",
                                   "--default-background-color=00000000", "--no-first-run", "--disable-gpu",
                                   "--user-data-dir=" + profile, "--virtual-time-budget=%d" % budget] + flags + [url],
                                  stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
            except subprocess.TimeoutExpired: return "the browser did not finish within 120 s"
        if os.path.isfile(out): return None
    return "the browser wrote no screenshot: " + (done.stderr.decode("utf-8", "replace").strip().splitlines() or ["exit %d" % done.returncode])[-1]
# a fresh checkout stamps every file with the present, and the page haloes a file touched in the
# last minute, so a still picture forgets when the files were touched (2026-12-05)
def still(data):
    """The snapshot with no file's touch time, so a picture taken of it carries no halo."""
    return dict(data, files=[dict(f, mt=0) for f in data["files"]])
def export_png(data, out, width=1600, height=1000, scale=2, theme=None, focus=None):
    """Write the drawing of a snapshot to out through a headless Chrome; None, or the reason it failed."""
    if not find_browser(): return NO_BROWSER
    server = serve(still(data))
    try:
        return screenshot(page_url("http://127.0.0.1:%d/" % server.server_address[1], theme, focus),
                          out, width, height, scale)
    finally:
        server.shutdown(); server.server_close()
def main():
    global TREE
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--config")
    ap.add_argument("--port", type=int)
    ap.add_argument("--start")
    ap.add_argument("--since")
    ap.add_argument("--facts", action="store_true")
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--static", action="store_true")
    ap.add_argument("--png")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--height", type=int, default=1000)
    ap.add_argument("--scale", type=float, default=2)
    ap.add_argument("--theme", choices=("light", "dark"))
    ap.add_argument("--focus")
    args = ap.parse_args()
    if args.png and not find_browser(): print(NO_BROWSER, file=sys.stderr); sys.exit(2)
    cfg = Config.load(args.repo, args.config, args.port, args.start, args.since)
    TREE = Tree(cfg)
    if args.facts:
        print(json.dumps(TREE.facts(TREE.snapshot()), indent=1)); return
    if args.init:
        print(json.dumps(propose(TREE, TREE.snapshot()), indent=1)); return
    if args.static:
        print(static_page(TREE.snapshot()), end=""); return
    if args.png:
        failed = export_png(TREE.snapshot(), args.png, args.width, args.height, args.scale, args.theme, args.focus)
        if failed: print(failed, file=sys.stderr); sys.exit(1)
        return
    threading.Thread(target=updater, daemon=True).start()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", cfg.port), Handler)
    print(f"tree_watch on http://127.0.0.1:{cfg.port}")
    try: server.serve_forever()
    except KeyboardInterrupt: pass

if __name__ == "__main__": main()
