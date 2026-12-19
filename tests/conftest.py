import json, os, subprocess, sys, time
from pathlib import Path
import pytest


def pytest_configure(config):
    config.addinivalue_line("markers", "local_only: needs claude, or records node's last-bit difference from Chromium; left out of the workflow's run")


SERVER = Path(__file__).resolve().parents[1] / "plugin" / "server"
sys.path.insert(0, str(SERVER))

def stamp(when):
    return "%d +0000" % int(time.mktime(time.strptime(when, "%Y-%m-%d %H:%M")))

class Repo:
    def __init__(self, path):
        self.path = path
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.com")

    def git(self, *args, **kw):
        return subprocess.run(["git", "-C", str(self.path)] + list(args), check=True,
                              capture_output=True, text=True, **kw).stdout

    def write(self, rel, text):
        target = self.path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode() if isinstance(text, str) else text)

    def commit(self, message, when, paths=("-A",)):
        self.git("add", *paths)
        env = dict(os.environ, GIT_AUTHOR_DATE=stamp(when), GIT_COMMITTER_DATE=stamp(when))
        self.git("commit", "-m", message, "--allow-empty", env=env)

@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    path = tmp_path / "home"
    path.mkdir()
    monkeypatch.setenv("HOME", str(path))
    return path

@pytest.fixture
def make_repo(tmp_path):
    made = []
    def build(name="sample"):
        path = tmp_path / name
        path.mkdir()
        made.append(Repo(path))
        return made[-1]
    return build

RETICLE_RULES = {
    "start": "2026-09-05 17:40", "port": 8770, "trunk": "reticle-access",
    "skip": ["angular/node_modules/", "swift/.build/", "angular/dist/", "angular/.angular/", "data/"],
    "keep": ["data/*/baseline/*"],
    "kinds": {
        "generated": {"names": ["package-lock.json", "Package.resolved"],
                      "suffixes": [".lock", ".min.js", ".min.css"], "segments": ["dist", ".angular"]},
        "vendored": {"prefixes": [".vale/styles/ai-tells/", ".vale/styles/ai-tells-commits/", "angular/tools/"]},
        "data": {"prefixes": ["corpus/", "data/", "tests/fixtures/"], "suffixes": [".png", ".jpg", ".pdf"]}},
    "leaf_cap": 24, "warn_lines": 400, "max_read": 2097152,
}

@pytest.fixture
def reticle_config(make_repo):
    from treespeak import Config
    repo = make_repo("reticle-access")
    repo.write(".treespeak.json", json.dumps(RETICLE_RULES))
    repo.commit("seed", "2026-09-01 10:00")
    return Config.load(str(repo.path))
