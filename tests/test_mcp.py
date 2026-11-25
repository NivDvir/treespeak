import json, os, subprocess, sys, time
import urllib.request
from pathlib import Path

import pytest

SERVER = Path(__file__).resolve().parents[1] / "plugin" / "server" / "tree_mcp.py"
WATCH = Path(__file__).resolve().parents[1] / "plugin" / "server" / "tree_watch.py"
try:
    import pwd
    REAL_HOME = Path(pwd.getpwuid(os.getuid()).pw_dir)
except ImportError:
    REAL_HOME = Path.home()
VENV = REAL_HOME / ".treespeak" / "venv" / "bin" / "python"
PORT = 8784
EXTERNAL_PORT = 8786

pytestmark = pytest.mark.skipif(
    not VENV.exists(), reason="no mcp venv: run plugin/server/mcp_launch.sh once to bootstrap it")

DRIVER = '''
import asyncio, json, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER, REPO, PORT = sys.argv[1], sys.argv[2], int(sys.argv[3])

async def main():
    params = StdioServerParameters(command=sys.executable, args=[SERVER], env=dict(os.environ))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            out = {"tools": sorted(t.name for t in (await session.list_tools()).tools)}
            async def call(name, **args):
                return json.loads((await session.call_tool(name, args)).content[0].text)
            out["before"] = await call("tree_status", repo=REPO)
            out["start"] = await call("tree_start", repo=REPO, port=PORT)
            out["running"] = await call("tree_status", repo=REPO)
            whole = await call("tree_snapshot", repo=REPO)
            out["snapshot"], out["counts"] = whole["facts"]["summary"], whole["facts"].get("counts")
            out["narrow"] = await call("tree_snapshot", repo=REPO, path="src/", files=True, limit=0, depth=0)
            out["refused"] = [await call("tree_snapshot", repo=REPO, since="ref:nope"),
                              await call("tree_snapshot", repo=REPO, since="someday"),
                              await call("tree_start", repo=REPO, since="ref:nope")]
            out["again"] = [await call("tree_start", repo=REPO, since="ref:HEAD"), await call("tree_start", repo=REPO)]
            out["since"] = (await call("tree_snapshot", repo=REPO, since="ref:HEAD"))["facts"]["summary"]["since"]
            out["stop"] = await call("tree_stop", repo=REPO)
            out["after"] = await call("tree_status", repo=REPO)
            out["init"] = [await call("tree_init", repo=REPO), await call("tree_init", repo=REPO, write=True),
                           await call("tree_init", repo=REPO)]
            print(json.dumps(out))

asyncio.run(main())
'''

@pytest.fixture
def run(make_repo, tmp_path):
    repo = make_repo("sapling")
    repo.write("src/app.py", "line\n" * 12)
    repo.commit("planted", "2026-09-01 10:00")
    driver = tmp_path / "driver.py"
    driver.write_text(DRIVER)
    done = subprocess.run([str(VENV), str(driver), str(SERVER), str(repo.path.resolve()), str(PORT)],
                          capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout.strip().splitlines()[-1])

def test_the_server_offers_the_six_tools(run):
    assert run["tools"] == ["tree_export", "tree_init", "tree_snapshot", "tree_start", "tree_status", "tree_stop"]

def test_the_viewer_starts_and_stops(run):
    assert run["before"]["running"] is False
    assert run["start"]["started"] is True
    assert run["start"]["url"] == "http://127.0.0.1:%d/" % PORT
    assert run["running"]["running"] is True and run["running"]["pid"] == run["start"]["pid"]
    assert run["stop"]["stopped"] is True
    assert run["after"]["running"] is False

def test_the_snapshot_agrees_with_the_running_viewer(run):
    assert run["snapshot"]["tracked"] == run["running"]["tracked"] == 1
    assert run["snapshot"]["authored_lines"] == 12

def test_the_snapshot_is_compact_and_says_what_it_cut(run):
    assert run["counts"] == {"fat_files": 0, "directories": 1, "thin_dirs": 0, "fat_dirs": 1, "hotspots": 0,
                             "grown_since_start": 0, "new_since_start": 0}
    assert run["snapshot"]["scope"] is None and run["snapshot"]["since"]["mode"] == "date"
    assert run["narrow"]["facts"]["summary"]["scope"] == "src"
    assert [f["p"] for f in run["narrow"]["files"]] == ["src/app.py"]

