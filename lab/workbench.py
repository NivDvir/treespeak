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
JS = ("registry.js", "apply.js", "touch.js", "tissue.js", "merge.js", "ui.js")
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

def indent(line):
    lead = line[:len(line) - len(line.lstrip(" \t"))]
    return len(lead) + 3 * lead.count("\t")

def blocks(text, cap=24, depth=3):
    """A file's nesting: [lines, [[start, length, [children]], ...]], a block being a line with deeper lines under it."""
    lines = text.splitlines()
    top, stack = [], []
    for i, line in enumerate(lines):
        if not line.strip(): continue
        ind = indent(line)
        while stack and stack[-1][0] >= ind: stack.pop()
        for _, open_node in stack: open_node[1] = i - open_node[0] + 1
        node = [i, 1, []]
        (stack[-1][1][2] if stack else top).append(node)
        stack.append((ind, node))
    def prune(nodes, level):
        kept = [n for n in nodes if n[2]]
        if len(kept) > cap:
            floor = sorted(n[1] for n in kept)[-cap]
            kept = [n for n in kept if n[1] >= floor][:cap]
        return [[n[0], n[1], prune(n[2], level + 1) if level < depth else []] for n in kept]
    return [len(lines), prune(top, 1)]

def outline(root, paths, limit=400000):
    out = {}
    for rel in paths:
        path = pathlib.Path(root, rel)
        try:
            if path.stat().st_size > limit: continue
            out[rel] = blocks(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError): continue
    return out

def assets(inline, veins=None):
    js = "".join((HERE / name).read_text(encoding="utf-8") for name in JS)
    served = json.dumps(corpus(inline), separators=(",", ":")).replace("<", "\\u003c")
    extra = "" if veins is None else "const WB_OUTLINE=" + json.dumps(veins, separators=(",", ":")).replace("<", "\\u003c") + ";\n"
    return ("<style>" + (HERE / "wb.css").read_text(encoding="utf-8") + "</style>\n<script>const WB_CORPUS="
            + served + ";\n" + extra + js + "</script>\n")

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

def build_page(page, static, veins=None):
    if static and "const SNAP=" not in page: raise SystemExit("static: the page carries no snapshot")
    page = wrap(loosen(page))
    end = page.index("</script>", page.index("<script>")) + len("</script>")
    return page[:end] + "\n" + assets(static, veins) + page[end:]

class Bench(tree_watch.Handler):
    def do_GET(self):
        if self.path.startswith("/corpus/"):
            path = CORPUS / pathlib.PurePosixPath(self.path).name
            if path.parent != CORPUS or not path.is_file(): return self._send(404, "text/plain", b"not found")
            return self._send(200, "application/json", path.read_bytes())
        if self.path == "/outline":
            snap = tree_watch.STATE["data"] or {}
            veins = outline(tree_watch.TREE.cfg.repo, [f["p"] for f in snap.get("files", ())])
            return self._send(200, "application/json", json.dumps(veins, separators=(",", ":")).encode())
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
        snap = tree.snapshot()
        print(build_page(tree_watch.static_page(snap), True, outline(cfg.repo, [f["p"] for f in snap["files"]])), end=""); return
    tree_watch.TREE = tree
    threading.Thread(target=tree_watch.updater, daemon=True).start()
    port = args.port or cfg.port + 10
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Bench)
    print(f"workbench on http://127.0.0.1:{port}")
    try: server.serve_forever()
    except KeyboardInterrupt: pass

if __name__ == "__main__": main()
