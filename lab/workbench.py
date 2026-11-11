"""Serve the product page wrapped in lab toolbars that drive every drawing argument live."""
import argparse, http.server, json, pathlib, re, sys, threading

ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = pathlib.Path(__file__).resolve().parent / "workbench"
sys.path.insert(0, str(ROOT / "plugin" / "server"))
import tree_watch
from treespeak import Config, Tree

NUMERIC = ["TROPISM", "LEAF_CAP", "WARN_LINES", "LEAF_LEN_MIN", "LEAF_LEN_MAX", "LEAF_WID_RATIO", "LEAF_GAP_MIN",
           "LEAF_ZONE_START", "LEAF_ZONE_CAP", "PETIOLE_LEN", "SCALE_SEED", "LEN_LO", "LEN_HI", "LEN_PASSES",
           "TIP_ANG", "TIP_ZONE", "TRUNK_W", "TAP_DRIFT", "TAP_REACH"]
JS = ("registry.js", "apply.js", "touch.js", "merge.js", "ui.js")
CORPUS = ROOT / "lab" / "corpus"
OPEN = ('<div class="wb-frame" id="wb"><div class="wb-slot" data-slot="top"></div>'
        '<div class="wb-slot" data-slot="left"></div><div class="wb-main">')
CLOSE = ('</div><div class="wb-slot" data-slot="right"></div>'
         '<div class="wb-slot" data-slot="bottom"></div></div>')

def corpus(inline):
    index = CORPUS / "index.json"
    manifest = json.loads(index.read_text(encoding="utf-8")) if index.exists() else {"entries": []}
    for entry in manifest["entries"]:
        path = CORPUS / entry["file"]
        if not path.exists(): entry["missing"] = True
        elif inline: entry["snap"] = json.loads(path.read_text(encoding="utf-8"))
    manifest["entries"] = [e for e in manifest["entries"] if not e.get("missing")]
    return manifest

def assets(inline):
    js = "".join((HERE / name).read_text(encoding="utf-8") for name in JS)
    served = json.dumps(corpus(inline), separators=(",", ":")).replace("<", "\\u003c")
    return ("<style>" + (HERE / "wb.css").read_text(encoding="utf-8") + "</style>\n<script>const WB_CORPUS="
            + served + ";\n" + js + "</script>\n")

def loosen(page):
    for name in NUMERIC:
        found = re.findall(r"\b(?:const|let) [^;\n]*\b" + name + r"=", page)
        if len(found) != 1: raise SystemExit("%s: %d declarations in the page, expected one" % (name, len(found)))
        page = re.sub(r"const ([^;\n]*\b" + name + r"=)", r"let \1", page, count=1)
    return page

def wrap(page):
    if OPEN in page: return page
    start, foot = page.index('<div class="layout">'), page.index('<div class="foot">')
    end = page.rindex("</div>", start, foot) + len("</div>")
    return page[:start] + OPEN + page[start:end] + CLOSE + page[end:]

def build_page(page, static):
    if static and "const SNAP=" not in page: raise SystemExit("static: the page carries no snapshot")
    page = wrap(loosen(page))
    end = page.index("</script>", page.index("<script>")) + len("</script>")
    return page[:end] + "\n" + assets(static) + page[end:]

class Bench(tree_watch.Handler):
    def do_GET(self):
        if self.path.startswith("/corpus/"):
            path = CORPUS / pathlib.PurePosixPath(self.path).name
            if path.parent != CORPUS or not path.is_file(): return self._send(404, "text/plain", b"not found")
            return self._send(200, "application/json", path.read_bytes())
        if self.path != "/": return super().do_GET()
        page = build_page(pathlib.Path(tree_watch.PAGE_PATH).read_text(encoding="utf-8"), False)
        self._send(200, "text/html; charset=utf-8", page.encode())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--port", type=int)
    ap.add_argument("--static", action="store_true")
    args = ap.parse_args()
    cfg = Config.load(args.repo, None, None, None)
    tree = Tree(cfg)
    if args.static:
        print(build_page(tree_watch.static_page(tree.snapshot()), True), end=""); return
    tree_watch.TREE = tree
    threading.Thread(target=tree_watch.updater, daemon=True).start()
    port = args.port or cfg.port + 10
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Bench)
    print(f"workbench on http://127.0.0.1:{port}")
    try: server.serve_forever()
    except KeyboardInterrupt: pass

if __name__ == "__main__": main()
