import os

from treespeak import Config, Tree, repo_id

def worktree_of(make_repo, tmp_path):
    repo = make_repo()
    repo.write("a.py", "x\n")
    repo.write("b.md", "y\n")
    repo.commit("planted", "2026-09-01 10:00")
    wt = tmp_path / "wt"
    repo.git("worktree", "add", "-q", "-b", "side", str(wt))
    return repo, wt

def test_a_worktree_draws_its_files(make_repo, tmp_path):
    repo, wt = worktree_of(make_repo, tmp_path)
    assert (wt / ".git").is_file()
    tree = Tree(Config.load(str(wt)))
    snap = tree.snapshot()
    assert snap["tracked"] == 2
    assert tree.facts(snap)["summary"]["tracked"] == 2
    assert repo_id(tree.cfg.repo) != repo_id(str(repo.path.resolve()))

def test_a_worktree_refreshes_after_a_commit(make_repo, tmp_path):
    repo, wt = worktree_of(make_repo, tmp_path)
    tree = Tree(Config.load(str(wt)))
    assert tree.snapshot()["tracked"] == 2
    (wt / "c.py").write_text("z\n")
    repo.git("-C", str(wt), "add", "c.py")
    repo.git("-C", str(wt), "commit", "-q", "-m", "grown")
    assert tree.snapshot()["tracked"] == 3

def test_an_index_that_cannot_be_read_still_lists_the_files(make_repo, monkeypatch):
    repo = make_repo()
    repo.write("a.py", "x\n")
    repo.commit("planted", "2026-09-01 10:00")
    tree = Tree(Config.load(str(repo.path)))
    def refuse(path): raise OSError(path)
    monkeypatch.setattr(os.path, "getmtime", refuse)
    assert tree.snapshot()["tracked"] == 1
