import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lab" / "backdrop"))
import capture
import scene as scene_module
import tiers

SCENE = ROOT / "lab" / "backdrop" / "scene.py"


def path(a, d, t=None, clip=()):
    return {"tag": "path", "a": a, "d": d, "t": t, "clip": list(clip)}


def text(t):
    return {"tag": "text", "a": {"fill": "#fff", "font": "bold 7px system-ui"}, "x": "0.5", "y": "1.25", "text": "TS", "t": t, "clip": []}


BODY = {"fill": "#3776ab"}
HALF = {"fill": "#ffd43b"}
RIM = {"fill": "none", "stroke": "#0e1116", "stroke-width": "1.3"}
VEIN = {"fill": "none", "stroke": "#ffffff", "stroke-width": "0.5"}


def test_pixel_puts_path_numbers_on_whole_pixels_halves_to_even():
    assert tiers.whole_path("M10.4 20.5 L-3.6 2.5e-1 Q1.5 -0.4 7 7.49 Z") == "M10 20 L-4 0 Q2 0 7 7 Z"


def test_pixel_puts_translations_on_whole_pixels_and_leaves_the_linear_part():
    t = "translate(10.6,-3.2)rotate(33.3)matrix(0.8660254 0.5 -0.5 0.8660254 12.7 -4.4)"
    assert tiers.whole_translation(t) == "translate(11 -3)rotate(33.3)matrix(0.8660254 0.5 -0.5 0.8660254 13 -4)"
    assert tiers.whole_translation(None) is None


def test_pixel_turns_rotations_to_whole_degrees_and_matrices_to_three_decimals():
    assert tiers.turned("translate(4 5)rotate(33.6)") == "translate(4 5)rotate(34)"
    assert tiers.turned("rotate(-0.4)") == "rotate(0)"
    assert tiers.turned("matrix(0.8660254 0.5 -0.0001 1.0004 13 -4)") == "matrix(0.866 0.5 0 1 13 -4)"
    assert tiers.turned("") == ""


def test_pixel_applies_both_to_items_and_clips_and_keeps_text_where_it_is():
    sc = {"items": [path(BODY, "M0.6 0 L3.4 1.5 Z", "translate(1.5 2.5)rotate(10.5)", ["c-1"]), text("translate(1.5 2.5)")],
          "clips": {"c-1": {"d": "M0.2 0.7 L9.9 0 Z", "t": "translate(0.5 0)", "rule": "nonzero"}}}
    got = tiers.pixel(sc)
    assert got["items"][0]["d"] == "M1 0 L3 2 Z" and got["items"][0]["t"] == "translate(2 2)rotate(10)"
    assert got["items"][1]["t"] == "translate(2 2)" and got["items"][1]["x"] == "0.5"
    assert got["clips"]["c-1"] == {"d": "M0 1 L10 0 Z", "t": "translate(0 0)", "rule": "nonzero"}
    assert sc["items"][0]["d"] == "M0.6 0 L3.4 1.5 Z"


def test_pixel_works_on_the_lean_list():
    sc = {"items": [path(BODY, "M0 0 L1 1 Z", None, ["c-1"]), path(VEIN, "M0 0 L1 1", None, ["c-1"])], "clips": {}}
    assert [it["a"] for it in tiers.pixel(sc)["items"]] == [BODY]


def test_coarse_drops_only_the_clipped_items_inside_a_leaf():
    leaf = "translate(5 5)rotate(30)"
    items = [
        path(BODY, "M0 0 L8 0 Z", leaf), path(HALF, "M0 0 L8 0 Z", leaf, ["c-1"]), path(RIM, "M0 0 L8 0 Z", leaf),
        path(HALF, "M0 0 L8 0 Z", None, ["c-1"]),
        path(HALF, "M0 0 L8 0 Z", "translate(9 9)", ["c-1"]),
        path(BODY, "M0 0 L8 0 Z", "translate(7 7)"), path(HALF, "M0 0 L8 0 Z", "translate(7 7)", ["c-1"]), text("translate(7 7)"),
    ]
    got = tiers.unveiled({"items": items, "clips": {}})["items"]
    assert got == items[:1] + items[2:]
    assert tiers.leaves(items) == [[0, 1, 2]]
    assert tiers.coarse({"items": items, "clips": {}})["items"][1]["a"] == RIM


