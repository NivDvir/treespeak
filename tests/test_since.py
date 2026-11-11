import json, subprocess, sys
from pathlib import Path

import pytest
from treespeak import Config, Tree

WATCH = Path(__file__).resolve().parents[1] / "plugin" / "server" / "tree_watch.py"
START = "2026-09-05 17:40"
SNAPSHOT_KEYS = {"generated", "start", "tracked", "start_tracked", "changed", "files", "name", "cfg"}
FACTS_KEYS = {"summary", "fat_files", "directories", "thin_dirs", "fat_dirs", "hotspots",
              "grown_since_start", "new_since_start"}
SUMMARY_KEYS = {"tracked", "start_tracked", "changed", "start", "generated", "authored_lines",
                "authored_lines_at_start"}

def short(repo, rev):
    return repo.git("rev-parse", "--short", rev).strip()

def facts_of(repo, **kw):
    tree = Tree(Config.load(str(repo.path.resolve()), start=START, **kw))
    return tree.facts(tree.snapshot())

@pytest.fixture
def forked(make_repo):
    repo = make_repo()
    repo.write("old.py", "o\n" * 7)
    repo.commit("older", "2026-09-01 09:00")
    repo.write("a.py", "a\n" * 10)
    repo.commit("planted", "2026-09-01 10:00")
    repo.git("checkout", "-b", "feature")
    repo.write("b.py", "b\n" * 4)
    repo.write("a.py", "a\n" * 15)
    repo.commit("grow", "2026-09-02 10:00")
    return repo

@pytest.fixture
def tagged(make_repo):
    repo = make_repo()
    repo.write("a.py", "a\n" * 10)
    repo.commit("planted", "2026-09-01 10:00")
    repo.git("tag", "v1")
    repo.write("a.py", "a\n" * 12)
    repo.commit("grow", "2026-09-02 10:00")
    repo.write("b.py", "b\n" * 3)
    repo.commit("add", "2026-09-03 10:00")
    return repo

def test_branch_measures_from_the_merge_base(forked):
    facts = facts_of(forked, since="branch")
    assert [f["p"] for f in facts["new_since_start"]] == ["b.py"]
    assert facts["grown_since_start"] == [{"p": "a.py", "ln": 15, "ln0": 10, "delta": 5}]
    assert facts["summary"]["since"] == {"mode": "branch", "ref": "main", "sha": short(forked, "main"),
                                         "fallback": None}
    assert facts["summary"]["start"] == int(forked.git("log", "-1", "--format=%ct", "main"))
    assert facts["summary"]["start_tracked"] == 2

def test_a_file_from_before_the_branch_point_is_neither_grown_nor_new(forked):
    facts = facts_of(forked, since="branch")
    listed = {f["p"] for f in facts["new_since_start"] + facts["grown_since_start"]}
    assert "old.py" not in listed

def test_branch_on_the_default_branch_falls_back_to_the_date(forked):
    forked.git("checkout", "main")
    since = facts_of(forked, since="branch")["summary"]["since"]
    assert since["mode"] == "date" and since["ref"] is None
    assert isinstance(since["fallback"], str) and since["fallback"]

def test_branch_with_no_commit_of_its_own_falls_back(forked):
    forked.git("checkout", "-b", "fresh", "main")
    since = facts_of(forked, since="branch")["summary"]["since"]
    assert since["mode"] == "date" and since["fallback"]

def test_tag_measures_from_the_nearest_tag(tagged):
    facts = facts_of(tagged, since="tag")
    assert facts["summary"]["since"] == {"mode": "tag", "ref": "v1", "sha": short(tagged, "v1"), "fallback": None}
    assert [f["p"] for f in facts["new_since_start"]] == ["b.py"]
    assert facts["grown_since_start"][0]["ln0"] == 10

def test_tag_without_a_tag_falls_back(forked):
    since = facts_of(forked, since="tag")["summary"]["since"]
    assert since["mode"] == "date" and since["fallback"]

def test_ref_takes_a_sha_or_a_name(tagged):
    sha = tagged.git("rev-parse", "v1").strip()
    by_sha = facts_of(tagged, since="ref:" + sha)
    by_name = facts_of(tagged, since="ref:v1")
    assert by_sha["summary"]["since"] == {"mode": "ref", "ref": sha, "sha": short(tagged, "v1"), "fallback": None}
    assert by_name["summary"]["since"] == {"mode": "ref", "ref": "v1", "sha": short(tagged, "v1"), "fallback": None}
    assert by_sha["grown_since_start"] == by_name["grown_since_start"]
    assert [f["p"] for f in by_name["new_since_start"]] == ["b.py"]

def test_an_unknown_revision_is_refused(tagged):
    with pytest.raises(SystemExit) as refused:
        Config.load(str(tagged.path), since="ref:nope")
    assert "since: unknown revision nope" in str(refused.value)

def test_anything_else_is_refused(tagged):
    for odd in ("yesterday", "ref:", "2026-13-40"):
        with pytest.raises(SystemExit) as refused:
            Config.load(str(tagged.path), since=odd)
        assert "since: expected branch, tag, ref:<rev> or a date" in str(refused.value)

