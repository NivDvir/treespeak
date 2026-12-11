"""Draw the repository as a Treespeak tree in a GitHub Actions job, publish the images and comment on the pull request."""
import base64, json, os, pathlib, struct, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request, zlib

HERE = pathlib.Path(__file__).resolve().parent
WATCH = HERE.parent / "plugin" / "server" / "tree_watch.py"
MARKER = "<!-- treespeak-action -->"


def env(name, default=""):
    return os.environ.get(name, default).strip()


def log(msg):
    print("treespeak: " + msg, flush=True)


def git(*args, cwd=None, check=True):
    done = subprocess.run(["git"] + list(args), cwd=cwd, capture_output=True, text=True)
    if check and done.returncode:
        raise SystemExit("git %s failed: %s" % (args[0], (done.stderr or done.stdout).strip()))
    return done.stdout.strip()


def read_png(path):
    """Width, height and rows of an 8-bit RGBA, non-interlaced PNG, the kind Chrome writes."""
    data = pathlib.Path(path).read_bytes()
    pos, idat, head = 8, b"", None
    while pos < len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + size]
        if kind == b"IHDR": head = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT": idat += body
        pos += 12 + size
    width, height, depth, colour, _, _, interlace = head
    if (depth, colour, interlace) != (8, 6, 0): return None
    raw, stride, rows, prev = zlib.decompress(idat), width * 4, [], bytearray(width * 4)
    for y in range(height):
        start = y * (stride + 1)
        kind, line = raw[start], bytearray(raw[start + 1:start + 1 + stride])
        for i in range(stride):
            a = line[i - 4] if i >= 4 else 0
            b = prev[i]
            c = prev[i - 4] if i >= 4 else 0
            if kind == 1: line[i] = (line[i] + a) & 255
            elif kind == 2: line[i] = (line[i] + b) & 255
            elif kind == 3: line[i] = (line[i] + ((a + b) >> 1)) & 255
            elif kind == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    return width, height, rows


def write_png(path, width, height, rows):
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    pathlib.Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
                                   + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def trim(path, pad):
    """Cut the transparent margin of the PNG at path down to pad pixels on every side."""
    png = read_png(path)
    if not png: return
    width, height, rows = png
    ys = [y for y, r in enumerate(rows) if any(r[3::4])]
    if not ys: return
    xs = [x for x in range(width) if any(rows[y][x * 4 + 3] for y in ys)]
    left, right, top, bottom = xs[0] - pad, xs[-1] + 1 + pad, ys[0] - pad, ys[-1] + 1 + pad
    out_w, blank = right - left, bytearray(4)
    out = []
    for y in range(top, bottom):
        row = bytearray()
        for x in range(left, right):
            row += rows[y][x * 4:x * 4 + 4] if 0 <= y < height and 0 <= x < width else blank
        out.append(row)
    write_png(path, out_w, bottom - top, out)


def configured_since(repo):
    path = pathlib.Path(repo) / ".treespeak.json"
    try: raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError): return False
    return bool(raw.get("since") or raw.get("start"))


def choose_since(repo, event, asked):
    if asked == "config": return None
    if asked: return asked
    if configured_since(repo): return None
    return "branch" if event.startswith("pull_request") else "tag"


def render(repo, since, out_dir, width, height, scale, pad):
    paths = {}
    for theme in ("light", "dark"):
        out = os.path.join(out_dir, "treespeak-%s.png" % theme)
        cmd = [sys.executable, str(WATCH), "--repo", repo, "--png", out, "--theme", theme,
               "--width", width, "--height", height, "--scale", scale]
        if since: cmd += ["--since", since]
        done = subprocess.run(cmd, capture_output=True, text=True)
        if done.returncode or not os.path.isfile(out):
            raise SystemExit("the drawing failed: " + (done.stderr or done.stdout).strip())
        if pad >= 0: trim(out, int(pad * float(scale)))
        paths[theme] = out
    return paths


def facts(repo, since):
    cmd = [sys.executable, str(WATCH), "--repo", repo, "--facts"] + (["--since", since] if since else [])
    done = subprocess.run(cmd, capture_output=True, text=True)
    try: return json.loads(done.stdout)
    except ValueError: return {}


def api(method, url, token, body=None):
    req = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "treespeak-action"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        text = resp.read().decode()
        return json.loads(text) if text else None