def test_leaves_of_an_empty_list_are_none():
    assert tiers.leaves([]) == []


def leafy(n=120):
    items, clips = [], {}
    for k in range(n):
        t = "translate(%d.37 %d.61)rotate(%d.4)" % (k * 7, k * 3, k)
        d = "M0 0 Q3.27 1.%02d 8.11 0 Q3.27 -1.73 0 0 Z" % k
        clips["c-%d" % k] = {"d": "M0 0 L%d.5 0 L8 4.25 Z" % (k % 9 + 2), "t": t, "rule": "nonzero"}
        items += [path(BODY, d, t), path(HALF, "M0.5 0 L8.25 0 L8.25 %d.75 Z" % (k % 7 + 1), t, ["c-%d" % k]),
                  path(VEIN, "M1.5 0 L7.25 0", t, ["c-%d" % k]), path(RIM, d, t)]
    return {"width": 1600, "height": 1000, "items": items, "clips": clips}


def sizes(sc, wrap):
    packed = lambda s: capture.size(capture.one_layer(s, wrap, False)[0])
    return {"lossless": packed(sc), "lean": packed(tiers.lean(sc)), "pixel": packed(tiers.pixel(sc)), "coarse": packed(tiers.coarse(sc))}


def test_the_ladder_takes_the_first_tier_that_fits(monkeypatch):
    monkeypatch.setattr(capture, "MIDDLE", 800)
    wrap = lambda s: capture.centered(s, 1600, 1000, opacity=0.9)
    sc = leafy()
    size = sizes(sc, wrap)
    assert size["lossless"] > size["lean"] > size["pixel"] > size["coarse"]
    for limit, want, thin, got in ((size["lossless"], "full", False, "lossless"), (size["lean"], "full", True, "lean"),
                                   (size["lean"] - 1, "pixel", True, "pixel"), (size["pixel"], "pixel", True, "pixel"),
                                   (size["pixel"] - 1, "coarse", True, "coarse"), (size["coarse"], "coarse", True, "coarse")):
        monkeypatch.setattr(capture, "MAX", limit)
        tier, text, flat, lean, items, problems = scene_module.ladder(sc, wrap)
        assert (tier, lean, problems) == (want, thin, []), limit
        assert capture.size(text) == size[got]
        assert capture.painted(flat) == sum(capture.subpaths(it["d"]) for it in items)
    monkeypatch.setattr(capture, "MAX", size["coarse"] - 1)
    tier, _, _, _, _, problems = scene_module.ladder(sc, wrap)
    assert tier == "coarse" and any("over %d" % (size["coarse"] - 1) in p for p in problems)
    monkeypatch.setattr(capture, "MAX", size["lean"] - 1)
    tier, _, _, _, _, problems = scene_module.ladder(sc, wrap, lean=False)
    assert tier == "full" and problems


def test_the_ladder_goes_coarser_only_for_a_scene_over_the_limits(monkeypatch):
    monkeypatch.setattr(capture, "MIDDLE", 800)
    monkeypatch.setattr(capture, "check", lambda svg: ["more than one <style>"])
    tier, _, _, _, _, problems = scene_module.ladder(leafy(), lambda s: capture.centered(s, 1600, 1000, opacity=0.9))
    assert tier == "full" and len(problems) == 1 and problems[0].endswith("more than one <style>")


def store(where, sc):
    done = subprocess.run([sys.executable, str(SCENE), "store", str(where)], capture_output=True, text=True,
                          input=json.dumps({"list": sc, "W": 1600, "H": 1000, "middle": 800, "placement": None}))
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_store_reports_the_tier_it_wrote(tmp_path):
    report = store(tmp_path / "st", leafy(4))
    assert report["tier"] == "full" and report["changed"] and report["problems"] == []
    assert (tmp_path / "st" / "scene.svg").exists()


def test_store_draws_nothing_when_even_coarse_is_over_the_limit(tmp_path):
    big = {"width": 1600, "height": 1000, "clips": {}, "items": [
        path({"fill": "#%06x" % k}, "M%d.1 %d.2 L%d.3 %d.4 Z" % (k, k % 97, k + 3, k % 89)) for k in range(9000)]}
    report = store(tmp_path / "st", big)
    assert report["tier"] == "coarse" and not report["changed"] and not report["lean"]
    assert any("over 131072" in p for p in report["problems"])
    assert not (tmp_path / "st").exists()
