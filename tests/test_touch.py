import pathlib, sys

import pytest
import tree_watch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab import workbench
from tests.test_workbench import browser  # noqa: F401

NOW = "({h:HOVER?(HOVER.t==='l'?HOVER.f.p:HOVER.p):null,f:FOCUS})"
TARGETS = """(()=>{cv.scrollIntoView({block:'center'});const r=cv.getBoundingClientRect();
 const at=(x,y)=>[x*VIEW.s+VIEW.x,y*VIEW.s+VIEW.y],on=(x,y)=>{const p=at(x,y);return [r.left+p[0],r.top+p[1]];};
 // the first branch in HITS is not always the one a finger there would find: a denser tree
 // puts a leaf over its midpoint, so ask the product's own hit test first (2026-09-13)
 const lands=(g,x,y)=>{const p=at(x,y);return hitTest(p[0],p[1],TAP_REACH)===g;};
 const l=HITS.find(g=>g.t==='l'&&lands(g,g.x,g.y));
 const b=HITS.find(g=>g.t==='b'&&g.p&&lands(g,(g.x1+g.x2)/2,(g.y1+g.y2)/2));
 if(!l||!b)throw new Error('no leaf or branch a tap can reach');
 const ls=HITS.filter(g=>g.t==='l').sort((p,q)=>p.x-q.x);
 return {leaf:on(l.x,l.y),leafName:l.f.p,br:on((b.x1+b.x2)/2,(b.y1+b.y2)/2),brName:b.p,empty:[r.left+12,r.top+12],
         west:on(ls[0].x,ls[0].y),east:on(ls[ls.length-1].x,ls[ls.length-1].y)};})()"""

def snapshot():
    from growing_tree import Config, Tree
    return Tree(Config.load(str(ROOT), None, None, None)).snapshot()

def touched(browser, tmp_path, page, name):  # noqa: F811
    path = tmp_path / name
    path.write_text(page, encoding="utf-8")
    ctx = browser.new_context(viewport={"width": 412, "height": 915}, has_touch=True, is_mobile=True)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(path.as_uri())
    pg.wait_for_timeout(1200)
    return ctx, pg, errs

@pytest.fixture
def phone(browser, tmp_path):  # noqa: F811
    ctx, pg, errs = touched(browser, tmp_path, tree_watch.static_page(snapshot()), "product.html")
    yield pg, errs
    ctx.close()

def test_a_tap_reveals_a_leaf_and_a_second_tap_focuses_a_branch(phone):
    pg, errs = phone
    t = pg.evaluate(TARGETS)
    pg.touchscreen.tap(*t["leaf"]); pg.wait_for_timeout(300)
    assert pg.evaluate(NOW) == {"h": t["leafName"], "f": None}
    t = pg.evaluate(TARGETS)
    pg.touchscreen.tap(*t["br"]); pg.wait_for_timeout(300)
    assert pg.evaluate(NOW) == {"h": t["brName"], "f": None}
    pg.touchscreen.tap(*t["br"]); pg.wait_for_timeout(500)
    assert pg.evaluate("FOCUS") == t["brName"]
    assert not errs

def test_a_tap_on_empty_ground_clears(phone):
    pg, errs = phone
    pg.touchscreen.tap(*pg.evaluate(TARGETS)["leaf"]); pg.wait_for_timeout(300)
    assert pg.evaluate("HOVER") is not None
    pg.touchscreen.tap(*pg.evaluate(TARGETS)["empty"]); pg.wait_for_timeout(300)
    assert pg.evaluate("HOVER") is None
    assert not errs

def test_a_tap_that_drifts_a_fingers_width_still_counts(phone):
    pg, errs = phone
    cdp = pg.context.new_cdp_session(pg)
    t = pg.evaluate(TARGETS)
    x, y = t["leaf"]
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
    cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x + 9, "y": y + 9}]})
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    pg.wait_for_timeout(300)
    assert pg.evaluate(NOW) == {"h": t["leafName"], "f": None}
    assert not errs

@pytest.mark.parametrize("edge", ["west", "east"])
def test_the_tip_stays_inside_the_frame_at_either_edge(phone, edge):
    pg, errs = phone
    pg.touchscreen.tap(*pg.evaluate(TARGETS)[edge])
    pg.wait_for_timeout(350)
    assert pg.evaluate("""(()=>{const r=cv.getBoundingClientRect(),b=tip.getBoundingClientRect();
      return [b.left>=r.left-1, b.right<=r.right+1, b.top>=r.top-1, b.bottom<=r.bottom+1];})()""") == [True] * 4
    assert not errs

def test_the_tip_is_translucent(phone):
    pg, errs = phone
    pg.touchscreen.tap(*pg.evaluate(TARGETS)["leaf"])
    pg.wait_for_timeout(300)
    assert pg.evaluate("getComputedStyle(tip).backgroundColor").startswith("rgba(")
    assert not errs

def test_a_mouse_still_hovers_without_tapping(browser, tmp_path):  # noqa: F811
    pg = browser.new_page(viewport={"width": 1280, "height": 900})
    path = tmp_path / "desk.html"
    path.write_text(tree_watch.static_page(snapshot()), encoding="utf-8")
    pg.goto(path.as_uri()); pg.wait_for_timeout(1200)
    t = pg.evaluate(TARGETS)
    pg.mouse.move(*t["leaf"]); pg.wait_for_timeout(300)
    assert pg.evaluate(NOW) == {"h": t["leafName"], "f": None}
    pg.mouse.move(*t["empty"]); pg.wait_for_timeout(300)
    assert pg.evaluate("HOVER") is None
    pg.close()

def test_the_workbench_can_dock_the_tip_at_the_foot(browser, tmp_path):  # noqa: F811
    page = workbench.build_page(tree_watch.static_page(snapshot()), True)
    ctx, pg, errs = touched(browser, tmp_path, page, "bench.html")
    pg.evaluate("WB.set('tipDock','bottom')")
    pg.touchscreen.tap(*pg.evaluate(TARGETS)["leaf"])
    pg.wait_for_timeout(350)
    gap = pg.evaluate("(()=>{const r=cv.getBoundingClientRect(),b=tip.getBoundingClientRect();return Math.round(r.bottom-b.bottom);})()")
    ctx.close()
    assert 6 <= gap <= 20
    assert not errs
