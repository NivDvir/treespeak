import copy

import pytest
from treespeak import Config, Tree, compact

LISTS = ("fat_files", "directories", "thin_dirs", "fat_dirs", "hotspots", "grown_since_start", "new_since_start")

@pytest.fixture
def facts(make_repo):
    repo = make_repo()
    for i in range(4):
        repo.write("src/core/m%d.py" % i, "x\n" * (5 + i))
        repo.write("src/ui/deep/er/v%d.py" % i, "y\n" * (3 + i))
        repo.write("docs/d%d.md" % i, "z\n" * 2)
    repo.write("src/big.py", "b\n" * 450)
    repo.write("src/core/huge.py", "h\n" * 600)
    repo.commit("planted", "2026-09-01 10:00")
    for i in range(4):
        repo.write("src/core/m%d.py" % i, "x\n" * (9 + i))
        repo.write("src/core/n%d.py" % i, "n\n" * (1 + i))
        repo.write("lib/n%d.py" % i, "n\n" * (2 + i))
        repo.commit("grow %d" % i, "2026-09-06 0%d:00" % (i + 1))
    tree = Tree(Config(str(repo.path.resolve()), "2026-09-05 17:40"))
    return tree.facts(tree.snapshot())

def test_limit_cuts_each_list_and_counts_holds_the_uncut_lengths(facts):
    out = compact(facts, limit=2, depth=0)
    for name in LISTS:
        assert out["counts"][name] == len(facts[name])
        assert len(out[name]) == min(2, len(facts[name]))
    assert any(len(facts[name]) > 2 for name in LISTS)
    assert out["grown_since_start"] == facts["grown_since_start"][:2]
    assert [f["p"] for f in out["new_since_start"]] == ["lib/n3.py", "lib/n2.py"]
    assert [d["p"] for d in out["directories"]] == ["src", "src/core"]

def test_no_limit_and_no_depth_give_the_whole_lists(facts):
    out = compact(facts, limit=0, depth=0)
    frozen = lambda rows: {tuple(sorted(r.items())) for r in rows}
    for name in LISTS:
        if name in ("directories", "new_since_start"):
            assert frozen(out[name]) == frozen(facts[name]) and len(out[name]) == len(facts[name])
        else:
            assert out[name] == facts[name]
    assert out["summary"] == dict(facts["summary"], scope=None)
    assert set(out) == set(facts) | {"counts"}

def test_path_keeps_only_what_lies_under_it(facts):
    out = compact(facts, path="src/core", limit=0, depth=0)
    assert out["summary"]["scope"] == "src/core"
    for name in LISTS:
        assert all(r["p"] == "src/core" or r["p"].startswith("src/core/") for r in out[name])
    assert [d["p"] for d in out["directories"]] == ["src/core"]
    assert [f["p"] for f in out["fat_files"]] == ["src/core/huge.py"]
    assert len(out["new_since_start"]) == 4 and out["counts"]["new_since_start"] == 4
    assert out["summary"]["tracked"] == facts["summary"]["tracked"]

def test_a_trailing_slash_changes_nothing(facts):
    assert compact(facts, path="src/") == compact(facts, path="src")
    assert compact(facts, path="src/")["summary"]["scope"] == "src"

def test_a_sibling_with_the_same_prefix_is_outside_the_path(facts):
    assert all(not d["p"].startswith("src") for d in compact(facts, path="sr")["directories"])

def test_depth_cuts_directories_and_nothing_else(facts):
    whole, cut = compact(facts, limit=0, depth=0), compact(facts, limit=0, depth=1)
    assert {d["p"] for d in cut["directories"]} == {"docs", "lib", "src"}
    assert cut["counts"]["directories"] == 3
    for name in LISTS:
        if name != "directories":
            assert cut[name] == whole[name]
    assert {d["p"] for d in compact(facts, limit=0)["directories"]} == {"docs", "lib", "src", "src/core", "src/ui"}

def test_depth_counts_from_the_path(facts):
    out = compact(facts, path="src/ui", limit=0, depth=1)
    assert {d["p"] for d in out["directories"]} == {"src/ui", "src/ui/deep"}

def test_the_input_is_not_mutated(facts):
    before = copy.deepcopy(facts)
    out = compact(facts, path="src", limit=1, depth=1)
    out["summary"]["tracked"] = -1
    out["summary"]["since"]["mode"] = "changed"
    out["directories"][0]["files"] = -1
    assert facts == before
