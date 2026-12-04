import json, os, sys, pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tomllib = pytest.importorskip("tomllib") if sys.version_info >= (3, 11) else None
if tomllib is None:
    pytest.skip("tomllib needs Python 3.11", allow_module_level=True)


def project():
    with open(os.path.join(ROOT, "pyproject.toml"), "rb") as fh:
        return tomllib.load(fh)["project"]


def test_version_matches_plugin_json():
    with open(os.path.join(ROOT, "plugin", ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
        assert project()["version"] == json.load(fh)["version"]


def test_package_has_no_dependencies():
    assert project()["dependencies"] == []


def test_only_the_viewer_is_a_command():
    assert project()["scripts"] == {"treespeak": "tree_watch:main"}
