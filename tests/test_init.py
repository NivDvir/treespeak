import json, subprocess, sys
from pathlib import Path

from treespeak import Config, Tree, propose

WATCH = Path(__file__).resolve().parents[1] / "plugin" / "server" / "tree_watch.py"

def proposed(repo):
    tree = Tree(Config.load(str(repo.path)))
    return propose(tree, tree.snapshot())

def test_a_directory_of_images_is_proposed_for_skip(make_repo):
    repo = make_repo()
    repo.write("src/a.py", "line\n" * 12)
    for i in range(25):
        repo.write("assets/p%02d.png" % i, b"\x89PNG")
    repo.commit("planted", "2026-09-01 10:00")
    out = proposed(repo)
    assert out["heavy"] == [{"p": "assets", "files": 25, "authored": 0, "kind": "data"}]
    assert out["proposal"] == {"trunk": "sample", "port": 8770, "skip": ["assets/"]}

def test_only_the_shallowest_heavy_directory_is_reported(make_repo):
    repo = make_repo()
    repo.write("src/a.py", "line\n" * 12)
    for i in range(25):
        repo.write("fixtures/deep/p%02d.png" % i, b"\x89PNG")
    repo.commit("planted", "2026-09-01 10:00")
    paths = [h["p"] for h in proposed(repo)["heavy"]]
    assert "fixtures" in paths and "fixtures/deep" not in paths

def test_a_repository_of_code_skips_nothing(make_repo):
    repo = make_repo()
    for i in range(25):
        repo.write("src/m%02d.py" % i, "x\n")
    repo.commit("planted", "2026-09-01 10:00")
    assert "skip" not in proposed(repo)["proposal"]

def test_the_init_flag_prints_the_proposal(make_repo):
    repo = make_repo()
    repo.write("src/a.py", "x\n")
    repo.commit("planted", "2026-09-01 10:00")
    done = subprocess.run([sys.executable, str(WATCH), "--repo", str(repo.path), "--init"],
                          capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    assert set(json.loads(done.stdout)) == {"proposal", "heavy"}
