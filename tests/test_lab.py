import pathlib, sys

import pytest
import tree_watch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab.trial import apply_strategy

PAGE = pathlib.Path(tree_watch.PAGE_PATH).read_text(encoding="utf-8")

def test_a_constant_takes_the_new_value_and_leaves_the_page_alone():
    out = apply_strategy(PAGE, {"constants": {"LEAF_WID_RATIO": 0.6}}, ROOT)
    assert "LEAF_WID_RATIO=0.6" in out and "LEAF_WID_RATIO=0.42" not in out
    assert out.replace("LEAF_WID_RATIO=0.6", "LEAF_WID_RATIO=0.42") == PAGE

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
