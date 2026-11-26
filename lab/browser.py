"""One place for the corpus, the static page and the browser the lab tools share."""

import contextlib, json, os, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugin" / "server"))
import tree_watch

CORPUS = ROOT / "lab" / "corpus"
OUTCOMES = ROOT / "lab" / "outcomes"
CHROMIUM = os.environ.get("TREESPEAK_CHROMIUM") or ("/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None)


def snapshots(only=None):
    for path in sorted(CORPUS.glob("*.json")):
        if path.stem == "index" or (only and path.stem != only):
            continue
        yield path.stem, json.loads(path.read_text(encoding="utf-8"))


def page_file(snap, where, name):
    where.mkdir(parents=True, exist_ok=True)
    path = where / (name + ".html")
    path.write_text(tree_watch.static_page(snap), encoding="utf-8")
    return path


@contextlib.contextmanager
def launched():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise SystemExit("the lab needs playwright: pip install -r lab/requirements.txt")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROMIUM, args=["--no-proxy-server"])
        try:
            yield browser
        finally:
            browser.close()


def opened(browser, path, dpr=1, w=1280, h=900, init=None):
    pg = browser.new_page(viewport={"width": w, "height": h},
                          device_scale_factor=dpr, color_scheme="dark")
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    if init:
        pg.add_init_script(init)
    pg.goto(path.as_uri())
    pg.wait_for_timeout(400)
    pg.evaluate("() => { halos = () => {}; }")  # halos read the wall clock (2026-09-12)
    return pg, errs


DAY = 86400


def snapshot_from(doc, window_days=90):
    """A drawable snapshot from a corpus2 manifest.

    The manifests carry a path, a line count, a last-change time and a commit count — enough
    for the product to draw, but not a working tree, so there is nothing in flight and nothing
    deleted. A file touched inside the window reads as modified against a start date that many
    days before the repository's own newest commit, which is what the product would show a
    reader who set that start date and then walked away (2026-09-14).
    """
    head = doc["head_time"]
    start = head - window_days * DAY
    files = []
    for f in doc["files"]:
        mt = f.get("mt", start)
        letter = "M" if mt >= start else "F"
        files.append({"p": f["p"], "s": letter, "t": mt, "n": 1, "m": "", "mt": mt,
                      "ln": f["ln"], "ln0": f["ln"], "ch": f.get("ch", 0), "kind": "authored"})
    return {"generated": head, "start": start, "tracked": len(files),
            "start_tracked": len(files), "changed": sum(1 for f in files if f["s"] == "M"),
            "files": files, "name": doc["name"], "cfg": {"leaf_cap": 24, "warn_lines": 400}}
