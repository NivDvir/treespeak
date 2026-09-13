import json, re, subprocess, sys
from pathlib import Path

import pytest
from growing_tree import Config, Tree
import tree_watch

@pytest.fixture
def grove(make_repo):
    repo = make_repo()
    repo.write("src/a.py", "x\n" * 3)
    repo.write("src/<b>.py", "y\n")
    repo.commit("planted", "2026-09-01 10:00")
    return Tree(Config(str(repo.path.resolve()), "2026-09-05 17:40"))

def test_the_page_carries_the_snapshot_and_no_live_wiring(grove):
    data = grove.snapshot()
    page = tree_watch.static_page(data)
    assert "EventSource" not in page and "fetch('/data')" not in page
    m = re.search(r"const SNAP=(.*?);receive\(SNAP\);", page)
    assert m and "<" not in m.group(1)
    assert json.loads(m.group(1)) == data

def test_only_the_boot_line_differs_from_the_served_page(grove):
    page = tree_watch.static_page(grove.snapshot())
    m = re.search(r"const SNAP=.*?;receive\(SNAP\);", page)
    original = Path(tree_watch.PAGE_PATH).read_text(encoding="utf-8")
    assert page.replace(m.group(0), tree_watch.BOOT) == original

def test_the_flag_prints_the_page_and_starts_no_server(grove):
    out = subprocess.run([sys.executable, tree_watch.__file__, "--repo", grove.cfg.repo, "--static"],
                         check=True, capture_output=True, text=True, timeout=30).stdout
    assert out.startswith("<!doctype html>") and "const SNAP=" in out
