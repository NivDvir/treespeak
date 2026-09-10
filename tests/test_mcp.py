import json, os, pwd, subprocess, sys
from pathlib import Path

import pytest

SERVER = Path(__file__).resolve().parents[1] / "plugin" / "server" / "tree_mcp.py"
VENV = Path(pwd.getpwuid(os.getuid()).pw_dir) / ".the-growing-tree" / "venv" / "bin" / "python"
PORT = 8784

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
            out["snapshot"] = (await call("tree_snapshot", repo=REPO))["facts"]["summary"]
            out["stop"] = await call("tree_stop", repo=REPO)
            out["after"] = await call("tree_status", repo=REPO)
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

def test_the_server_offers_the_four_tools(run):
    assert run["tools"] == ["tree_snapshot", "tree_start", "tree_status", "tree_stop"]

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
