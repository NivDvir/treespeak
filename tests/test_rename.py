import json, os, re, stat, subprocess
from collections import Counter
from pathlib import Path

from treespeak import Config, repo_id, state_dir

ROOT = Path(__file__).resolve().parents[1]
LAUNCH = ROOT / "plugin" / "server" / "mcp_launch.sh"
OLD_NAME = re.compile(r"growing[-_ ]tree|growing_tree|GROWING_TREE", re.I)
# every mention of the old name left on purpose: the config fallback, the state-dir move in
# Python and in the launcher, the MCP server's config stamp, the README's two sentences, the ruling,
# and the tests of those
ALLOWED = {"plugin/server/treespeak.py": 4, "plugin/server/mcp_launch.sh": 3, "plugin/server/tree_mcp.py": 1,
           "README.md": 2, "CLAUDE.md": 1,
           "tests/test_rename.py": 10}

def seeded(make_repo):
    repo = make_repo()
    repo.write("a.py", "x\n")
    repo.commit("seed", "2026-09-01 10:00")
    return str(repo.path.resolve())

def test_an_old_state_dir_moves_once_and_keeps_its_start(make_repo, home):
    repo = seeded(make_repo)
    old = home / ".the-growing-tree" / repo_id(repo)
    old.mkdir(parents=True)
    (old / "start").write_text("2026-09-03 08:00\n")
    assert Config.load(repo).start == "2026-09-03 08:00"
    assert not (home / ".the-growing-tree").exists()
    assert (home / ".treespeak" / repo_id(repo) / "start").read_text() == "2026-09-03 08:00\n"
    (home / ".the-growing-tree").mkdir()
    state_dir(repo)
    assert (home / ".the-growing-tree").is_dir() and (home / ".treespeak" / repo_id(repo) / "start").exists()

def test_the_new_config_name_is_read_and_the_old_one_still_is(make_repo):
    repo = make_repo()
    repo.write(".growing-tree.json", json.dumps({"start": "2026-09-01 09:00", "trunk": "old"}))
    repo.commit("seed", "2026-09-01 10:00")
    assert Config.load(str(repo.path)).trunk == "old"
    repo.write(".treespeak.json", json.dumps({"start": "2026-09-01 09:00", "trunk": "new"}))
    assert Config.load(str(repo.path)).trunk == "new"

def fake_venv(where, says):
    python = where / "venv" / "bin" / "python"
    python.parent.mkdir(parents=True)
    python.write_text("#!/bin/sh\necho %s\n" % says)
    python.chmod(python.stat().st_mode | stat.S_IXUSR)

def launch(home):
    return subprocess.run(["bash", str(LAUNCH)], env=dict(os.environ, HOME=str(home)),
                          capture_output=True, text=True, timeout=30)

def test_the_launcher_moves_an_old_state_dir(home):
    fake_venv(home / ".the-growing-tree", "old")
    done = launch(home)
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == "old"
    assert not (home / ".the-growing-tree").exists() and (home / ".treespeak" / "venv" / "bin" / "python").exists()

def test_the_launcher_leaves_an_existing_new_dir_alone(home):
    fake_venv(home / ".the-growing-tree", "old")
    fake_venv(home / ".treespeak", "new")
    done = launch(home)
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == "new"
    assert (home / ".the-growing-tree" / "venv" / "bin" / "python").exists()

def test_the_old_name_is_left_only_where_it_is_meant():
    files = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-co", "--exclude-standard"],
                           check=True, capture_output=True, text=True).stdout.split()
    found = Counter()
    for rel in files:
        if rel.startswith(("lab/corpus/", "lab/corpus2/", "lab/outcomes/")) or not (ROOT / rel).is_file(): continue
        try: text = (ROOT / rel).read_text(encoding="utf-8")
        except UnicodeDecodeError: continue
        n = sum(1 for line in text.splitlines() if OLD_NAME.search(line))
        if n: found[rel] = n
    assert dict(found) == ALLOWED
