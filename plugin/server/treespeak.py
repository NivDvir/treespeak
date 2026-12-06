"""Configuration and the git snapshot behind the Treespeak viewer."""
import copy, fnmatch, hashlib, json, math, os, subprocess, sys, threading, time

KIND_KEYS = ("names", "suffixes", "segments", "prefixes")
DEFAULT_KINDS = {
    "generated": {"names": ["package-lock.json", "Package.resolved", "yarn.lock", "pnpm-lock.yaml",
                            "Cargo.lock", "poetry.lock", "uv.lock", "Gemfile.lock"],
                  "suffixes": [".lock", ".min.js", ".min.css", ".map"], "segments": ["dist", ".angular"], "prefixes": []},
    "vendored": {"names": [], "suffixes": [], "segments": ["vendor", "third_party"], "prefixes": []},
    "data": {"names": [], "suffixes": [".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".ico"],
             "segments": [], "prefixes": ["tests/fixtures/", "fixtures/"]},
}
DEFAULT_SKIP_SEGMENTS = ["node_modules", "dist", "build", ".build", ".angular", "target",
                         "venv", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache"]
FILE_KEYS = ("port", "start", "since", "trunk", "skip", "skip_segments", "keep", "kinds", "leaf_cap", "warn_lines", "max_read")

def count_lines(b):
    if not b or b"\x00" in b[:8192]: return 0
    n = b.count(b"\n"); return n if b.endswith(b"\n") else n + 1
def repo_id(repo):
    return os.path.basename(repo) + "-" + hashlib.sha1(os.path.realpath(repo).encode()).hexdigest()[:12]
# the project was the-growing-tree until 0.6.0; its state dir moves once, the venv inside with it,
# since bin/python finds the pyvenv.cfg beside itself (2026-10-16)
def state_root():
    home = os.path.expanduser("~")
    root, old = os.path.join(home, ".treespeak"), os.path.join(home, ".the-growing-tree")
    if os.path.isdir(old) and not os.path.exists(root):
        try: os.rename(old, root)
        except OSError: pass
    return root
def state_dir(repo):
    return os.path.join(state_root(), repo_id(repo))
def launcher_path():
    return os.path.join(state_root(), "bin", "treespeak.cmd" if os.name == "nt" else "treespeak")
def plugin_version():
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".claude-plugin", "plugin.json")
    try:
        with open(path, encoding="utf-8") as fh: return json.load(fh)["version"]
    except (OSError, ValueError, KeyError, TypeError): return "unknown"
def write_launcher(python=None, watch=None):
    """Write the shim that runs tree_watch.py of this installed copy; its path, or None if home is read-only."""
    python = python or sys.executable
    watch = watch or os.path.join(os.path.dirname(os.path.abspath(__file__)), "tree_watch.py")
    note = "written by Treespeak %s on each MCP server start; points at the installed plugin" % plugin_version()
    if os.name == "nt":
        text = '@echo off\r\nrem %s\r\n"%s" "%s" %%*\r\n' % (note, python, watch)
    else:
        text = '#!/bin/sh\n# %s\nexec "%s" "%s" "$@"\n' % (note, python, watch)
    path = launcher_path()
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".tmp", "w", encoding="utf-8", newline="") as fh: fh.write(text)
        if os.name != "nt": os.chmod(path + ".tmp", 0o755)
        os.replace(path + ".tmp", path)
    except OSError: return None
    return path
def remembered_start(repo):
    path = os.path.join(state_dir(repo), "start")
    try:
        kept = open(path, encoding="utf-8").read().strip()
        if kept: return kept
    except OSError: pass
    now = time.strftime("%Y-%m-%d %H:%M")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh: fh.write(now + "\n")
    return now