def publish(paths, folder, repository, branch, token, api_url, stamped):
    """Commit the images to folder on branch through the Git database API, replacing what was there; the commit and the files' paths."""
    base = "%s/repos/%s" % (api_url, repository)
    stamp = time.strftime("-%Y%m%d%H%M%S") if stamped else ""
    names = {theme: "%s/%s%s.png" % (folder, theme, stamp) for theme in paths}
    blobs = {}
    for theme, src in paths.items():
        content = base64.b64encode(pathlib.Path(src).read_bytes()).decode()
        blobs[theme] = api("POST", base + "/git/blobs", token, {"content": content, "encoding": "base64"})["sha"]
    entries = [{"path": names[theme], "mode": "100644", "type": "blob", "sha": blobs[theme]} for theme in paths]
    message = "%s: draw the tree" % folder
    ref_url = base + "/git/ref/heads/" + urllib.parse.quote(branch, safe="/")
    for attempt in range(5):
        try:
            head = api("GET", ref_url, token)["object"]["sha"]
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            head = None
        if head:
            tree_sha = api("GET", "%s/git/commits/%s" % (base, head), token)["tree"]["sha"]
            old = api("GET", "%s/git/trees/%s?recursive=1" % (base, tree_sha), token)["tree"]
            drops = [{"path": o["path"], "mode": "100644", "type": "blob", "sha": None} for o in old
                     if o["type"] == "blob" and o["path"].startswith(folder + "/") and o["path"] not in names.values()]
            tree = api("POST", base + "/git/trees", token, {"base_tree": tree_sha, "tree": entries + drops})["sha"]
            parents = [head]
        else:
            readme = "Images drawn by the Treespeak action. Nothing here is code; the branch can be deleted at any time.\n"
            readme_sha = api("POST", base + "/git/blobs", token, {"content": readme, "encoding": "utf-8"})["sha"]
            first = {"path": "README.md", "mode": "100644", "type": "blob", "sha": readme_sha}
            tree = api("POST", base + "/git/trees", token, {"tree": [first] + entries})["sha"]
            parents = []
        # no author or committer: GitHub signs the commit only when both are left out (2026-12-11)
        commit = api("POST", base + "/git/commits", token, {"message": message, "tree": tree, "parents": parents})["sha"]
        try:
            if head: api("PATCH", base + "/git/refs/heads/" + urllib.parse.quote(branch, safe="/"), token,
                         {"sha": commit, "force": False})
            else: api("POST", base + "/git/refs", token, {"ref": "refs/heads/" + branch, "sha": commit})
            return commit, names
        except urllib.error.HTTPError as e:
            if e.code not in (409, 422): raise
            log("update of %s refused (HTTP %d), retrying" % (branch, e.code))
        time.sleep(2 + 3 * attempt)
    raise SystemExit("could not push the images to the %s branch" % branch)


def image_urls(server, repository, ref, names):
    return {t: "%s/%s/blob/%s/%s?raw=true" % (server, repository, ref, n) for t, n in names.items()}


def comment_body(urls, since_note, stats, run_url, shape=""):
    lines = [MARKER, "### Treespeak", "",
             '<img alt="The repository drawn as a tree" src="%s#gh-light-mode-only">' % urls["light"],
             '<img alt="The repository drawn as a tree" src="%s#gh-dark-mode-only">' % urls["dark"], ""]
    if stats: lines.append(stats)
    if shape: lines += ["", shape, ""]
    lines.append("Directories are branches and files are leaves sized by their lines; the base of each leaf is its "
                 "technology's icon. A calyx and an outline give a leaf's git state: green added, orange modified, "
                 "blue moved; a deleted file is a dashed red skeleton, and untouched leaves are matte. Sap lines in "
                 "the wood lead from the trunk to what changed. " + since_note)
    lines += ["", "<sub>Drawn by [Treespeak](https://github.com/NivDvir/treespeak) in [this run](%s).</sub>" % run_url]
    return "\n".join(lines)


def stats_line(fx):
    sm = fx.get("summary") or {}
    if not isinstance(sm.get("tracked"), int): return ""
    parts = ["%s files" % format(sm["tracked"], ",")]
    if isinstance(sm.get("authored_lines"), int):
        grown = sm["authored_lines"] - sm.get("authored_lines_at_start", sm["authored_lines"])
        parts.append("%s written lines (%+d)" % (format(sm["authored_lines"], ","), grown))
    if isinstance(sm.get("changed"), int): parts.append("%d changed" % sm["changed"])
    return "**" + " · ".join(parts) + "**"


def rows(fx, name):
    got = fx.get(name)
    return [r for r in got if isinstance(r, dict) and r.get("p")] if isinstance(got, list) else []


def shape_lines(fx, top=3):
    out = []
    fat = rows(fx, "fat_files")
    if fat:
        named = ", ".join("`%s` (%s lines)" % (r["p"], format(r.get("ln", 0), ",")) for r in fat[:top])
        out.append("- %d file%s over the warn line: %s" % (len(fat), "" if len(fat) == 1 else "s", named))
    touched = {r["p"] for r in rows(fx, "grown_since_start") + rows(fx, "new_since_start")}
    hot = [r for r in rows(fx, "hotspots") if r["p"] in touched]
    if hot:
        out.append("- Hotspots this change grew: " + ", ".join("`%s`" % r["p"] for r in hot[:top]))
    fat_dirs = rows(fx, "fat_dirs")
    if fat_dirs:
        out.append("- Fat directories: " + ", ".join(
            "`%s/`" % r["p"] + (" (%s files)" % format(r["files"], ",") if isinstance(r.get("files"), int) else "")
            for r in fat_dirs[:top]))
    return "\n".join(out)


