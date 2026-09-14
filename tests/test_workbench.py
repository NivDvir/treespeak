import hashlib, pathlib, re, sys

import pytest
import tree_watch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab import workbench

PAGE = pathlib.Path(tree_watch.PAGE_PATH).read_text(encoding="utf-8")
CHROMIUM = "/opt/pw-browsers/chromium"
CACHE = {}

def md5(b): return hashlib.md5(b).hexdigest()

def test_every_numeric_name_is_declared_once_and_becomes_a_let():
    out = workbench.build_page(PAGE, False)
    for name in workbench.NUMERIC:
        found = re.findall(r"\b(?:const|let) [^;\n]*\b" + name + r"=", out)
        assert len(found) == 1 and found[0].startswith("let "), name

def test_const_to_let_is_idempotent():
    once = workbench.loosen(PAGE)
    assert workbench.loosen(once) == once

def test_the_page_is_untouched_but_for_the_wrap_and_the_appended_blocks():
    out = workbench.build_page(PAGE, False)
    core = out.replace("\n" + workbench.assets(False), "", 1).replace(workbench.OPEN, "", 1).replace(workbench.CLOSE, "", 1)
    assert core != out
    for name in workbench.NUMERIC:
        m = re.search(r"const [^;\n]*\b" + name + r"=[^;\n]*;", PAGE)
        if m: core = core.replace("let " + m.group(0)[len("const "):], m.group(0), 1)
    assert core == PAGE

def test_a_missing_declaration_stops_the_build():
    with pytest.raises(SystemExit):
        workbench.loosen(PAGE.replace("TRUNK_W=18", "TRUNK_WIDE=18"))

def test_the_static_page_keeps_its_snapshot_and_carries_the_registry():
    out = workbench.build_page(tree_watch.static_page({"name": "sample", "files": []}), True)
    assert "const SNAP=" in out and "WB_REALMS" in out and "WB.applyRecipe" in out
    with pytest.raises(SystemExit):
        workbench.build_page(PAGE, True)

@pytest.fixture(scope="module")
def browser():
    api = pytest.importorskip("playwright.sync_api")
    try:
        pw = api.sync_playwright().start()
        b = pw.chromium.launch(executable_path=CHROMIUM, args=["--no-proxy-server"])
    except Exception as exc:
        pytest.skip("playwright cannot launch: %s" % exc)
    yield b
    b.close(); pw.stop()

def built(tmp_path):
    if not CACHE:
        from growing_tree import Config, Tree
        base = tree_watch.static_page(Tree(Config.load(str(ROOT), None, None, None)).snapshot())
        CACHE["product"], CACHE["bench"] = base, workbench.build_page(base, True)
    out = []
    for name in ("product", "bench"):
        path = tmp_path / (name + ".html")
        path.write_text(CACHE[name], encoding="utf-8")
        out.append(path)
    return out

def opened(browser, path, frag="", w=1280, h=900):
    pg = browser.new_page(viewport={"width": w, "height": h}, color_scheme="dark")
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(path.as_uri() + frag)
    pg.wait_for_timeout(500)
    pg.evaluate("() => { halos = () => {}; }")  # halos read the wall clock, so two renders of one snapshot differ (2026-09-12)
    return pg, errs

def shot(pg):
    pg.evaluate("() => relayout()")
    return pg.locator("#cv").screenshot()

# the guarantee is the drawing, so compare the canvas itself: an element screenshot also carries the
# rounded corner's antialiasing, which drifts by 1/255 on six pixels with the page's weight (2026-09-12)
def bitmap(pg):
    pg.evaluate("() => relayout()")
    return pg.evaluate("() => cv.toDataURL()")

def box(pg):
    return pg.evaluate("() => {const b=cv.getBoundingClientRect();return [b.x,b.y,b.width,b.height,cv.width,cv.height];}")

