import json
import pytest
from growing_tree import Config, DEFAULT_SKIP_SEGMENTS, state_dir

def test_defaults_without_a_config_file(make_repo):
    repo = make_repo()
    repo.write("a.py", "x\n")
    repo.commit("seed", "2026-09-01 10:00")
    cfg = Config.load(str(repo.path))
    assert cfg.repo == str(repo.path.resolve())
    assert cfg.port == 8770
    assert cfg.trunk == "sample"
    assert cfg.skip_prefixes == ()
    assert cfg.keep == []
    assert cfg.skip_segments == DEFAULT_SKIP_SEGMENTS
    assert cfg.leaf_cap == 24 and cfg.warn_lines == 400 and cfg.max_read == 2097152
    assert list(cfg.kinds) == ["generated", "vendored", "data"]

def test_file_key_replaces_that_default_entirely(make_repo):
    repo = make_repo()
    repo.write(".growing-tree.json", json.dumps({"start": "2026-09-01 09:00", "trunk": "planted",
                                                 "skip": ["out/"], "leaf_cap": 8}))
    repo.commit("seed", "2026-09-01 10:00")
    cfg = Config.load(str(repo.path))
    assert cfg.trunk == "planted"
    assert cfg.skip_prefixes == ("out/",)
    assert cfg.leaf_cap == 8
    assert cfg.warn_lines == 400

def test_kinds_from_file_replace_only_that_block(make_repo):
    repo = make_repo()
    repo.write(".growing-tree.json", json.dumps({"start": "2026-09-01 09:00",
                                                 "kinds": {"generated": {"names": ["only.json"]}}}))
    repo.commit("seed", "2026-09-01 10:00")
    cfg = Config.load(str(repo.path))
    assert cfg.kinds["generated"] == {"names": ["only.json"], "suffixes": [], "segments": [], "prefixes": []}
    assert cfg.kinds["vendored"]["segments"] == ["vendor", "third_party"]
    assert cfg.classify("yarn.lock") == "authored"
    assert cfg.classify("only.json") == "generated"

def test_cli_overrides_the_file(make_repo):
    repo = make_repo()
    repo.write(".growing-tree.json", json.dumps({"start": "2026-09-01 09:00", "port": 8770}))
    repo.commit("seed", "2026-09-01 10:00")
    cfg = Config.load(str(repo.path), port=8781, start="2026-09-02 11:30")
    assert cfg.port == 8781
    assert cfg.start == "2026-09-02 11:30"

def test_start_is_written_once_and_read_back(make_repo, home):
    repo = make_repo()
    repo.write("a.py", "x\n")
    repo.commit("seed", "2026-09-01 10:00")
    first = Config.load(str(repo.path))
    kept = (home / ".the-growing-tree").glob("*/start")
    assert [p.read_text().strip() for p in kept] == [first.start]
    assert Config.load(str(repo.path)).start == first.start
    assert state_dir(str(repo.path)).startswith(str(home))

def test_a_directory_that_is_not_a_repo(tmp_path):
    plain = tmp_path / "plain"
    plain.mkdir()
    with pytest.raises(SystemExit):
        Config.load(str(plain))

def test_a_custom_config_path(make_repo, tmp_path):
    repo = make_repo()
    repo.commit("seed", "2026-09-01 10:00")
    other = tmp_path / "elsewhere.json"
    other.write_text(json.dumps({"start": "2026-09-01 09:00", "trunk": "elsewhere"}))
    assert Config.load(str(repo.path), config_path=str(other)).trunk == "elsewhere"
