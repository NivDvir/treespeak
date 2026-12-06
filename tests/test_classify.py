from treespeak import Config

def default_config(make_repo):
    repo = make_repo()
    repo.write("a.py", "x\n")
    repo.commit("seed", "2026-09-01 10:00")
    return Config.load(str(repo.path), start="2026-09-01 09:00")

def test_the_reticle_access_rules(reticle_config):
    cfg = reticle_config
    assert cfg.classify("angular/package-lock.json") == "generated"
    assert cfg.classify(".vale/styles/ai-tells/x.yml") == "vendored"
    assert cfg.classify("corpus/x.json") == "data"
    assert cfg.classify("tools/x.py") == "authored"

def test_the_defaults(make_repo):
    cfg = default_config(make_repo)
    assert cfg.classify("yarn.lock") == "generated"
    assert cfg.classify("vendor/x.js") == "vendored"
    assert cfg.classify("a.webp") == "data"
    assert cfg.classify("a/favicon.ico") == "data"
    assert cfg.classify("access/reach/reach.py") == "authored"

def test_the_first_matching_kind_wins(make_repo):
    cfg = default_config(make_repo)
    assert cfg.classify("vendor/bundle.min.js") == "generated"
    assert cfg.classify("vendor/logo.png") == "vendored"
