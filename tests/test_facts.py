import os

import pytest
from treespeak import Config, Tree

START = "2026-09-05 17:40"

@pytest.fixture
def grove(make_repo):
    repo = make_repo()
    repo.write("src/fat.py", "line\n" * 500)
    repo.write("src/hot.py", "one\ntwo\nthree\n")
    repo.write("src/grow.py", "x\n" * 10)
    repo.write("deep/one/two/leaf.py", "y\n")
    repo.commit("planted", "2026-09-01 10:00")
    for n in range(3):
        repo.write("src/hot.py", "one\n%d\nthree\n" % n)
        repo.commit("touch hot", "2026-09-06 0%d:00" % (n + 1))
    repo.write("src/grow.py", "x\n" * 30)
    repo.write("src/new.py", "fresh\n" * 4)
    repo.commit("grow and add", "2026-09-06 09:00")
    return Tree(Config(str(repo.path.resolve()), START))

@pytest.fixture
def facts(grove):
    return grove.facts(grove.snapshot())

def test_the_summary_counts_authored_lines(facts):
    assert facts["summary"]["tracked"] == 5
    assert facts["summary"]["start_tracked"] == 4
    assert facts["summary"]["authored_lines"] == 500 + 3 + 30 + 1 + 4
    assert facts["summary"]["authored_lines_at_start"] == 500 + 3 + 10 + 1

def test_only_the_fat_file_is_fat(facts):
    assert [f["p"] for f in facts["fat_files"]] == ["src/fat.py"]
    assert facts["fat_files"][0] == {"p": "src/fat.py", "ln": 500, "ln0": 500, "delta": 0}

def test_the_often_changed_file_is_the_hotspot(facts):
    assert [h["p"] for h in facts["hotspots"]] == ["src/hot.py"]
    assert facts["hotspots"][0]["ch"] == 3

def test_growth_and_new_files_are_separate(facts):
    assert [g["p"] for g in facts["grown_since_start"]] == ["src/grow.py"]
    assert facts["grown_since_start"][0]["delta"] == 20
    assert [n["p"] for n in facts["new_since_start"]] == ["src/new.py"]

def test_the_pass_through_directories_are_thin(facts):
    assert [d["p"] for d in facts["thin_dirs"]] == ["deep", "deep/one"]

def test_every_ancestor_is_a_directory(facts):
    rows = {d["p"]: d for d in facts["directories"]}
    assert set(rows) == {"deep", "deep/one", "deep/one/two", "src"}
    assert rows["deep"] == {"p": "deep", "files": 1, "direct_files": 0, "authored_lines": 1,
                            "ln0": 1, "delta": 0, "child_dirs": 1}
    assert rows["src"]["direct_files"] == 4 and rows["src"]["child_dirs"] == 0
    assert rows["src"]["delta"] == 24

def test_the_heaviest_directory_is_fat(facts):
    assert facts["fat_dirs"][0]["p"] == "src"

def test_a_wide_directory_is_fat_by_its_file_count(grove):
    wide_dir = os.path.join(grove.cfg.repo, "wide")
    os.makedirs(wide_dir, exist_ok=True)
    for i in range(30):
        open(os.path.join(wide_dir, "f%02d.py" % i), "w").write("z\n")
    facts = grove.facts(grove.snapshot())
    wide = [d for d in facts["fat_dirs"] if d["p"] == "wide"]
    assert wide and wide[0]["direct_files"] == 30

def test_hotspots_that_tie_on_commits_times_lines_go_by_path(grove):
    snap = grove.snapshot()
    extra = [{"p": p, "s": "M", "ln": ln, "ln0": ln, "nw": 0, "ch": ch, "kind": "authored", "t": 0, "n": 1, "m": "", "mt": 0}
             for p, ch, ln in (("src/z.py", 2, 100), ("src/b.py", 4, 50), ("src/k.py", 5, 40), ("src/a.py", 1, 900))]
    snap = dict(snap, files=[f for f in snap["files"] if f["ch"] < 2] + extra)
    assert [h["p"] for h in grove.facts(snap)["hotspots"]] == ["src/b.py", "src/k.py", "src/z.py"]
