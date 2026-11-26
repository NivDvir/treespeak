"""MCP tools that start, stop, inspect, read and export the Treespeak viewer."""
import json, logging, os, signal, socket, struct, subprocess, sys, time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from treespeak import Config, Tree, compact, launcher_path, propose, state_dir, under, write_launcher
import tree_watch
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

logging.basicConfig(level=logging.WARNING, stream=sys.stderr)
mcp = FastMCP("treespeak")
WATCH = str(Path(__file__).parent / "tree_watch.py")
TREES = {}

def resolve_repo(repo=None):
    """The repository root, or {"error": ...} so Claude reads a message instead of a traceback."""
    where = repo or os.getcwd()
    top = subprocess.run(["git", "-C", where, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if top.returncode:
        return {"error": "not a git repository: " + os.path.abspath(where)}
    return top.stdout.strip()

def config_stamp(repo):
    stamp = []
    for name in (".treespeak.json", ".growing-tree.json"):
        try:
            st = os.stat(os.path.join(repo, name))
            stamp.append((st.st_mtime_ns, st.st_size))
        except OSError:
            stamp.append(None)
    return tuple(stamp)

# the Tree was kept for the server's life, so an edited .treespeak.json, or one tree_init had
# just written, was ignored until Claude restarted the server (2026-11-26)
def tree_for(repo, since=None):
    """The cached Tree of a repository measured from since, or {"error": ...} when its configuration is refused."""
    stamp = config_stamp(repo)
    kept = TREES.get((repo, since))
    if kept is not None and kept[0] == stamp:
        return kept[1]
    try:
        tree = Tree(Config.load(repo, since=since))
    except SystemExit as refused:
        TREES.pop((repo, since), None)
        return {"error": str(refused)}
    TREES[(repo, since)] = (stamp, tree)
    return tree

def state_files(repo):
    where = state_dir(repo)
    return (os.path.join(where, "viewer.pid"), os.path.join(where, "viewer.port"),
            os.path.join(where, "viewer.log"))

def read_int(path):
    try:
        return int(open(path, encoding="utf-8").read().strip())
    except (OSError, ValueError):
        return None

def forget(*paths):
    for path in paths:
        try:
            os.remove(path)
        except OSError:
            pass

# on Windows os.kill(pid, 0) is TerminateProcess and would kill the viewer it checks (2026-10-18)
def alive(pid):
    if os.name == "nt":
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(0x100000, False, pid)
        if not handle:
            return False
        try:
            return kernel32.WaitForSingleObject(handle, 0) == 0x102
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False

def probe(port, timeout=2):
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/data" % port, timeout=timeout) as answer:
            return json.loads(answer.read().decode("utf-8") or "{}")
    except Exception:
        return None

def free_port(first=8770):
    for port in range(first, first + 40):
        with socket.socket() as probe_socket:
            try:
                probe_socket.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return first

def tail(path, lines=20):
    try:
        return open(path, encoding="utf-8", errors="replace").read().splitlines()[-lines:]
    except OSError:
        return []

def external_status(repo, cfg=None):
    """A viewer already serving the repo's configured port, started by hand or a launcher."""
    try:
        cfg = cfg or Config.load(repo)
    except SystemExit:
        return None
    data = probe(cfg.port, timeout=1)
    if data is None or data.get("name") != cfg.trunk:
        return None
    return {"running": True, "pid": None, "port": cfg.port, "url": "http://127.0.0.1:%d/" % cfg.port,
            "generated": data.get("generated"), "tracked": data.get("tracked"),
            "changed": data.get("changed"), "owner": "external"}

def status_of(repo):
    pidf, portf, _ = state_files(repo)
    pid, port = read_int(pidf), read_int(portf)
    data = probe(port) if pid and port and alive(pid) else None
    if data is not None:
        return {"running": True, "pid": pid, "port": port, "url": "http://127.0.0.1:%d/" % port,
                "generated": data.get("generated"), "tracked": data.get("tracked"),
                "changed": data.get("changed"), "owner": "plugin"}
    forget(pidf, portf)
    return external_status(repo) or {"running": False, "pid": None, "port": None, "url": None,
            "generated": None, "tracked": None, "changed": None, "owner": None}

@mcp.tool(annotations=ToolAnnotations(title="Start the tree viewer", readOnlyHint=False, destructiveHint=False, idempotentHint=True, openWorldHint=False))
def tree_start(repo: str | None = None, port: int | None = None, since: str | None = None) -> dict:
    """Start the live viewer for a repository and return its URL; since measures growth from branch, tag, ref:<rev> or a date."""
    repo = resolve_repo(repo)
    if isinstance(repo, dict):
        return repo
    try:
        cfg = Config.load(repo, since=since)
    except SystemExit as refused:
        return {"error": str(refused)}
    standing = status_of(repo)
    if standing["running"]:
        note = {"note": "a viewer already runs; stop it to change since"} if since else {}
        return dict(standing, repo=repo, started=False, **note)
    if not port:
        wanted = cfg.port
        port = wanted if free_port(wanted) == wanted else free_port(8770)
    pidf, portf, logf = state_files(repo)
    os.makedirs(os.path.dirname(pidf), exist_ok=True)
    with open(logf, "ab") as log:
        detach = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | 0x00000008} if os.name == "nt"
                  else {"start_new_session": True})
        child = subprocess.Popen([sys.executable, WATCH, "--repo", repo, "--port", str(port)]
                                 + (["--since", since] if since else []),
                                 stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, **detach)
    for path, value in ((pidf, child.pid), (portf, port)):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(str(value) + "\n")
    deadline = time.time() + 10
    while time.time() < deadline:
        if probe(port) is not None:
            return {"url": "http://127.0.0.1:%d/" % port, "pid": child.pid, "port": port,
                    "repo": repo, "started": True}
        if child.poll() is not None:
            break
        time.sleep(0.2)
    forget(pidf, portf)
    return {"error": "the viewer did not answer on port %d" % port, "log": tail(logf)}

