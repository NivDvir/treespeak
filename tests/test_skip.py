from growing_tree import Config

def test_keep_rescues_a_baseline_under_a_skipped_prefix(reticle_config):
    cfg = reticle_config
    assert cfg.skip("data/x/baseline/y.json") is False
    assert cfg.skip("data/x/runs/y.json") is True
    assert cfg.skip("angular/node_modules/a.js") is True

def test_git_is_always_skipped(reticle_config):
    assert reticle_config.skip(".git/config") is True

def test_default_segments_skip_at_any_depth(make_repo):
    repo = make_repo()
    repo.write("a.py", "x\n")
    repo.commit("seed", "2026-09-01 10:00")
    cfg = Config.load(str(repo.path), start="2026-09-01 09:00")
    assert cfg.skip("node_modules/a.js") is True
    assert cfg.skip("angular/node_modules/deep/a.js") is True
    assert cfg.skip("swift/.build/x.o") is True
    assert cfg.skip("access/reach/reach.py") is False

def test_keep_overrides_a_segment_skip(make_repo):
    repo = make_repo()
    repo.write("a.py", "x\n")
    repo.commit("seed", "2026-09-01 10:00")
    cfg = Config.load(str(repo.path), start="2026-09-01 09:00")
    kept = Config(cfg.repo, cfg.start, keep=["dist/keep-me/*"])
    assert kept.skip("dist/other/a.js") is True
    assert kept.skip("dist/keep-me/a.js") is False
