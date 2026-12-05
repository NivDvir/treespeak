import json, os, struct, subprocess, sys
from pathlib import Path

import pytest
import tree_watch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tests.test_mcp import SERVER, VENV

CHROMIUM = os.environ.get("TREESPEAK_CHROMIUM") or "/opt/pw-browsers/chromium"
needs_chromium = pytest.mark.skipif(not os.access(CHROMIUM, os.X_OK), reason="no Chromium at " + CHROMIUM)

@pytest.fixture
def sapling(make_repo):
    repo = make_repo("sapling")
    repo.write("src/app.py", "line\n" * 12)
    repo.write("src/web/index.ts", "line\n" * 30)
    repo.commit("planted", "2026-09-01 10:00")
    return repo.path.resolve()

def png_size(path):
    data = Path(path).read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    return list(struct.unpack(">II", data[16:24]))

@needs_chromium
def test_png_writes_the_drawing_at_its_scale_and_leaves_no_server(sapling, tmp_path):
    out = tmp_path / "tree.png"
    done = subprocess.run([sys.executable, tree_watch.__file__, "--repo", str(sapling), "--png", str(out),
                           "--width", "640", "--height", "400", "--scale", "2", "--theme", "dark", "--focus", "src"],
                          env=dict(os.environ, TREESPEAK_BROWSER=CHROMIUM), capture_output=True, text=True, timeout=180)
    assert done.returncode == 0, done.stderr
    assert png_size(out) == [1280, 800]

def test_png_without_a_browser_exits_2_and_writes_nothing(sapling, tmp_path):
    out = tmp_path / "tree.png"
    done = subprocess.run([sys.executable, tree_watch.__file__, "--repo", str(sapling), "--png", str(out)],
                          env=dict(os.environ, TREESPEAK_BROWSER="/nonexistent", PATH=""),
                          capture_output=True, text=True, timeout=60)
    assert done.returncode == 2
    lines = done.stderr.strip().splitlines()
    assert len(lines) == 1 and "TREESPEAK_BROWSER" in lines[0] and "PNG button" in lines[0]
    assert not out.exists()

DRIVER = '''
import asyncio, json, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER, REPO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

async def main():
    params = StdioServerParameters(command=sys.executable, args=[SERVER], env=dict(os.environ))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            args = dict(repo=REPO, width=320, height=200, scale=2)
            if OUT != "-": args["path"] = OUT
            print(json.dumps((await session.call_tool("tree_export", args)).content[0].text))

asyncio.run(main())
'''

def export(sapling, tmp_path, browser, out="-"):
    if not VENV.exists(): pytest.skip("no mcp venv: run plugin/server/mcp_launch.sh once to bootstrap it")
    driver = tmp_path / "export_driver.py"
    driver.write_text(DRIVER)
    done = subprocess.run([str(VENV), str(driver), str(SERVER), str(sapling), out],
                          env=dict(os.environ, TREESPEAK_BROWSER=browser), capture_output=True, text=True, timeout=180)
    assert done.returncode == 0, done.stderr
    return json.loads(json.loads(done.stdout.strip().splitlines()[-1]))

def test_tree_export_without_a_browser_says_so(sapling, tmp_path):
    got = export(sapling, tmp_path, "/nonexistent")
    assert set(got) == {"error", "hint"} and "TREESPEAK_BROWSER" in got["error"]

@needs_chromium
def test_tree_export_writes_under_the_state_dir_by_default(sapling, tmp_path, home):
    got = export(sapling, tmp_path, CHROMIUM)
    assert set(got) == {"path", "width", "height", "bytes"}, got
    assert got["path"].startswith(str(home / ".treespeak")) and got["path"].endswith("tree.png")
    assert [got["width"], got["height"]] == png_size(got["path"]) == [640, 400]
    assert got["bytes"] == os.path.getsize(got["path"])
    assert not (sapling / "tree.png").exists()

@needs_chromium
def test_tree_export_writes_where_it_is_told(sapling, tmp_path):
    out = tmp_path / "out" / "here.png"
    got = export(sapling, tmp_path, CHROMIUM, str(out))
    assert got["path"] == str(out) and png_size(out) == [640, 400]

FAKE_CHROME = '''#!%s
import sys
args = sys.argv[1:]
open(sys.argv[0] + ".calls", "a").write(" ".join(a for a in args if a == "--no-sandbox") + "|\\n")
if "--no-sandbox" not in args: sys.exit("No usable sandbox! [end of stack trace]")
open(next(a for a in args if a.startswith("--screenshot="))[len("--screenshot="):], "wb").write(b"png")
'''

@pytest.mark.skipif(sys.platform != "linux", reason="the retry is for Linux")
def test_a_browser_without_a_sandbox_is_tried_once_more_without_it(tmp_path, monkeypatch):
    monkeypatch.setattr(tree_watch.os, "geteuid", lambda: 1000)
    fake = tmp_path / "chrome"
    fake.write_text(FAKE_CHROME % sys.executable)
    fake.chmod(0o755)
    monkeypatch.setenv("TREESPEAK_BROWSER", str(fake))
    out = tmp_path / "tree.png"
    assert tree_watch.screenshot("http://127.0.0.1:9/", str(out)) is None
    assert out.read_bytes() == b"png"
    assert (tmp_path / "chrome.calls").read_text().splitlines() == ["|", "--no-sandbox|"]


def test_a_still_picture_forgets_when_the_files_were_touched():
    data = {"generated": 5, "files": [{"p": "a.py", "mt": 1796400000, "ln": 3}, {"p": "b.py", "mt": 0, "ln": 1}]}
    quiet = tree_watch.still(data)
    assert [f["mt"] for f in quiet["files"]] == [0, 0]
    assert quiet["generated"] == 5 and quiet["files"][0]["ln"] == 3
    assert data["files"][0]["mt"] == 1796400000
