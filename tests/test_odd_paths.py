import pytest
from growing_tree import Config, Tree

START = "2026-09-05 17:40"
SPACED = "test/fixtures/% of dogs.txt"
SNOWY = "snow ☃/flake.txt"

@pytest.fixture
def odd(make_repo):
    repo = make_repo()
    repo.write(SPACED, "one\ntwo\n")
    repo.write(SNOWY, "a\nb\nc\n")
    repo.write("plain.py", "x\n")
    repo.commit("planted", "2026-09-01 10:00")
    return Tree(Config(str(repo.path.resolve()), START))

def test_git_quotes_the_snowy_path_but_the_snapshot_does_not(odd):
    assert "\\342\\230\\203" in odd.run(["-c", "core.quotePath=true", "ls-files"])
    assert {f["p"] for f in odd.snapshot()["files"]} == {SPACED, SNOWY, "plain.py"}

def test_a_key_holding_a_space_does_not_stop_the_batch(odd):
    lines = {f["p"]: f["ln"] for f in odd.snapshot()["files"]}
    assert lines == {SPACED: 2, SNOWY: 3, "plain.py": 1}

def test_the_baseline_counts_lines_for_every_odd_path(odd):
    assert odd.baseline()["ln0"] == {SPACED: 2, SNOWY: 3, "plain.py": 1}
