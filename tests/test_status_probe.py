import http.server
import json
import os
import pwd
import subprocess
import sys
import threading
from pathlib import Path

import pytest

SERVER_DIR = Path(__file__).resolve().parents[1] / "plugin" / "server"
VENV = Path(pwd.getpwuid(os.getuid()).pw_dir) / ".the-growing-tree" / "venv" / "bin" / "python"
PORT = 8787

pytestmark = pytest.mark.skipif(
    not VENV.exists(), reason="no mcp venv: run plugin/server/mcp_launch.sh once to bootstrap it")

SCRIPT = '''
import json, sys
sys.path.insert(0, sys.argv[1])
from tree_mcp import external_status
print(json.dumps(external_status(sys.argv[2])))
'''

def fake_viewer(name, port=PORT):
    """A stdlib HTTP server standing in for tree_watch.py's /data route."""
    body = json.dumps({"name": name, "generated": "g", "tracked": 1, "changed": 0}).encode()
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
    httpd = http.server.HTTPServer(("127.0.0.1", port), Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd

def run_external_status(repo):
    done = subprocess.run([str(VENV), "-c", SCRIPT, str(SERVER_DIR), str(repo)],
                          capture_output=True, text=True, timeout=30)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout.strip())

def test_a_viewer_answering_with_the_configured_trunk_counts_as_external(make_repo):
    repo = make_repo("sapling")
    repo.write(".growing-tree.json", json.dumps({"port": PORT}))
    repo.commit("seed", "2026-09-01 10:00")
    httpd = fake_viewer("sapling")
    try:
        status = run_external_status(str(repo.path))
    finally:
        httpd.shutdown()
    assert status == {"running": True, "pid": None, "port": PORT, "url": "http://127.0.0.1:%d/" % PORT,
                       "generated": "g", "tracked": 1, "changed": 0, "owner": "external"}

def test_a_viewer_answering_with_a_different_name_is_not_this_repos(make_repo):
    repo = make_repo("sapling")
    repo.write(".growing-tree.json", json.dumps({"port": PORT}))
    repo.commit("seed", "2026-09-01 10:00")
    httpd = fake_viewer("some-other-repo")
    try:
        status = run_external_status(str(repo.path))
    finally:
        httpd.shutdown()
    assert status is None