def test_a_bare_date_equals_the_same_start(tagged):
    where = str(tagged.path.resolve())
    as_since = Tree(Config.load(where, since="2026-09-02"))
    as_start = Tree(Config.load(where, start="2026-09-02 00:00"))
    assert as_since.cfg.start == as_start.cfg.start and as_since.cfg.start_epoch == as_start.cfg.start_epoch
    one, two = as_since.snapshot(), as_start.snapshot()
    key = lambda f: f["p"]
    assert sorted(one["files"], key=key) == sorted(two["files"], key=key)
    assert one["start"] == two["start"] and one["start_tracked"] == two["start_tracked"]
    timed = Config.load(where, since="2026-09-02 10:30")
    assert timed.start == "2026-09-02 10:30"
    since = as_since.facts(one)["summary"]["since"]
    assert since == {"mode": "date", "ref": None, "sha": short(tagged, "v1"), "fallback": None}

def test_the_file_since_yields_to_the_call_and_beats_start(tagged):
    tagged.write(".treespeak.json", json.dumps({"since": "tag", "start": "2026-09-02 12:00"}))
    where = str(tagged.path)
    assert Config.load(where).since == "tag"
    assert Config.load(where, since="ref:v1").since == "ref:v1"
    dated = Config.load(where, since="2026-09-03")
    assert dated.since is None and dated.start == "2026-09-03 00:00"

def test_an_explicit_start_beats_the_file_since(forked):
    forked.write(".treespeak.json", json.dumps({"since": "branch"}))
    where = str(forked.path)
    assert Config.load(where).since == "branch"
    dated = Config.load(where, start="2026-01-01 00:00")
    assert dated.since is None and dated.start == "2026-01-01 00:00"
    both = Config.load(where, start="2026-01-01 00:00", since="tag")
    assert both.since == "tag" and both.start == "2026-01-01 00:00"
    done = subprocess.run([sys.executable, str(WATCH), "--repo", where, "--start", "2026-01-01 00:00", "--facts"],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    summary = json.loads(done.stdout)["summary"]
    assert summary["since"] == {"mode": "date", "ref": None, "sha": None, "fallback": None}
    assert summary["start_tracked"] == 0

def test_unpushed_commits_on_the_default_branch_measure_from_its_remote(forked):
    forked.git("checkout", "main")
    forked.git("update-ref", "refs/remotes/origin/main", "main~1")
    facts = facts_of(forked, since="branch")
    assert facts["summary"]["since"] == {"mode": "branch", "ref": "origin/main", "sha": short(forked, "main~1"),
                                         "fallback": None}
    assert [f["p"] for f in facts["new_since_start"]] == ["a.py"]
    forked.git("update-ref", "refs/remotes/origin/main", "main")
    level = facts_of(forked, since="branch")["summary"]["since"]
    assert level["mode"] == "date" and level["fallback"]
    forked.git("update-ref", "refs/remotes/origin/main", "feature")
    ahead = facts_of(forked, since="branch")["summary"]["since"]
    assert ahead["mode"] == "date" and ahead["fallback"]

def test_the_base_follows_the_checkout(forked):
    forked.git("checkout", "-b", "other", "main~1")
    forked.write("c.py", "c\n" * 2)
    forked.commit("elsewhere", "2026-09-02 11:00")
    forked.git("checkout", "feature")
    tree = Tree(Config.load(str(forked.path.resolve()), start=START, since="branch"))
    first = tree.facts(tree.snapshot())
    assert first["summary"]["since"]["sha"] == short(forked, "main")
    forked.git("checkout", "other")
    second = tree.facts(tree.snapshot())
    assert second["summary"]["since"]["sha"] == short(forked, "main~1")
    assert second["summary"]["since"]["sha"] != first["summary"]["since"]["sha"]
    assert [f["p"] for f in second["new_since_start"]] == ["c.py"]
    assert second["summary"]["start_tracked"] == 1

def test_absent_since_changes_nothing_but_the_summary(forked):
    tree = Tree(Config(str(forked.path.resolve()), START))
    snap = tree.snapshot()
    facts = tree.facts(snap)
    assert set(snap) == SNAPSHOT_KEYS
    assert snap["start"] == tree.cfg.start_epoch
    assert set(facts) == FACTS_KEYS
    assert set(facts["summary"]) == SUMMARY_KEYS | {"since"}
    assert facts["summary"]["since"] == {"mode": "date", "ref": None, "sha": short(forked, "HEAD"), "fallback": None}
    early = Tree(Config(str(forked.path.resolve()), "2026-08-01 00:00"))
    assert early.facts(early.snapshot())["summary"]["since"]["sha"] is None

def test_the_command_line_takes_since(forked):
    done = subprocess.run([sys.executable, str(WATCH), "--repo", str(forked.path), "--since", "branch", "--facts"],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout)["summary"]["since"]["mode"] == "branch"
    refused = subprocess.run([sys.executable, str(WATCH), "--repo", str(forked.path), "--since", "ref:nope", "--facts"],
                             capture_output=True, text=True)
    assert refused.returncode != 0 and "since: unknown revision nope" in refused.stderr
    assert "Traceback" not in refused.stderr