@mcp.tool(annotations=ToolAnnotations(title="Viewer status", readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False))
def tree_status(repo: str | None = None) -> dict:
    """Report whether the viewer runs for a repository, and what it last drew."""
    repo = resolve_repo(repo)
    if isinstance(repo, dict):
        return repo
    return status_of(repo)

@mcp.tool(annotations=ToolAnnotations(title="Stop the tree viewer", readOnlyHint=False, destructiveHint=False, idempotentHint=True, openWorldHint=False))
def tree_stop(repo: str | None = None) -> dict:
    """Stop the viewer this plugin started for a repository."""
    repo = resolve_repo(repo)
    if isinstance(repo, dict):
        return repo
    pidf, portf, _ = state_files(repo)
    pid = read_int(pidf)
    if not pid or not alive(pid):
        forget(pidf, portf)
        external = external_status(repo)
        if external:
            return {"stopped": False,
                    "reason": "external viewer on port %d, not started by the plugin" % external["port"]}
        return {"stopped": False}
    os.kill(pid, signal.SIGTERM)
    deadline = time.time() + 3
    while time.time() < deadline and alive(pid):
        time.sleep(0.1)
    if alive(pid):
        os.kill(pid, getattr(signal, "SIGKILL", signal.SIGTERM))
        time.sleep(0.2)
    forget(pidf, portf)
    return {"stopped": True}

@mcp.tool(annotations=ToolAnnotations(title="Read repository facts", readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False))
def tree_snapshot(repo: str | None = None, facts: bool = True, files: bool = False, since: str | None = None,
                  path: str | None = None, limit: int = 20, depth: int = 2) -> dict:
    """Read architecture facts straight from git, without starting a viewer; compact by default: each list cut to limit, directories to depth levels, path narrows to one directory, counts holds the uncut lengths, limit=0 and depth=0 give everything."""
    repo = resolve_repo(repo)
    if isinstance(repo, dict):
        return repo
    tree = tree_for(repo, since)
    if isinstance(tree, dict):
        return tree
    snap = tree.snapshot()
    out = {"repo": repo}
    if facts:
        out["facts"] = compact(tree.facts(snap), path, limit, depth)
    if files:
        scope = (path or "").strip("/")
        out["files"] = [f for f in snap["files"] if under(f["p"], scope)]
    return out

@mcp.tool(annotations=ToolAnnotations(title="Propose a .treespeak.json", readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=False))
def tree_init(repo: str | None = None, write: bool = False) -> dict:
    """Propose a .treespeak.json for a repository, list its heavy directories, and give the launch.json recipe; writes the file only when asked and never overwrites one."""
    repo = resolve_repo(repo)
    if isinstance(repo, dict):
        return repo
    tree = tree_for(repo)
    if isinstance(tree, dict):
        return tree
    proposed = propose(tree, tree.snapshot())
    path = os.path.join(repo, ".treespeak.json")
    exists, current = os.path.exists(path), None
    if exists:
        try:
            with open(path, encoding="utf-8") as fh:
                current = json.load(fh)
        except (OSError, ValueError):
            pass
    written = False
    if write and not exists:
        with open(path, "x", encoding="utf-8") as fh:
            fh.write(json.dumps(proposed["proposal"], indent=1) + "\n")
        written = True
    port = proposed["proposal"]["port"]
    return {"repo": repo, "path": path, "exists": exists, "current": current,
            "proposal": proposed["proposal"], "heavy": proposed["heavy"], "launcher": launcher_path(),
            "launch": {"version": "0.0.1", "configurations": [
                {"name": "tree", "runtimeExecutable": launcher_path(),
                 "runtimeArgs": ["--repo", repo, "--port", str(port)], "port": port}]},
            "written": written}

@mcp.tool(annotations=ToolAnnotations(title="Export the tree as PNG", readOnlyHint=False, destructiveHint=True, idempotentHint=True, openWorldHint=False))
def tree_export(repo: str | None = None, path: str | None = None, width: int = 1600, height: int = 1000,
                scale: int = 2, theme: str | None = None, focus: str | None = None) -> dict:
    """Write the drawing to a PNG file through a headless Chrome on this machine; by default under the repo's state dir."""
    repo = resolve_repo(repo)
    if isinstance(repo, dict):
        return repo
    if not tree_watch.find_browser():
        return {"error": tree_watch.NO_BROWSER,
                "hint": "install Chrome or Chromium, or set TREESPEAK_BROWSER to its binary"}
    standing = status_of(repo)
    data = probe(standing["port"]) if standing["running"] else None
    if data is None:
        tree = tree_for(repo)
        if isinstance(tree, dict):
            return tree
        data = tree.snapshot()
    out = os.path.abspath(path or os.path.join(state_dir(repo), "tree.png"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    failed = tree_watch.export_png(data, out, width, height, scale, theme, focus)
    if failed:
        return {"error": failed, "hint": "the page's PNG button exports the same drawing from a browser"}
    with open(out, "rb") as fh:
        head = fh.read(24)
    w, h = struct.unpack(">II", head[16:24])
    return {"path": out, "width": w, "height": h, "bytes": os.path.getsize(out)}

if __name__ == "__main__":
    write_launcher()
    mcp.run()
