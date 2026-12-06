"""Render the product page under each lab strategy and lay the outcomes side by side."""
import argparse, base64, datetime, json, pathlib, re, sys
from html import escape as esc

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugin" / "server"))
sys.path.insert(0, str(ROOT / "lab"))
import workbench
CHROMIUM = "/opt/pw-browsers/chromium"

def num(v):
    return "%d" % v if isinstance(v, int) else str(v)
def decl(d):
    return "".join("--%s:%s;" % (k, v) for k, v in (d or {}).items())

# sizing() sets these from the authored file count on every relayout, so a strategy's value is laid over it (2026-12-06)
SIZED = ("LEAF_LEN_MIN", "LEAF_LEN_MAX", "LEAF_C")

def apply_strategy(page, strategy, strategy_dir):
    constants = strategy.get("constants") or {}
    for name, value in constants.items():
        rx = re.compile(r"(\b" + re.escape(name) + r"=)(-?\d+(?:\.\d+)?)")
        hits = len(rx.findall(page))
        if not hits: raise SystemExit(name + ": not a numeric constant in tree_watch.html")
        if hits > 1: raise SystemExit("%s: matches %d times" % (name, hits))
        page = rx.sub(lambda m: m.group(1) + num(value), page)
    sized = "".join("%s=%s;" % (k, num(v)) for k, v in constants.items() if k in SIZED)
    if sized: page += "\n<script>{const own=sizing;sizing=function(){own();%s};relayout();}</script>" % sized
    colors = strategy.get("colors") or {}
    light, dark = decl(colors.get("light")), decl(colors.get("dark"))
    if light: page += "\n<style>:root{%s}</style>" % light
    if dark: page += '\n<style>@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){%s}}:root[data-theme="dark"]{%s}</style>' % (dark, dark)
    if strategy.get("override"):
        page += "\n<script>" + (strategy_dir / strategy["override"]).read_text(encoding="utf-8") + "</script>"
    if strategy.get("recipe"):
        page = workbench.build_page(page, True) + "\n<script>WB.applyRecipe(%s);</script>" % json.dumps(strategy["recipe"])
    return page

def load(name):
    path = ROOT / "lab" / "strategies" / name / "strategy.json"
    if not path.exists(): raise SystemExit(name + ": no lab/strategies/" + name + "/strategy.json")
    s = json.loads(path.read_text(encoding="utf-8"))
    for k in ("title", "hypothesis"):
        if not s.get(k): raise SystemExit(name + ": strategy.json has no " + k)
    return s, path.parent

def found():
    root = ROOT / "lab" / "strategies"
    return sorted(p.name for p in root.iterdir() if (p / "strategy.json").exists()) if root.is_dir() else []

def recipe(s):
    bits, c = [], s.get("constants") or {}
    if c: bits.append("constants " + ", ".join("%s=%s" % (k, num(v)) for k, v in c.items()))
    for side in ("light", "dark"):
        d = (s.get("colors") or {}).get(side)
        if d: bits.append(side + " " + ", ".join("--%s %s" % (k, v) for k, v in d.items()))
    if s.get("override"): bits.append("override " + s["override"])
    if s.get("recipe"): bits.append("recipe " + json.dumps(s["recipe"], separators=(",", ":")))
    return "; ".join(bits) or "the product page, untouched"

CSS = """
:root{--bg:#fff;--surface:#f7f7f9;--ink:#1d1d1f;--muted:#6b7280;--line:#e5e7eb}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#121214;--surface:#1b1b1f;--ink:#f2f2f4;--muted:#9a9ea8;--line:#2a2a30}}
:root[data-theme="dark"]{--bg:#121214;--surface:#1b1b1f;--ink:#f2f2f4;--muted:#9a9ea8;--line:#2a2a30}
body{background:var(--bg);color:var(--ink);font:14px/1.5 -apple-system,system-ui,sans-serif;margin:0;padding-inline:16px;padding-block:24px 40px;font-variant-numeric:tabular-nums}
main{max-width:1400px;margin:0 auto}
h1{font-size:19px;font-weight:600;margin:0}
.stamp{color:var(--muted);font-size:13px;margin:4px 0 0}
section{border-top:1px solid var(--line);margin-top:22px;padding-top:16px}
h2{font-size:16px;font-weight:600;margin:0}
.hyp{margin:4px 0 0;max-width:70ch}
.recipe{margin:4px 0 0;color:var(--muted);font:12px/1.5 ui-monospace,monospace;overflow-wrap:anywhere}
.row{display:flex;flex-wrap:wrap;gap:16px;margin-top:12px}
figure{margin:0;flex:1 1 420px;min-width:0;max-width:100%}
img{max-width:100%;height:auto;display:block;border:1px solid var(--line);border-radius:10px;background:var(--surface)}
figcaption{color:var(--muted);font-size:12px;margin-top:5px}
"""

