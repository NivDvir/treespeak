import hashlib, pathlib, re, sys

import pytest
import tree_watch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab import workbench
from lab.browser import CHROMIUM

PAGE = pathlib.Path(tree_watch.PAGE_PATH).read_text(encoding="utf-8")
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
    assert "TRUNK_W=21" in PAGE
    with pytest.raises(SystemExit):
        workbench.loosen(PAGE.replace("TRUNK_W=21", "TRUNK_WIDE=21"))

def test_the_static_page_keeps_its_snapshot_and_carries_the_registry():
    out = workbench.build_page(tree_watch.static_page({"name": "sample", "files": []}), True)
    assert "const SNAP=" in out and "WB_REALMS" in out and "WB.applyRecipe" in out
    with pytest.raises(SystemExit):
        workbench.build_page(PAGE, True)

@pytest.fixture(scope="module")
def browser():
    api = pytest.importorskip("playwright.sync_api")
    pw = None
    try:
        pw = api.sync_playwright().start()
        b = pw.chromium.launch(executable_path=CHROMIUM, args=["--no-proxy-server"])
    except Exception as exc:
        if pw: pw.stop()
        pytest.skip("playwright cannot launch: %s" % exc)
    yield b
    b.close(); pw.stop()

def built(tmp_path):
    if not CACHE:
        from treespeak import Config, Tree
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

# relayout used to feed its own input: stagger's factors survived the call, so a second pass
# resumed a relaxation that never converges and the same snapshot drew differently every time
# (2026-09-14)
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

# sizing() sets the length bounds from the file count on every relayout, so a moved knob must outlive it (2026-12-06)
def test_a_length_knob_holds_against_sizing_and_reset_hands_it_back(browser, tmp_path):
    product, bench = built(tmp_path)
    one, errs1 = opened(browser, product)
    base, sized = bitmap(one), one.evaluate("() => [LEAF_LEN_MIN, LEAF_LEN_MAX]")
    one.close()
    pg, errs = opened(browser, bench, "#bare")
    pg.evaluate("() => { WB.set('LEAF_LEN_MIN', 4); WB.set('LEAF_LEN_MAX', 60); }")
    moved, held = bitmap(pg), pg.evaluate("() => [LEAF_LEN_MIN, LEAF_LEN_MAX]")
    pg.evaluate("() => WB.reset()")
    back, again = bitmap(pg), pg.evaluate("() => [LEAF_LEN_MIN, LEAF_LEN_MAX]")
    pg.close()
    assert not errs1 and not errs, (errs1, errs)
    assert held == [4, 60] and moved != base
    assert again == sized and back == base

def test_the_toolbars_do_not_scroll_sideways_on_a_phone(browser, tmp_path):
    bench = built(tmp_path)[1]
    pg, errs = opened(browser, bench, "", 412, 915)
    pg.evaluate("() => relayout()")
    root = pg.evaluate("() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]")
    pg.close()
    assert not errs, errs
    assert root[0] <= root[1], root

def test_blocks_reads_a_files_nesting_and_leaves_flat_lines_out():
    text = "import os\n\nclass A:\n    def f(self):\n        return 1\n\n    x = 2\n\ndef g():\n    pass\n"
    assert workbench.blocks(text) == [10, [[2, 5, [[3, 2, []]]], [8, 2, []]]]

def test_the_tissue_realm_redraws_the_tree_and_reset_returns_the_product(browser, tmp_path):
    pg, errs = opened(browser, built(tmp_path)[1], "#bare")
    before = bitmap(pg)
    pg.evaluate("() => WB.applyRecipe({wb: {tissue: true}})")
    on = bitmap(pg)
    pg.evaluate("() => { const b = cv.getBoundingClientRect(); zoomTo(8, b.width / 2, b.height / 2); }")
    pg.evaluate("() => { resetView(); WB.reset(); }")
    pg.wait_for_timeout(100)
    after = bitmap(pg)
    pg.close()
    assert not errs, errs
    assert on != before and after == before