def upsert_comment(api_url, repository, number, token, body):
    base = "%s/repos/%s/issues" % (api_url, repository)
    page = 1
    while True:
        found = api("GET", "%s/%s/comments?per_page=100&page=%d" % (base, number, page), token) or []
        for c in found:
            if MARKER in (c.get("body") or ""):
                api("PATCH", "%s/comments/%d" % (base, c["id"]), token, {"body": body})
                return c["html_url"]
        if len(found) < 100: break
        page += 1
    return api("POST", "%s/%s/comments" % (base, number), token, {"body": body})["html_url"]


def set_output(name, value):
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as fh: fh.write("%s=%s\n" % (name, value))


def summary(text):
    out = os.environ.get("GITHUB_STEP_SUMMARY")
    if out:
        with open(out, "a", encoding="utf-8") as fh: fh.write(text + "\n")


def main():
    repo = env("TS_REPO", ".")
    event_name = env("GITHUB_EVENT_NAME")
    event = {}
    if env("GITHUB_EVENT_PATH") and os.path.isfile(env("GITHUB_EVENT_PATH")):
        event = json.loads(pathlib.Path(env("GITHUB_EVENT_PATH")).read_text(encoding="utf-8"))
    repository, token = env("GITHUB_REPOSITORY"), env("TS_TOKEN")
    server, api_url = env("GITHUB_SERVER_URL", "https://github.com"), env("GITHUB_API_URL", "https://api.github.com")
    run_url = "%s/%s/actions/runs/%s" % (server, repository, env("GITHUB_RUN_ID"))
    pr = event.get("pull_request") or {}
    mode = env("TS_MODE", "auto")
    if mode == "auto": mode = "comment" if pr else "publish" if event_name == "push" else "none"

    if git("rev-parse", "--is-shallow-repository", cwd=repo, check=False) == "true":
        log("the checkout is shallow, so growth has no history to measure; use actions/checkout with fetch-depth: 0")
    since = choose_since(repo, event_name, env("TS_SINCE"))
    out_dir = env("TS_OUT") or tempfile.mkdtemp(prefix="treespeak-")
    os.makedirs(out_dir, exist_ok=True)
    paths = render(repo, since, out_dir, env("TS_WIDTH", "1600"), env("TS_HEIGHT", "1000"), env("TS_SCALE", "2"),
                   int(env("TS_PAD", "40")))
    log("drew %s" % ", ".join(paths.values()))
    set_output("light", paths["light"])
    set_output("dark", paths["dark"])
    fx = facts(repo, since)
    note = {None: "Growth is measured as the repository's `.treespeak.json` sets it.",
            "branch": "Growth is measured from where this branch left the default branch.",
            "tag": "Growth is measured from the latest tag."}.get(since, "Growth is measured from `%s`." % since)

    if mode == "none": return
    if pr and (pr.get("head", {}).get("repo") or {}).get("full_name") not in (None, repository):
        log("a pull request from a fork gets a read-only token, so the images are left as the run's artifact")
        summary("Treespeak drew the tree; a pull request from a fork cannot be commented on, so the images are "
                "in this run's artifacts.")
        return
    if not token: raise SystemExit("no token: pass github-token, or leave it at its default")
    branch = env("TS_BRANCH", "treespeak-images")
    folder = "pr-%d" % pr["number"] if mode == "comment" else env("TS_FOLDER", "latest")
    try:
        commit, names = publish(paths, folder, repository, branch, token, api_url, mode == "comment")
    except SystemExit as e:
        raise SystemExit("%s (does the job have permissions: contents: write?)" % e)
    except urllib.error.HTTPError as e:
        raise SystemExit("publishing the images failed with HTTP %d (does the job have permissions: contents: write?)"
                         % e.code)
    urls = image_urls(server, repository, commit, names)
    stable = image_urls(server, repository, branch, names)
    set_output("light-url", urls["light"])
    set_output("dark-url", urls["dark"])
    log("published to %s at %s" % (branch, commit[:7]))
    summary("### Treespeak\n\n![tree](%s)\n" % urls["light"])
    if mode == "comment":
        try:
            link = upsert_comment(api_url, repository, pr["number"], env("TS_COMMENT_TOKEN") or token,
                                  comment_body(urls, note, stats_line(fx), run_url, shape_lines(fx)))
        except urllib.error.HTTPError as e:
            raise SystemExit("the comment failed with HTTP %d (does the job have permissions: pull-requests: write?)"
                             % e.code)
        log("commented: " + link)
        set_output("comment-url", link)
    else:
        log("README markdown, light and dark:\n  ![tree](%s#gh-light-mode-only)\n  ![tree](%s#gh-dark-mode-only)"
            % (stable["light"], stable["dark"]))


if __name__ == "__main__":
    main()