# The product's own defect, found while widening the corpus: relayout feeds its own input.
# Each pass rescales leaf lengths that were already clamped, so twelve passes over one snapshot
# give twelve different canvases and never settle. It shows up here because the workbench used
# to spend one pass the product had not. Waiting on Niv, since the file is his (2026-09-14).
@pytest.mark.xfail(strict=True, reason="relayout is not a fixed point on a dense tree")
def test_a_second_relayout_draws_the_same_thing(browser, tmp_path):
    product = built(tmp_path)[0]
    pg, errs = opened(browser, product)
    once = bitmap(pg)
    twice = bitmap(pg)
    pg.close()
    assert not errs, errs
    assert once == twice

def test_the_bare_workbench_draws_the_product_exactly(browser, tmp_path, capsys):
    product, bench = built(tmp_path)
    one, errs1 = opened(browser, product)
    two, errs2 = opened(browser, bench, "#bare")
    bitmaps, boxes = [bitmap(one), bitmap(two)], [box(one), box(two)]
    one.close(); two.close()
    assert not errs1 and not errs2, (errs1, errs2)
    with capsys.disabled():
        print("\nT1 product %s  workbench %s" % (md5(bitmaps[0].encode()), md5(bitmaps[1].encode())))
    assert bitmaps[0] == bitmaps[1]
    assert boxes[0] == boxes[1]

def test_every_argument_has_a_control_and_the_toolbars_hide(browser, tmp_path):
    bench = built(tmp_path)[1]
    pg, errs = opened(browser, bench)
    missing = pg.evaluate("() => WB_REALMS.flatMap(r => r.args.map(a => a.id))"
                          ".filter(id => !document.querySelector('#wb [data-id=\"' + id + '\"]'))")
    assert missing == []
    assert pg.evaluate("() => document.querySelectorAll('#wb fieldset.wb-bar').length") == len(
        pg.evaluate("() => WB_REALMS.map(r => r.id)")) + 1
    pg.evaluate("() => { document.querySelector('.wb-recipebar [data-act=\"bare\"]').click(); }")
    hidden = pg.evaluate("() => [document.getElementById('wb').classList.contains('bare'),"
                         "[...document.querySelectorAll('.wb-slot')].every(s => !s.offsetParent)]")
    pg.evaluate("() => { document.querySelector('[data-act=\"copy\"]').click(); }")
    recipe = pg.evaluate("() => document.querySelector('.wb-recipe').value")
    pg.close()
    assert not errs, errs
    assert hidden == [True, True]
    assert '"constants"' in recipe and '"wb"' in recipe

def test_an_argument_changes_the_drawing(browser, tmp_path):
    product, bench = built(tmp_path)
    one, errs1 = opened(browser, product)
    base = bitmap(one); one.close()
    pg, errs = opened(browser, bench, "#bare")
    assert bitmap(pg) == base
    pg.evaluate("() => WB.set('TRUNK_W', 30)")
    assert bitmap(pg) != base
    assert pg.evaluate("() => JSON.stringify(WB.recipe().constants)") == '{"TRUNK_W":30}'
    pg.evaluate("() => WB.reset()")
    assert pg.evaluate("() => WB.touched.size") == 0
    pg.close()
    assert not errs1 and not errs, (errs1, errs)

# the argument goes back, and the recipe goes back; only the pixels cannot, because every
# intervening pass moved them. Same defect as above, same owner (2026-09-14)
@pytest.mark.xfail(strict=True, reason="relayout is not a fixed point on a dense tree")
def test_reset_puts_the_drawing_back(browser, tmp_path):
    product, bench = built(tmp_path)
    one, errs1 = opened(browser, product)
    base = bitmap(one); one.close()
    pg, errs = opened(browser, bench, "#bare")
    pg.evaluate("() => WB.set('TRUNK_W', 30)"); bitmap(pg)
    pg.evaluate("() => WB.reset()")
    back = bitmap(pg)
    pg.close()
    assert not errs1 and not errs, (errs1, errs)
    assert back == base

def test_the_toolbars_do_not_scroll_sideways_on_a_phone(browser, tmp_path):
    bench = built(tmp_path)[1]
    pg, errs = opened(browser, bench, "", 412, 915)
    pg.evaluate("() => relayout()")
    root = pg.evaluate("() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]")
    pg.close()
    assert not errs, errs
    assert root[0] <= root[1], root
