"""One place for the corpus, the static page and the browser the lab tools share."""

import contextlib, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugin" / "server"))
import tree_watch

CORPUS = ROOT / "lab" / "corpus"
OUTCOMES = ROOT / "lab" / "outcomes"
CHROMIUM = "/opt/pw-browsers/chromium"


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
