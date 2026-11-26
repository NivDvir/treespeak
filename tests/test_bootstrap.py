import os, shutil, subprocess, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LAUNCH = ROOT / "plugin" / "server" / "mcp_launch.sh"
SERVER = ROOT / "plugin" / "server"
try:
    import pwd
    REAL_HOME = Path(pwd.getpwuid(os.getuid()).pw_dir)
except ImportError:
    REAL_HOME = Path.home()
VENV = REAL_HOME / ".treespeak" / "venv" / "bin" / "python"

def bare_path(tmp_path, pythons):
    """A PATH with the few tools the launcher needs and the given fake pythons, each a shell script."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for tool in ("dirname", "mkdir", "date"):
        os.symlink(shutil.which(tool), bin_dir / tool)
    for name, body in pythons.items():
        (bin_dir / name).write_text("#!/bin/sh\n" + body + "\n")
        (bin_dir / name).chmod(0o755)
    return str(bin_dir)

@pytest.mark.skipif(os.name == "nt", reason="the fake pythons are shell scripts")
def test_a_python_older_than_3_10_builds_no_venv_and_says_why(tmp_path, home):
    path = bare_path(tmp_path, {"python3": "exit 1", "python": "exit 1"})
    done = subprocess.run([shutil.which("bash"), str(LAUNCH)], env={"PATH": path, "HOME": str(home)},
                          stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
    assert done.returncode == 1 and done.stdout == ""
    assert not (home / ".treespeak" / "venv").exists()
    log = (home / ".treespeak" / "bootstrap.log").read_text()
    assert "Python 3.10 or newer" in log and "mcp" in log

@pytest.mark.skipif(not VENV.exists(), reason="no mcp venv: run plugin/server/mcp_launch.sh once to bootstrap it")
def test_an_edited_config_reaches_the_next_snapshot(make_repo):
    repo = make_repo()
    repo.write("src/long.py", "x\n" * 50)
    repo.commit("planted", "2026-09-01 10:00")
    script = (
        "import json, sys\n"
        "sys.path.insert(0, %r)\n"
        "import tree_mcp\n"
        "repo = %r\n"
        "fat = lambda: [f['p'] for f in tree_mcp.tree_snapshot(repo=repo)['facts']['fat_files']]\n"
        "first = fat()\n"
        "open(repo + '/.treespeak.json', 'w').write(json.dumps({'warn_lines': 10}))\n"
        "print(json.dumps([first, fat()]))\n" % (str(SERVER), str(repo.path)))
    done = subprocess.run([str(VENV), "-c", script], capture_output=True, text=True, timeout=60, env=dict(os.environ))
    assert done.returncode == 0, done.stderr
    import json
    assert json.loads(done.stdout.strip().splitlines()[-1]) == [[], ["src/long.py"]]