def since_date(value):
    """A since value that is a date, as the start it names; None when it is not a date."""
    for shape in ("%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try: return time.strftime("%Y-%m-%d %H:%M", time.strptime(value, shape))
        except (ValueError, TypeError): pass
    return None
def git_line(repo, args):
    done = subprocess.run(["git", "-c", "core.quotePath=false", "-C", repo] + args, capture_output=True, text=True)
    return "" if done.returncode else done.stdout.strip()
def commit_of(repo, rev):
    return "" if rev.startswith("-") else git_line(repo, ["rev-parse", "--verify", "--quiet", rev + "^{commit}"])
def default_branch(repo):
    """The default branch as (name, rev): origin's HEAD, else the first of the usual names that exists."""
    head = git_line(repo, ["symbolic-ref", "--short", "refs/remotes/origin/HEAD"])
    for rev in ([head] if head else []) + ["origin/main", "origin/master", "main", "master"]:
        if commit_of(repo, rev): return (rev[7:] if rev.startswith("origin/") else rev), rev
    return None, None
def resolve_since(repo, since):
    """The commit a since preset names now: mode, ref, the full sha (None when it falls back to the date), fallback."""
    date = lambda why: {"mode": "date", "ref": None, "sha": None, "fallback": why}
    if not since: return date(None)
    if since == "branch":
        name, rev = default_branch(repo)
        if not name: return date("no default branch found")
        sha = git_line(repo, ["merge-base", "HEAD", rev])
        if git_line(repo, ["symbolic-ref", "--short", "-q", "HEAD"]) == name:
            unpushed = rev != name and sha and sha == commit_of(repo, rev) and sha != commit_of(repo, "HEAD")
            if not unpushed: return date("HEAD is the default branch " + name)
            return {"mode": "branch", "ref": rev, "sha": sha, "fallback": None}
        if not sha: return date("no merge base with " + name)
        if sha == commit_of(repo, "HEAD"): return date("HEAD has no commit beyond " + name)
        return {"mode": "branch", "ref": name, "sha": sha, "fallback": None}
    if since == "tag":
        tag = git_line(repo, ["describe", "--tags", "--abbrev=0"])
        sha = commit_of(repo, "refs/tags/" + tag) if tag else ""
        if not sha: return date("no tag reachable from HEAD")
        return {"mode": "tag", "ref": tag, "sha": sha, "fallback": None}
    sha = commit_of(repo, since[4:])
    if not sha: raise SystemExit("since: unknown revision " + since[4:])
    return {"mode": "ref", "ref": since[4:], "sha": sha, "fallback": None}

class Config:
    def __init__(self, repo, start, port=8770, trunk=None, skip=None, skip_segments=None, keep=None,
                 kinds=None, leaf_cap=24, warn_lines=400, max_read=2 * 1024 * 1024, since=None):
        self.since = None
        if since:
            if since_date(since): start = since_date(since)
            elif since in ("branch", "tag") or (isinstance(since, str) and since.startswith("ref:") and since[4:]):
                self.since = since
            else: raise SystemExit("since: expected branch, tag, ref:<rev> or a date")
        self.repo, self.start, self.port = repo, start, port
        self.trunk = trunk or os.path.basename(repo)
        self.skip_prefixes = tuple(skip or ())
        self.skip_segments = list(DEFAULT_SKIP_SEGMENTS if skip_segments is None else skip_segments)
        self.keep = list(keep or [])
        self.kinds = {name: {k: list(rules[k]) for k in KIND_KEYS} for name, rules in DEFAULT_KINDS.items()}
        for name, rules in (kinds or {}).items():
            self.kinds[name] = {k: list(rules.get(k, [])) for k in KIND_KEYS}
        self.leaf_cap, self.warn_lines, self.max_read = leaf_cap, warn_lines, max_read
        self.start_epoch = int(time.mktime(time.strptime(start, "%Y-%m-%d %H:%M")))

    @classmethod
    def load(cls, repo, config_path=None, port=None, start=None, since=None):
        top = subprocess.run(["git", "-c", "core.quotePath=false", "-C", repo, "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True)
        if top.returncode: raise SystemExit("not a git repository: " + os.path.abspath(repo))
        repo = top.stdout.strip()
        path = config_path or os.path.join(repo, ".treespeak.json")
        # a repository configured before 0.6.0 keeps its .growing-tree.json (2026-10-16)
        if not config_path and not os.path.exists(path): path = os.path.join(repo, ".growing-tree.json")
        raw = {}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh: raw = json.load(fh)
        fields = {k: raw[k] for k in FILE_KEYS if k in raw}
        if port: fields["port"] = port
        if start: fields["start"] = start
        if since: fields["since"] = since
        elif start: fields.pop("since", None)
        if not fields.get("start"): fields["start"] = since_date(fields.get("since")) or remembered_start(repo)
        cfg = cls(repo, **fields)
        resolve_since(repo, cfg.since)
        return cfg

    def classify(self, path):
        segments, name = path.split("/")[:-1], path.rsplit("/", 1)[-1]
        for kind, rules in self.kinds.items():
            if (name in rules["names"] or name.endswith(tuple(rules["suffixes"]))
                    or any(s in segments for s in rules["segments"])
                    or path.startswith(tuple(rules["prefixes"]))):
                return kind
        return "authored"

    def kept(self, path):
        return any(fnmatch.fnmatch(path, pattern) for pattern in self.keep)

    def skip(self, path):
        if self.kept(path): return False
        return (path.startswith(".git/") or path.startswith(self.skip_prefixes)
                or any(s in path.split("/")[:-1] for s in self.skip_segments))

UNSET = object()

class Tree:
    def __init__(self, config):
        self.cfg = config
        self.ls_cache = {"mtime": UNSET, "files": set()}
        self.log_cache = {"head": None, "history": {}, "ch": {}}
        self.ln_cache = {}
        self.base, self.since, self.since_head = None, None, None
        # in a git worktree .git is a file naming the real git dir, so <repo>/.git/index does not
        # exist; the unread mtime matched the cache's None and the tree drew no file (2026-10-17)
        index = self.run(["rev-parse", "--git-path", "index"]).strip()
        self.index = os.path.join(self.cfg.repo, index or os.path.join(".git", "index"))

    def run(self, args):
        # ls-files, ls-tree, log --name-status and status --porcelain all quote a path holding a
        # non-ascii byte, and the quoted form matches no file on disk and no object (2026-09-12)
        return subprocess.run(["git", "-c", "core.quotePath=false"] + args, cwd=self.cfg.repo,
                              capture_output=True, text=True).stdout

    def refresh_tracked(self):
        try: mt = os.path.getmtime(self.index)
        except OSError: mt = None
        if mt is not None and mt == self.ls_cache["mtime"]: return self.ls_cache["files"]
        self.ls_cache["mtime"] = mt
        self.ls_cache["files"] = set(self.run(["ls-files"]).splitlines())
        return self.ls_cache["files"]

    def hist_letter(self, code):
        return code[0] if code[0] in "AMDR" else "M"

    def follow(self, head):
        """With a commit base, resolve it again when HEAD moved; a new base drops the baseline and the log."""
        if not self.cfg.since or (self.since is not None and head == self.since_head): return
        try: found = resolve_since(self.cfg.repo, self.cfg.since)
        except SystemExit:
            if self.since is not None: return
            raise
        self.since_head = head
        if found != self.since:
            self.since, self.base, self.log_cache["head"] = found, None, None

    def refresh_log(self):
        head = self.run(["rev-parse", "HEAD"]).strip()
        self.follow(head)
        if head == self.log_cache["head"]: return self.log_cache["history"], self.log_cache["ch"]
        span = self.since["sha"] + "..HEAD" if self.since and self.since["sha"] else "--since=" + self.cfg.start
        out = self.run(["log", span, "--name-status", "--format=@@%h|%ct|%s"])
        history, ch, ctime, subj = {}, {}, None, None
        for line in out.splitlines():
            if line.startswith("@@"):
                _, ctime_s, subj = line[2:].split("|", 2)
                ctime = int(ctime_s)
            elif "\t" in line and ctime is not None:
                path = line.split("\t")[-1]
                if path not in history: history[path] = (ctime, self.hist_letter(line.split("\t")[0]), subj)
                ch[path] = ch.get(path, 0) + 1
        self.log_cache["head"], self.log_cache["history"], self.log_cache["ch"] = head, history, ch
        return history, ch

    def wt_letter(self, code):
        return "U" if code == "??" else "D" if "D" in code else "R" if "R" in code else ("A" if "A" in code else "M")

    def file_stat(self, path):
        try:
            st = os.stat(os.path.join(self.cfg.repo, path)); return int(st.st_mtime), st.st_size
        except OSError: return 0, 0

    def line_count(self, path, mt, size):
        hit = self.ln_cache.get(path)
        if hit and hit[0] == mt and hit[1] == size: return hit[2]
        try:
            with open(os.path.join(self.cfg.repo, path), "rb") as fh: data = fh.read(self.cfg.max_read)
        except OSError: data = b""
        n = count_lines(data); self.ln_cache[path] = (mt, size, n); return n

    def read_blobs(self, sha, paths):
        """One `git cat-file --batch`: a record is `<oid> blob <size>\\n<bytes>\\n`, or `<name> missing`."""
        blobs = {}
        if not paths: return blobs
        proc = subprocess.Popen(["git", "cat-file", "--batch"], cwd=self.cfg.repo,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        feed = threading.Thread(target=self._feed, args=(proc, sha, paths), daemon=True)
        feed.start()
        try:
            for path in paths:
                header = proc.stdout.readline().split()
                # a missing record is `<key> missing`, and a key holding a space slips a length guard
                if len(header) < 3 or header[-1] in (b"missing", b"ambiguous"): continue
                blobs[path] = proc.stdout.read(int(header[2]))
                proc.stdout.read(1)
        finally:
            proc.stdout.close(); feed.join(); proc.wait()
        return blobs

    def _feed(self, proc, sha, paths):
        try:
            for path in paths: proc.stdin.write((sha + ":" + path + "\n").encode())
            proc.stdin.close()
        except (BrokenPipeError, ValueError): pass

    def baseline(self):
        if self.cfg.since: self.follow(self.run(["rev-parse", "HEAD"]).strip())
        if self.base is not None: return self.base
        if self.since is None: self.since = resolve_since(self.cfg.repo, None)
        pinned = self.since["sha"]
        sha = pinned or self.run(["rev-list", "-1", "--before=" + self.cfg.start, "HEAD"]).strip()
        epoch = int(self.run(["log", "-1", "--format=%ct", sha]).strip() or 0) if pinned else self.cfg.start_epoch
        paths = [p for p in self.run(["ls-tree", "-r", "--name-only", sha]).splitlines()
                 if not self.cfg.skip(p)] if sha else []
        blobs = self.read_blobs(sha, paths)
        ln0 = {p: count_lines(blobs.get(p, b"")[:self.cfg.max_read]) for p in paths}
        self.base = {"sha": sha, "start_tracked": len(paths), "ln0": ln0, "paths": set(paths), "epoch": epoch,
                     "short": self.run(["rev-parse", "--short", sha]).strip() if sha else None}
        return self.base

    def file_entry(self, path, letter, when, subj, ch):
        mt, sz = (0, 0) if letter == "D" else self.file_stat(path)
        ln = 0 if letter == "D" else self.line_count(path, mt, sz)
        entry = {"p": path, "s": letter, "t": when, "n": 1, "m": subj, "mt": mt, "ln": ln,
                 "ln0": self.base["ln0"].get(path, 0), "ch": ch, "kind": self.cfg.classify(path)}
        if letter != "D" and path not in self.base["paths"]: entry["nw"] = 1
        return entry

    def snapshot(self):
        history, ch_map = self.refresh_log()
        base = self.baseline()
        tracked, wt = self.refresh_tracked(), {}
        for line in self.run(["status", "--porcelain", "--untracked-files=all"]).splitlines():
            if not line: continue
            code, rest = line[:2], line[3:]
            wt[rest.split(" -> ", 1)[-1].strip().strip('"')] = self.wt_letter(code)
        now, files, seen = int(time.time()), [], set()
        for path, letter in wt.items():
            if self.cfg.skip(path): continue
            h = history.get(path)
            files.append(self.file_entry(path, letter, h[0] if h else now, h[2] if h else "", ch_map.get(path, 0)))
            seen.add(path)
        for path in tracked:
            if path in seen or self.cfg.skip(path): continue
            h = history.get(path)
            letter = h[1] if h else "F"
            files.append(self.file_entry(path, letter, h[0] if h else 0, h[2] if h else "", ch_map.get(path, 0)))
            seen.add(path)
        for path, h in history.items():
            if path in seen or path in tracked or self.cfg.skip(path) or h[1] != "D": continue
            files.append(self.file_entry(path, "D", h[0], h[2], ch_map.get(path, 0)))
            seen.add(path)
        changed = sum(1 for f in files if f["s"] != "F")
        return {"generated": now, "start": base["epoch"], "tracked": len(tracked),
                "start_tracked": base["start_tracked"], "changed": changed, "files": files,
                "name": self.cfg.trunk, "cfg": {"leaf_cap": self.cfg.leaf_cap, "warn_lines": self.cfg.warn_lines}}

    def snap_hash(self, data):
        key = sorted((f["p"], f["s"], f["t"], f["mt"], f["ln"]) for f in data["files"])
        return hashlib.sha1(repr(key).encode()).hexdigest()

    def dir_rows(self, files):
        rows = {}
        for f in files:
            parts = f["p"].split("/")[:-1]
            ln, ln0 = (f["ln"], f["ln0"]) if f["kind"] == "authored" else (0, 0)
            for i in range(len(parts)):
                path = "/".join(parts[:i + 1])
                row = rows.setdefault(path, {"p": path, "files": 0, "direct_files": 0,
                                             "authored_lines": 0, "ln0": 0, "delta": 0, "child_dirs": 0})
                row["files"] += 1
                row["authored_lines"] += ln
                row["ln0"] += ln0
                if i == len(parts) - 1: row["direct_files"] += 1
        for path, row in rows.items():
            row["delta"] = row["authored_lines"] - row["ln0"]
            parent = rows.get(path.rsplit("/", 1)[0]) if "/" in path else None
            if parent: parent["child_dirs"] += 1
        return sorted(rows.values(), key=lambda r: r["p"])

    def facts(self, snap):
        authored = [f for f in snap["files"] if f["kind"] == "authored"]
        grown = sorted((f for f in authored if f["ln"] > f["ln0"] > 0), key=lambda f: f["ln"] - f["ln0"], reverse=True)
        churned = sorted((f for f in authored if f["ch"] >= 2), key=lambda f: (-f["ch"] * f["ln"], f["p"]))
        hot_cut = min(len(churned), max(3, math.ceil(len(churned) * 0.05)))
        rows = self.dir_rows(snap["files"])
        by_lines = sorted(rows, key=lambda r: (-r["authored_lines"], r["p"]))
        fattest = {r["p"] for r in by_lines[:max(1, math.ceil(len(rows) * 0.05))]}
        entry = lambda f: {"p": f["p"], "ln": f["ln"], "ln0": f["ln0"], "delta": f["ln"] - f["ln0"]}
        base = self.baseline()
        return {
            "summary": {"tracked": snap["tracked"], "start_tracked": snap["start_tracked"], "changed": snap["changed"],
                        "start": snap["start"], "generated": snap["generated"],
                        "authored_lines": sum(f["ln"] for f in authored),
                        "authored_lines_at_start": sum(f["ln0"] for f in authored),
                        "since": {"mode": self.since["mode"], "ref": self.since["ref"], "sha": base["short"],
                                  "fallback": self.since["fallback"]}},
            "fat_files": [entry(f) for f in sorted(authored, key=lambda f: f["ln"], reverse=True) if f["ln"] > self.cfg.warn_lines],
            "directories": rows,
            "thin_dirs": [r for r in rows if r["direct_files"] <= 2 and r["child_dirs"] == 1],
            "fat_dirs": [r for r in by_lines if r["direct_files"] > self.cfg.leaf_cap or r["p"] in fattest],
            "hotspots": [{"p": f["p"], "ch": f["ch"], "ln": f["ln"]} for f in churned[:hot_cut]],
            "grown_since_start": [entry(f) for f in grown],
            "new_since_start": [entry(f) for f in authored if f.get("nw") and f["s"] != "D"],
        }

FACT_LISTS = ("fat_files", "directories", "thin_dirs", "fat_dirs", "hotspots", "grown_since_start", "new_since_start")
def under(path, scope):
    return not scope or path == scope or path.startswith(scope + "/")
def compact(facts, path=None, limit=20, depth=2):
    """The facts narrowed to a directory and cut: each list to limit entries, directories to depth levels; 0 is no cut."""
    scope = (path or "").strip("/")
    floor = scope.count("/") + 1 if scope else 0
    out = {"summary": dict(copy.deepcopy(facts["summary"]), scope=scope or None)}
    counts = {}
    for name in FACT_LISTS:
        rows = [dict(r) for r in facts[name] if under(r["p"], scope)]
        if name == "directories":
            if depth: rows = [r for r in rows if r["p"].count("/") + 1 - floor <= depth]
            rows.sort(key=lambda r: (-r["authored_lines"], r["p"]))
        if name == "new_since_start": rows.sort(key=lambda r: (-r["ln"], r["p"]))
        counts[name] = len(rows)
        out[name] = rows[:limit] if limit else rows
    out["counts"] = counts
    return out

def propose(tree, snap):
    """A .treespeak.json for the repository, skipping the shallowest directories that are mostly not authored."""
    rows = {}
    for f in snap["files"]:
        if f["s"] == "D": continue
        parts = f["p"].split("/")[:-1]
        for i in range(len(parts)):
            row = rows.setdefault("/".join(parts[:i + 1]), {"files": 0, "authored": 0, "kinds": {}})
            row["files"] += 1
            row["kinds"][f["kind"]] = row["kinds"].get(f["kind"], 0) + 1
            if f["kind"] == "authored": row["authored"] += 1
    heavy = {p for p, r in rows.items() if r["files"] >= 20 and r["authored"] < 0.2 * r["files"]}
    shallowest = [p for p in heavy if not any(p.startswith(q + "/") for q in heavy)]
    out = []
    for p in sorted(shallowest, key=lambda p: (-rows[p]["files"], p)):
        others = {k: n for k, n in rows[p]["kinds"].items() if k != "authored"}
        out.append({"p": p, "files": rows[p]["files"], "authored": rows[p]["authored"],
                    "kind": max(sorted(others), key=lambda k: others[k])})
    proposal = {"trunk": tree.cfg.trunk, "port": tree.cfg.port}
    if out: proposal["skip"] = [h["p"] + "/" for h in out]
    return {"proposal": proposal, "heavy": out}
