import pathlib, sys

import pytest
import tree_watch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab import workbench
from tests.test_workbench import browser  # noqa: F401

NOW = "({h:HOVER?(HOVER.t==='l'?HOVER.f.p:HOVER.p):null,f:FOCUS})"
TARGETS = """(()=>{cv.scrollIntoView({block:'center'});const r=cv.getBoundingClientRect();
 const l=HITS.find(g=>g.t==='l'),b=HITS.find(g=>g.t==='b'&&g.p),on=(x,y)=>[r.left+x*VIEW.s+VIEW.x,r.top+y*VIEW.s+VIEW.y];
 return {leaf:on(l.x,l.y),leafName:l.f.p,br:on((b.x1+b.x2)/2,(b.y1+b.y2)/2),brName:b.p,empty:[r.left+12,r.top+12]};})()"""

@pytest.fixture
def phone(browser, tmp_path):  # noqa: F811
    from growing_tree import Config, Tree
    page = workbench.build_page(tree_watch.static_page(Tree(Config.load(str(ROOT), None, None, None)).snapshot()), True)
    path = tmp_path / "bench.html"
    path.write_text(page, encoding="utf-8")
    ctx = browser.new_context(viewport={"width": 412, "height": 915}, has_touch=True, is_mobile=True)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(path.as_uri())
    pg.wait_for_timeout(1200)
    yield pg, errs
    ctx.close()

def test_turning_the_argument_off_restores_the_product(phone):
    pg, errs = phone
    pg.evaluate("WB.set('tap',false)")
    pg.touchscreen.tap(*pg.evaluate(TARGETS)["leaf"])
    pg.wait_for_timeout(300)
    assert pg.evaluate(NOW) == {"h": None, "f": None}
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
    t = pg.evaluate(TARGETS)
    pg.touchscreen.tap(*t["leaf"]); pg.wait_for_timeout(300)
    assert pg.evaluate("HOVER") is not None
    pg.touchscreen.tap(*pg.evaluate(TARGETS)["empty"]); pg.wait_for_timeout(300)
    assert pg.evaluate("HOVER") is None
    assert not errs

def test_the_tip_docks_at_the_foot_of_the_box(phone):
    pg, errs = phone
    pg.evaluate("WB.set('tap',true);WB.set('tipDock','bottom')")
    pg.touchscreen.tap(*pg.evaluate(TARGETS)["leaf"])
    pg.wait_for_timeout(300)
    gap = pg.evaluate("(()=>{const r=cv.getBoundingClientRect(),b=tip.getBoundingClientRect();return Math.round(r.bottom-b.bottom);})()")
    assert 6 <= gap <= 20
    assert not errs

@pytest.mark.parametrize("edge", ["left", "right"])
def test_the_tip_stays_inside_the_frame_at_either_edge(phone, edge):
    pg, errs = phone
    t = pg.evaluate("""(w)=>{cv.scrollIntoView({block:'center'});const r=cv.getBoundingClientRect();
      const ls=HITS.filter(g=>g.t==='l').sort((a,b)=>a.x-b.x),l=w==='left'?ls[0]:ls[ls.length-1];
      return [r.left+l.x*VIEW.s+VIEW.x, r.top+l.y*VIEW.s+VIEW.y];}""", edge)
    pg.touchscreen.tap(*t)
    pg.wait_for_timeout(350)
    box = pg.evaluate("""(()=>{const r=cv.getBoundingClientRect(),b=tip.getBoundingClientRect();
      return [b.left>=r.left-1, b.right<=r.right+1, b.top>=r.top-1, b.bottom<=r.bottom+1];})()""")
    assert box == [True, True, True, True]
    assert not errs

def test_the_tip_is_translucent_by_default(phone):
    pg, errs = phone
    pg.touchscreen.tap(*pg.evaluate(TARGETS)["leaf"])
    pg.wait_for_timeout(300)
    assert pg.evaluate("getComputedStyle(tip).backgroundColor").startswith("rgba(")
    assert not errs
