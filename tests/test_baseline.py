import pytest
from growing_tree import Config, Tree

START = "2026-09-05 17:40"

@pytest.fixture
def planted(make_repo):
    repo = make_repo()
    repo.write("kept.txt", "one\ntwo\nthree")
    repo.write("shot.png", b"\x89PNG\r\n\x1a\n\x00\x00binary\n")
    repo.write("skipme/hidden.txt", "a\nb\n")
    repo.commit("before the start", "2026-09-01 10:00")
    repo.write("grown.txt", "new\n")
    repo.commit("after the start", "2026-09-06 09:00")
    cfg = Config(str(repo.path.resolve()), START, skip=["skipme/"])
    return repo, Tree(cfg)

def entries(tree):
    return {f["p"]: f for f in tree.snapshot()["files"]}

def test_an_untouched_file_reads_the_same_at_the_baseline(planted):
    _, tree = planted
    kept = entries(tree)["kept.txt"]
    assert kept["ln"] == 3
    assert kept["ln0"] == kept["ln"]

def test_a_binary_file_has_no_baseline_lines(planted):
    _, tree = planted
    assert entries(tree)["shot.png"]["ln0"] == 0

def test_a_file_added_after_the_start_has_no_baseline(planted):
    _, tree = planted
    assert entries(tree)["grown.txt"]["ln0"] == 0

def test_the_baseline_count_uses_the_same_filter(planted):
    _, tree = planted
    snap = tree.snapshot()
    assert tree.baseline()["ln0"].keys() == {"kept.txt", "shot.png"}
    assert snap["start_tracked"] == 2

def test_growth_shows_against_the_baseline(planted):
    repo, tree = planted
    repo.write("kept.txt", "one\ntwo\nthree\nfour\n")
    kept = entries(tree)["kept.txt"]
    assert kept["ln"] == 4 and kept["ln0"] == 3
