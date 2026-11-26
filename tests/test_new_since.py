from treespeak import Config, Tree

START = "2026-09-05 17:40"

def entries(repo):
    tree = Tree(Config(str(repo.path.resolve()), START))
    snap = tree.snapshot()
    return {f["p"]: f for f in snap["files"]}, tree.facts(snap)

def made(make_repo):
    repo = make_repo()
    repo.write("data/blob.json.gz", b"\x1f\x8b\x00\x01\x02\xff\x00")
    repo.write("empty.py", "")
    repo.write("gone.py", "x\n" * 5)
    repo.write("keep.py", "k\n" * 3)
    repo.commit("planted", "2026-09-01 10:00")
    return repo

def names(facts):
    return [n["p"] for n in facts["new_since_start"]]

def test_files_present_at_start_with_no_lines_are_not_new(make_repo):
    repo = made(make_repo)
    repo.write("keep.py", "k\n" * 4)
    repo.commit("touch", "2026-09-06 09:00")
    files, facts = entries(repo)
    assert "nw" not in files["empty.py"] and "nw" not in files["keep.py"]
    assert "empty.py" not in names(facts) and "keep.py" not in names(facts)
    assert "nw" not in files.get("data/blob.json.gz", {})
    assert "data/blob.json.gz" not in names(facts)

def test_an_untracked_file_after_start_is_new(make_repo):
    repo = made(make_repo)
    repo.write("fresh.py", "f\n" * 2)
    files, facts = entries(repo)
    assert files["fresh.py"]["nw"] == 1
    assert "fresh.py" in names(facts)

def test_a_file_committed_after_start_is_new(make_repo):
    repo = made(make_repo)
    repo.write("added.py", "a\n" * 6)
    repo.commit("add", "2026-09-06 09:00")
    files, facts = entries(repo)
    assert files["added.py"]["nw"] == 1
    assert "added.py" in names(facts)

def test_a_deleted_file_is_not_new(make_repo):
    repo = made(make_repo)
    (repo.path / "gone.py").unlink()
    files, facts = entries(repo)
    assert files["gone.py"]["s"] == "D" and "nw" not in files["gone.py"]
    assert "gone.py" not in names(facts)
