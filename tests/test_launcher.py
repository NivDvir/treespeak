import json, os, subprocess, sys

from treespeak import launcher_path, write_launcher

def test_the_launcher_runs_the_installed_viewer(home, make_repo):
    repo = make_repo()
    repo.write("src/a.py", "x\n" * 3)
    repo.write("src/b.py", "y\n")
    repo.commit("planted", "2026-09-01 10:00")
    path = write_launcher()
    assert path == launcher_path() == str(home / ".treespeak" / "bin" / "treespeak")
    assert os.access(path, os.X_OK)
    text = open(path, encoding="utf-8").read()
    assert sys.executable in text and "tree_watch.py" in text
    done = subprocess.run([path, "--repo", str(repo.path), "--facts"], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout)["summary"]["tracked"] == 2

def test_a_second_write_replaces_the_launcher(home):
    write_launcher()
    path = write_launcher(python="/opt/other/python")
    assert '"/opt/other/python"' in open(path, encoding="utf-8").read()
    assert not os.path.exists(path + ".tmp")