def index_html(stamp, repo, sections, shots):
    out = ["<title>Treespeak lab · trial %s</title>" % esc(stamp), "<style>%s</style>" % CSS,
           "<main><h1>%s · lab trial</h1>" % esc(repo),
           '<p class="stamp">%s UTC · %d strategies · %d renders</p>' % (esc(stamp), len(sections), shots)]
    for s in sections:
        out.append("<section><h2>%s</h2>" % esc(s["title"]))
        out.append('<p class="hyp">%s</p>' % esc(s["hypothesis"]))
        out.append('<p class="recipe">%s</p><div class="row">' % esc(s["recipe"]))
        for r in s["shots"]:
            uri = "data:image/png;base64," + base64.b64encode(r["png"].read_bytes()).decode()
            cap = "%d×%d · %s · %d leaves, %d capped" % (r["w"], r["h"], r["theme"], r["leaves"], r["capped"])
            out.append('<figure><img alt="%s %s" src="%s"><figcaption>%s</figcaption></figure>' % (esc(s["name"]), esc(cap), uri, esc(cap)))
        out.append("</div></section>")
    return "\n".join(out) + "\n</main>\n"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--strategy", action="extend", nargs="+", default=[])
    ap.add_argument("--viewports", default="1280x900,412x915")
    ap.add_argument("--themes", default="light,dark")
    ap.add_argument("--out")
    args = ap.parse_args()
    from treespeak import Config, Tree
    import tree_watch
    from playwright.sync_api import sync_playwright

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    out = pathlib.Path(args.out).expanduser() if args.out else ROOT / "lab" / "outcomes" / stamp
    views = [tuple(int(n) for n in v.split("x")) for v in args.viewports.split(",") if v]
    themes = [t.strip() for t in args.themes.split(",") if t.strip()]
    data = Tree(Config.load(args.repo, None, None, None)).snapshot()
    base = tree_watch.static_page(data)

    plans = [("baseline", {"title": "Baseline", "hypothesis": "The product page as it ships, for everything else to be read against."}, base)]
    for name in (args.strategy or found()):
        s, where = load(name)
        plans.append((name, s, apply_strategy(base, s, where)))

    out.mkdir(parents=True, exist_ok=True)
    print(out)
    sections, shots = [], 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROMIUM, args=["--no-proxy-server"])
        for name, s, page_text in plans:
            path = out / (name + ".html")
            path.write_text(page_text, encoding="utf-8")
            sec = {"name": name, "title": s["title"], "hypothesis": s["hypothesis"], "recipe": recipe(s), "shots": []}
            for w, h in views:
                for theme in themes:
                    pg = browser.new_page(viewport={"width": w, "height": h}, color_scheme=theme)
                    errs = []
                    pg.on("pageerror", lambda e: errs.append(str(e)))
                    pg.goto(path.as_uri())
                    pg.wait_for_timeout(1500)
                    pg.evaluate("relayout()")  # CC is read in relayout, not paint: an appended colour style reaches the canvas only on a fresh layout (2026-09-12)
                    if errs: raise SystemExit("%s: page error: %s" % (name, errs[0]))
                    png = out / ("%s__%dx%d__%s.png" % (name, w, h, theme))
                    pg.locator("#cv").screenshot(path=str(png))
                    m = pg.evaluate("({n:HITS.length,leaves:HITS.filter(g=>g.t==='l').length,capped:CAPCOUNT})")
                    pg.close()
                    sec["shots"].append(dict(m, w=w, h=h, theme=theme, png=png))
                    shots += 1
                    print("%-14s %5dx%-4d %-5s  %3d hits, %3d leaves, %d capped  %s" % (name, w, h, theme, m["n"], m["leaves"], m["capped"], png.name))
            sections.append(sec)
        browser.close()
    (out / "index.html").write_text(index_html(stamp, data["name"], sections, shots), encoding="utf-8")
    print(out / "index.html")

if __name__ == "__main__": main()
