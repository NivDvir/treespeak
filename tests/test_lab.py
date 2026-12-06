import pathlib, sys

import pytest
import tree_watch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab.trial import apply_strategy

PAGE = pathlib.Path(tree_watch.PAGE_PATH).read_text(encoding="utf-8")

def test_a_constant_takes_the_new_value_and_leaves_the_page_alone():
    assert "LEAF_WID_RATIO=0.48" in PAGE
    out = apply_strategy(PAGE, {"constants": {"LEAF_WID_RATIO": 0.6}}, ROOT)
    assert "LEAF_WID_RATIO=0.6" in out and "LEAF_WID_RATIO=0.48" not in out
    assert out.replace("LEAF_WID_RATIO=0.6", "LEAF_WID_RATIO=0.48") == PAGE

def test_a_length_bound_that_sizing_sets_is_laid_over_sizing():
    out = apply_strategy(PAGE, {"constants": {"LEAF_LEN_MAX": 40}}, ROOT)
    assert out.startswith(PAGE.replace("LEAF_LEN_MAX=37", "LEAF_LEN_MAX=40"))
    assert out.endswith("<script>{const own=sizing;sizing=function(){own();LEAF_LEN_MAX=40;};relayout();}</script>")
    assert apply_strategy(PAGE, {"constants": {"TRUNK_W": 12}}, ROOT).endswith("</script>\n")

def test_a_name_that_is_not_a_numeric_constant_stops_the_trial():
    with pytest.raises(SystemExit):
        apply_strategy(PAGE, {"constants": {"NOT_A_CONSTANT": 3}}, ROOT)

def test_colours_are_appended_as_a_root_override():
    light = apply_strategy(PAGE, {"colors": {"light": {"wood": "#7a5233"}}}, ROOT)
    assert light.startswith(PAGE) and ":root{--wood:#7a5233;}" in light
    dark = apply_strategy(PAGE, {"colors": {"dark": {"wood": "#c9975f"}}}, ROOT)
    assert dark.count("--wood:#c9975f;") == 2 and ':root[data-theme="dark"]{--wood:#c9975f;}' in dark

def test_an_override_file_is_appended_inside_a_script(tmp_path):
    (tmp_path / "override.js").write_text("drawLeaf = function(){};\nrelayout();\n", encoding="utf-8")
    out = apply_strategy(PAGE, {"override": "override.js"}, tmp_path)
    assert out.startswith(PAGE) and out.endswith("<script>drawLeaf = function(){};\nrelayout();\n</script>")

def test_the_drift_tool_reads_each_organs_width_from_the_page():
    sys.path.insert(0, str(ROOT / "lab"))
    import tissue_drift
    hw = tissue_drift.half_widths()
    # spec 3.1: serpent 0.72, lance 0.48, hexblade 0.65, bract 0.68, shield 0.78, console 0.66, folio 0.68
    want = {"src/a.py": 0.36, "b.zzz": 0.24, "inc/a.h": 0.325, ".gitignore": 0.34, "src/app/x.component.ts": 0.39,
            "Makefile": 0.33, "LICENSE": 0.34}
    assert {p: round(hw(p), 6) for p in want} == want
