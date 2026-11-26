"""Record the product's drawing as SVG and measure how far it is from the canvas.

    python3 lab/backdrop/capture.py react          a corpus snapshot
    python3 lab/backdrop/capture.py . --install scene.svg   a repository's live drawing
"""

import argparse, base64, json, pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from browser import OUTCOMES, launched, page_file, snapshots

SVG_CTX = (HERE / "svg_ctx.js").read_text(encoding="utf-8")
# 2026-11-26: the app counts the scene as an escaped string, so quotes count twice; a scene
# 130,195 characters raw (138,765 escaped) was refused without a word
MAX = 131072
WRAP = 256


def escaped(svg):
    return len(json.dumps(svg))
MIDDLE = None


NUM = re.compile(r"-?\d+(?:\.\d+)?")
CMD = {"M": 2, "L": 2, "C": 6, "Q": 4, "Z": 0}


def relative(d, dec):
    """Absolute path data to relative with the rounding error carried, not accumulated."""
    toks = re.findall(r"[MLCQZ]|-?\d+(?:\.\d+)?", d)
    out, i, cx, cy, ox, oy = [], 0, 0.0, 0.0, 0.0, 0.0
    fmt = lambda v: ("%.*f" % (dec, v)).rstrip("0").rstrip(".") if dec else "%d" % round(v)
    while i < len(toks):
        c, i = toks[i], i + 1
        n = CMD[c]
        v, i = [float(x) for x in toks[i:i + n]], i + n
        if c == "Z":
            out.append("z")
            continue
        parts = []
        for j in range(0, n, 2):
            rx, ry = round(v[j] - ox, dec), round(v[j + 1] - oy, dec)
            parts += [fmt(rx), fmt(ry)]
        ox, oy = ox + round(v[-2] - ox, dec), oy + round(v[-1] - oy, dec)
        out.append(c.lower() + " ".join(parts))
    return "".join(x if x != "-0" else "0" for x in out)


PATH = re.compile(r"<path\b[^>]*/>")


def reshape(svg, stroke_dec, fill_dec, drop_below):
    def one(m):
        t = m.group(0)
        stroked = 'fill="none"' in t
        sw = re.search(r'stroke-width="([\d.]+)"', t)
        w = float(sw.group(1)) if sw else 0
        if stroked and w <= drop_below:
            return ""
        dec = stroke_dec if stroked else fill_dec
        return re.sub(r' d="([^"]*)"', lambda k: ' d="%s"' % relative(k.group(1), dec), t)
    return PATH.sub(one, svg)


TIERS = [  # stroke decimals, fill decimals, drop strokes at most this wide
    (1, 1, 0), (1, 1, 0.6), (0, 1, 0.6), (1, 1, 0.8), (0, 1, 0.8), (0, 1, 1.0), (0, 1, 1.2)]


def centered(svg, w, h, stage=(1600, 1000), opacity=0.45):
    """The drawing in the middle of a wider stage, dimmed, so it sits behind the conversation."""
    sw, sh = stage
    head = re.match(r"<svg[^>]*>", svg).group(0)
    inner = svg.replace(head, '<svg x="%d" y="0" width="%d" height="%d" viewBox="0 0 %d %d">'
                        % ((sw - w) // 2 + int(w / 2 - (MIDDLE or w / 2)), w, sh, w, h), 1)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" preserveAspectRatio="xMidYMid slice">'
            '<g opacity="%s">%s</g></svg>' % (sw, sh, opacity, inner))


def fit(svg, room=0):
    for n, t in enumerate(TIERS):
        out = reshape(svg, *t)
        if escaped(out) + room <= MAX:
            return out, n
    return out, len(TIERS) - 1


def capture(browser, path, w, h, dark):
    name = path.stem
    pg = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1,
                          color_scheme="dark" if dark else "light")
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(path.as_uri() + "?bare=1")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { halos = () => {}; }")
    pg.add_script_tag(content=SVG_CTX)
    pg.evaluate("() => relayout()")
    svg = pg.evaluate("() => { const c = new SvgCtx(W, H); drawBase(c); return c.svg(); }")
    canvas = pg.evaluate("() => BASE.toDataURL()")
    global MIDDLE
    MIDDLE = pg.evaluate("""() => { let a = 1e9, b = -1e9;
      for (const g of HITS) for (const x of g.t === 'l' ? [g.x] : [g.x1, g.x2]) { a = Math.min(a, x); b = Math.max(b, x); }
      return (a + b) / 2; }""")
    pg.close()
    if errs:
        raise SystemExit("%s: %s" % (name, errs[0]))
    return svg, canvas


def compare(browser, svg, canvas, w, h):
    pg = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    pg.set_content("<body style='margin:0'><img id=a><canvas id=c></canvas></body>")
    got = pg.evaluate("""async ([svg, png, w, h]) => {
      const load = s => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = s; });
      const grab = img => { const c = document.createElement('canvas'); c.width = w; c.height = h;
        const x = c.getContext('2d'); x.drawImage(img, 0, 0, w, h); return x.getImageData(0, 0, w, h).data; };
      const a = grab(await load('data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg)));
      const b = grab(await load(png));
      let diff = 0, ink = 0;
      for (let i = 3; i < a.length; i += 4) { if (a[i] > 8 || b[i] > 8) ink++; if (Math.abs(a[i] - b[i]) > 24) diff++; }
      return {diff, ink};
    }""", [svg, canvas, w, h])
    pg.close()
    return got


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--height", type=int, default=1000)
    ap.add_argument("--light", action="store_true")
    ap.add_argument("--center", type=float, metavar="OPACITY",
                    help="place the drawing in the middle of a 1600x1000 stage at this opacity")
    ap.add_argument("--install", help="also write the fitted scene to this file")
    ap.add_argument("--out", default=str(OUTCOMES / "backdrop"))
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if (pathlib.Path(args.repo) / ".git").exists():
        name = pathlib.Path(args.repo).resolve().name
        html = subprocess.run([sys.executable, str(HERE.parents[1] / "plugin" / "server" / "tree_watch.py"),
                               "--repo", args.repo, "--static"], check=True, capture_output=True, text=True).stdout
        (out / "pages").mkdir(exist_ok=True)
        path = out / "pages" / (name + ".html")
        path.write_text(html, encoding="utf-8")
    else:
        name = args.repo
        path = page_file(dict(snapshots(args.repo))[args.repo], out / "pages", name)
    args.repo = name
    with launched() as browser:
        svg, canvas = capture(browser, path, args.width, args.height, not args.light)
        (out / (args.repo + ".svg")).write_text(svg, encoding="utf-8")
        (out / (args.repo + ".png")).write_bytes(base64.b64decode(canvas.split(",", 1)[1]))
        fitted, tier = fit(svg, WRAP if args.center else 0)
        small = centered(fitted, args.width, args.height, opacity=args.center) if args.center else fitted
        (out / (args.repo + ".fit.svg")).write_text(small, encoding="utf-8")
        if args.install:
            pathlib.Path(args.install).write_text(small, encoding="utf-8")
        got = compare(browser, fitted, canvas, args.width, args.height)
    print("%s: %d chars exact, %d chars fitted, %d escaped (tier %d of %d, limit %d)  differing pixels %d of %d inked (%.2f%%)"
          % (args.repo, len(svg), len(small), escaped(small), tier, len(TIERS) - 1, MAX, got["diff"], got["ink"],
             100 * got["diff"] / max(1, got["ink"])))
    if escaped(small) > MAX:
        sys.exit("over the limit even at the last tier: the app will refuse this scene")


if __name__ == "__main__":
    main()