MERGE = "{wb: {filetree: true, rowLeaf: true, spotlight: true, search: true}}"
INKED = "() => { const o = document.getElementById('wbm-over'); if (!o) return -1;" \
        " const d = o.getContext('2d').getImageData(0, 0, o.width, o.height).data; let n = 0;" \
        " for (let i = 3; i < d.length; i += 4) if (d[i]) n++; return n; }"

def test_the_merge_realm_adds_nothing_until_it_is_switched_on(browser, tmp_path):
    pg, errs = opened(browser, built(tmp_path)[1])
    off = pg.evaluate("() => [!!document.getElementById('wbm-over'), !!document.getElementById('wbm-q'),"
                      " document.querySelectorAll('.wbm-leaf, .wbm-wood').length]")
    pg.close()
    assert not errs, errs
    assert off == [False, False, 0]

def test_the_merge_realm_dresses_the_rows_lights_the_hover_and_finds_a_file(browser, tmp_path):
    pg, errs = opened(browser, built(tmp_path)[1])
    pg.evaluate("() => { WB.applyRecipe(%s); treelist.expanded.add('plugin'); treelist.expanded.add('plugin/server'); relayout(); }" % MERGE)
    rows = pg.evaluate("() => [document.querySelectorAll('#treelist .dot.wbm-leaf').length,"
                       " document.querySelectorAll('#treelist .wbm-wood').length,"
                       " document.querySelectorAll('#treelist .row.d').length]")
    assert rows[0] > 0 and rows[1] == rows[2]
    assert pg.evaluate(INKED) == 0
    pg.evaluate("() => treelist.hoverRow('plugin/server/treespeak.py')")
    assert pg.evaluate(INKED) > 0
    pg.evaluate("() => hover(null)")
    pg.fill("#wbm-q", "tree_watch")
    found = pg.evaluate("() => [document.querySelector('.wbm-search output').textContent,"
                        " [...document.querySelectorAll('#treelist .row.f:not(.wbm-miss)')].map(r => r.dataset.p),"
                        " document.querySelector('.cvwrap').classList.contains('wbm-searching')]")
    lit = pg.evaluate(INKED)
    pg.fill("#wbm-q", "")
    pg.evaluate("() => WB.reset()")
    pg.wait_for_timeout(100)
    back = pg.evaluate("() => [!!document.getElementById('wbm-over'), !!document.getElementById('wbm-q'),"
                       " document.querySelector('.cvwrap').classList.contains('wbm-searching')]")
    pg.close()
    assert not errs, errs
    assert found[0].startswith("2 of ") and sorted(found[1]) == ["plugin/server/tree_watch.html", "plugin/server/tree_watch.py"] and found[2]
    assert lit > 0
    assert back == [False, False, False]

def test_the_file_list_shifts_the_tree_and_lights_hover_above_the_watermark(browser, tmp_path):
    pg, errs = opened(browser, built(tmp_path)[1], "", 900, 700)
    pg.evaluate("() => { WB.applyRecipe({wb: {fit: 'left', filetree: false}}); relayout(); }")
    x_closed = pg.evaluate("() => HITS.find(g => g.t === 'b' && g.p === '').x1")
    pg.evaluate("() => { WB.applyRecipe({wb: {fit: 'left', filetree: true}}); relayout(); }")
    x_open = pg.evaluate("() => HITS.find(g => g.t === 'b' && g.p === '').x1")
    pg.evaluate("() => treelist.hoverRow('plugin/server/treespeak.py')")
    hi_ink = pg.evaluate("() => { const h = document.getElementById('hi'); if (!h) return -1;"
                         " const d = h.getContext('2d').getImageData(0, 0, h.width, h.height).data;"
                         " let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i]) n++; return n; }")
    pg.evaluate("() => { WB.set('listShift', false); relayout(); }")
    x_unshifted = pg.evaluate("() => HITS.find(g => g.t === 'b' && g.p === '').x1")
    pg.close()
    assert not errs, errs
    assert x_open > x_closed + 80 and abs(x_unshifted - x_closed) < 1e-6, (x_closed, x_open, x_unshifted)
    assert hi_ink > 0
