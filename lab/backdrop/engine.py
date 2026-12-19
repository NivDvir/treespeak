"""Draw snapshots with the mod's scene() inside the app's own engine, and measure it against Chromium.

    python3 lab/backdrop/engine.py            every corpus snapshot and this repository, cold and warm

The engine is reached through `claude plugin test`: a temporary copy of the mod gets the jobs as
generated modules and a test that draws each one and prints the result. A cold job draws one
snapshot; a warm one draws A, carries its placement through JSON, and draws B from it, as two
refreshes of the mod do. The report compares each list with Chromium's and, where they differ,
the packed scene with Chromium's canvas through `capture.compare`.
"""

import json, os, pathlib, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MOD = HERE / "mod"
# 2026-11-27: the engine refuses to read a module over 1,048,576 bytes
PART = 900_000

TEST = r"""import { expect, test } from 'claude-code/testing'
import { scene } from './hooks/page.gen'
%s
const JOBS = JSON.parse([%s].join(''))
const say = (id, value) => {
  const text = JSON.stringify(value)
  for (let i = 0; i < text.length; i += 100000) console.log('DRAWN ' + id + ' ' + i + ' ' + text.slice(i, i + 100000))
  console.log('DRAWN ' + id + ' end ' + text.length)
}
test('draw in the engine', { timeoutMs: 540000 }, async () => {
  for (const job of JOBS) {
    const a = scene(job.a, { dark: true })
    if (!job.warmOnly) say(job.id, a)
    if (job.b) {
      const b = scene(job.b, { dark: true, placement: JSON.parse(JSON.stringify(a.placement)) })
      say(job.id + '+warm', b)
    }
  }
  expect(JOBS.length).toBeGreaterThan(0)
})
"""


def claude():
    return shutil.which("claude")


# 2026-12-19: claude plugin test's output stopped at 26,771,660 bytes, and django's cold list at 1.0.2 alone is
# 14,616,430 characters, so every drawn list gets a run of its own
def draw(jobs, env=None):
    """{id: result} for jobs [{id, a, b?}], drawn by the engine; a warm result is under id + '+warm'."""
    out = {}
    for job in jobs:
        out.update(run([{"id": job["id"], "a": job["a"]}], env))
        if job.get("b"):
            out.update(run([dict(job, warmOnly=True)], env))
    return out


def run(jobs, env):
    exe = claude()
    if not exe:
        raise SystemExit("the engine is reached through claude, which is not on the PATH")
    text = json.dumps(jobs, separators=(",", ":"))
    with tempfile.TemporaryDirectory() as tmp:
        mod = pathlib.Path(tmp) / "mod"
        (mod / ".claude-plugin").mkdir(parents=True)
        shutil.copy(MOD / ".claude-plugin" / "plugin.json", mod / ".claude-plugin" / "plugin.json")
        shutil.copytree(MOD / "hooks", mod / "hooks")
        shutil.copytree(MOD / "types", mod / "types")
        names = []
        for i in range(0, len(text), PART // 2):
            name = "part%d" % len(names)
            (mod / (name + ".ts")).write_text("export const PART = %s\n" % json.dumps(text[i:i + PART // 2]), encoding="utf-8")
            names.append(name)
        imports = "\n".join("import { PART as %s } from './%s'" % (n, n) for n in names)
        (mod / "draw.test.ts").write_text(TEST % (imports, ", ".join(names)), encoding="utf-8")
        done = subprocess.run([exe, "plugin", "test", str(mod)], capture_output=True, text=True, timeout=600, env=env)
    pieces, ends, out = {}, {}, {}
    for line in (done.stdout + "\n" + done.stderr).split("\n"):
        if line.startswith("DRAWN "):
            _, key, at, body = line.split(" ", 3)
            if at == "end":
                ends[key] = int(body)
            else:
                pieces.setdefault(key, {})[int(at)] = body
    for key, n in ends.items():
        body = "".join(pieces.get(key, {})[at] for at in sorted(pieces.get(key, {})))
        if len(body) == n:
            out[key] = json.loads(body)
    if done.returncode or len(out) != sum((0 if j.get("warmOnly") else 1) + (1 if j.get("b") else 0) for j in jobs):
        raise SystemExit("claude plugin test did not draw every job:\n" + (done.stdout + done.stderr)[-2000:])
    return out


def plus_one(snap):
    """The snapshot with one 120-line file added to its busiest directory, as lab/stability.py adds it."""
    by = {}
    for f in snap["files"]:
        d = f["p"].rsplit("/", 1)[0] if "/" in f["p"] else ""
        by[d] = by.get(d, 0) + 1
    busiest = sorted(by, key=lambda d: (-by[d], d))[0]
    added = {"p": (busiest + "/" if busiest else "") + "zz_added_today.py", "s": "A", "t": snap["generated"], "n": 1,
             "m": "", "mt": snap["generated"], "ln": 120, "ln0": 0, "ch": 1, "kind": "authored", "nw": 1}
    return dict(snap, files=snap["files"] + [added])


def this_repo():
    done = subprocess.run([sys.executable, str(HERE / "scene.py"), "snap", str(ROOT)], capture_output=True, text=True)
    if done.returncode:
        raise SystemExit("scene.py snap: " + done.stderr)
    return json.loads(done.stdout)["snapshot"]


def main():
    sys.path.insert(0, str(HERE.parent))
    sys.path.insert(0, str(HERE))
    import capture
    from browser import launched, page_file, snapshots
    snaps = dict(snapshots())
    snaps["this-repo"] = this_repo()
    got = draw([{"id": n, "a": s, "b": plus_one(s)} for n, s in snaps.items()])

    def deviation(browser, drawn, canvas):
        capture.MIDDLE = drawn["middle"]
        layers = capture.pack(drawn["list"], lambda s: capture.centered(s, 1600, 1000, opacity=0.9), capture.MAX)
        c = capture.compare(browser, [flat for _, flat, _ in layers], canvas, 1600, 1000)
        return 100 * c["colour"] / max(1, c["ink"])

    print("%-10s %-24s %-24s" % ("snapshot", "cold", "warm"))
    with launched() as browser, tempfile.TemporaryDirectory() as tmp:
        for name, snap in snaps.items():
            path = page_file(snap, pathlib.Path(tmp), name)
            _, want, canvas = capture.capture(browser, path, 1600, 1000, True)
            cells = []
            for key, ref, png in [(name, want, canvas), (name + "+warm",) + warm(browser, path, plus_one(snap), capture)]:
                same = got[key]["list"] == ref
                cells.append("equal" if same else "not equal %.2f%%" % deviation(browser, got[key], png))
            print("%-10s %-24s %-24s" % (name, cells[0], cells[1]))


def warm(browser, path, b, capture):
    pg = browser.new_page(viewport={"width": 1600, "height": 1000}, device_scale_factor=1, color_scheme="dark")
    pg.goto(path.as_uri() + "?bare=1")
    pg.wait_for_timeout(400)
    pg.add_script_tag(content=capture.SVG_CTX)
    lst = pg.evaluate("(b) => { receive(b); const c = new SvgCtx(W, H), real = window.Path2D; window.Path2D = SvgPath;"
                      " try { drawBase(c); } finally { window.Path2D = real; } return c.list(); }", b)
    png = pg.evaluate("() => BASE.toDataURL()")
    pg.close()
    return lst, png


if __name__ == "__main__":
    main()