def test_a_refused_since_is_an_error_not_a_traceback(run):
    unknown, odd, start = run["refused"]
    assert unknown == {"error": "since: unknown revision nope"} == start
    assert odd == {"error": "since: expected branch, tag, ref:<rev> or a date"}
    assert run["since"]["mode"] == "ref" and run["since"]["ref"] == "HEAD"

def test_a_standing_viewer_says_it_keeps_its_since(run):
    with_since, without = run["again"]
    assert with_since["started"] is False and with_since["note"] == "a viewer already runs; stop it to change since"
    assert without["started"] is False and "note" not in without

def test_init_writes_once_and_never_overwrites(run, home):
    first, second, third = run["init"]
    assert first["exists"] is False and first["written"] is False and first["current"] is None
    assert second["written"] is True
    assert third["written"] is False and third["exists"] is True
    assert json.loads(Path(third["path"]).read_text()) == third["current"] == first["proposal"]
    recipe = third["launch"]["configurations"][0]
    assert recipe["runtimeExecutable"].endswith("/.treespeak/bin/treespeak")
    assert recipe["runtimeArgs"] == ["--repo", third["repo"], "--port", str(recipe["port"])]
    assert Path(recipe["runtimeExecutable"]).is_file()
    assert recipe["runtimeExecutable"] == str(home / ".treespeak" / "bin" / "treespeak")

EXTERNAL_DRIVER = '''
import asyncio, json, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER, REPO = sys.argv[1], sys.argv[2]

async def main():
    params = StdioServerParameters(command=sys.executable, args=[SERVER], env=dict(os.environ))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            async def call(name, **args):
                return json.loads((await session.call_tool(name, args)).content[0].text)
            out = {"status": await call("tree_status", repo=REPO)}
            out["start"] = await call("tree_start", repo=REPO)
            out["stop"] = await call("tree_stop", repo=REPO)
            print(json.dumps(out))

asyncio.run(main())
'''

@pytest.fixture
def external(make_repo, tmp_path):
    repo = make_repo("sapling-ext")
    repo.write("src/app.py", "line\n" * 5)
    repo.write(".treespeak.json", json.dumps({"port": EXTERNAL_PORT}))
    repo.commit("planted", "2026-09-01 10:00")
    viewer = subprocess.Popen([sys.executable, str(WATCH), "--repo", str(repo.path.resolve()),
                               "--port", str(EXTERNAL_PORT)],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = time.time() + 10
        while time.time() < deadline:
            try:
                urllib.request.urlopen("http://127.0.0.1:%d/data" % EXTERNAL_PORT, timeout=1)
                break
            except Exception:
                time.sleep(0.2)
        else:
            pytest.fail("hand-started viewer never answered on port %d" % EXTERNAL_PORT)
        driver = tmp_path / "external_driver.py"
        driver.write_text(EXTERNAL_DRIVER)
        done = subprocess.run([str(VENV), str(driver), str(SERVER), str(repo.path.resolve())],
                              capture_output=True, text=True, timeout=60)
        assert done.returncode == 0, done.stderr
        return json.loads(done.stdout.strip().splitlines()[-1])
    finally:
        viewer.terminate()
        try:
            viewer.wait(timeout=5)
        except subprocess.TimeoutExpired:
            viewer.kill()
            viewer.wait(timeout=5)

def test_a_hand_started_viewer_is_seen_but_left_alone(external):
    url = "http://127.0.0.1:%d/" % EXTERNAL_PORT
    assert external["status"] == {"running": True, "pid": None, "port": EXTERNAL_PORT, "url": url,
                                   "generated": external["status"]["generated"], "tracked": 2,
                                   "changed": 0, "owner": "external"}
    assert external["start"]["started"] is False
    assert external["start"]["url"] == url
    assert external["start"]["owner"] == "external"
    assert external["stop"] == {"stopped": False,
                                 "reason": "external viewer on port %d, not started by the plugin" % EXTERNAL_PORT}
