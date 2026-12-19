"""Build the backdrop mod's drawing module from the product page, so the mod draws with no browser.

    python3 lab/backdrop/build.py              write lab/backdrop/mod/hooks/page.gen.ts
    python3 lab/backdrop/build.py --check      exit 1 when the committed file differs from a fresh build
    python3 lab/backdrop/build.py --globals    run the page under node and list every free name it reaches

The page's script is taken whole and unchanged and wrapped in a function whose environment stands
in for the browser: an inert DOM, a canvas of the size the real page gets at 1600x1000 with
?bare=1, the page's own colour tokens for the chosen scheme, and timers, listeners and network
that do nothing. The script's own bindings are read back through accessors appended after it.
"""

import argparse, hashlib, json, pathlib, re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAGE = ROOT / "plugin" / "server" / "tree_watch.html"
SVG_CTX = HERE / "svg_ctx.js"
OUT = HERE / "mod" / "hooks" / "page.gen.ts"
# measured in headless Chromium 2026-11-27: #cv at a 1600x1000 viewport, dark or light, ?bare=1,
# is 1600x1000 at (0,0) with devicePixelRatio 1, on every corpus snapshot
VIEW_W, VIEW_H = 1600, 1000
SHADOWED = ("document", "window", "matchMedia", "getComputedStyle", "devicePixelRatio", "location",
            "URLSearchParams", "URL", "fetch", "EventSource", "addEventListener", "removeEventListener",
            "setInterval", "setTimeout", "clearInterval", "clearTimeout", "requestAnimationFrame",
            "localStorage", "CSS", "Path2D")
ECMASCRIPT = ("Object Function Array Number Boolean String Symbol BigInt Date RegExp Error TypeError RangeError "
              "SyntaxError ReferenceError EvalError URIError AggregateError Promise Proxy Reflect JSON Math Intl Map Set "
              "WeakMap WeakSet WeakRef FinalizationRegistry ArrayBuffer SharedArrayBuffer DataView Atomics Int8Array "
              "Uint8Array Uint8ClampedArray Int16Array Uint16Array Int32Array Uint32Array Float32Array Float64Array "
              "BigInt64Array BigUint64Array globalThis Infinity NaN undefined parseInt parseFloat isNaN isFinite "
              "encodeURIComponent decodeURIComponent encodeURI decodeURI escape unescape eval Iterator").split()

ENV = r"""const noop = () => {};
function absorb(init) {
  const own = new Map(Object.entries(init || {}));
  return new Proxy(function () {}, {
    get(_, k) {
      if (own.has(k)) return own.get(k);
      if (k === Symbol.iterator) return function* () {};
      if (k === Symbol.toPrimitive) return () => '';
      if (typeof k === 'symbol' || k === 'then') return undefined;
      if (k === 'dataset') { const d = {}; own.set(k, d); return d; }
      return absorb();
    },
    set(_, k, v) { own.set(k, v); return true; },
    apply() { return absorb(); },
    construct() { return absorb(); },
  });
}
function inertContext() {
  const gradient = () => ({ addColorStop: noop });
  const own = { createLinearGradient: gradient, createRadialGradient: gradient, measureText: () => ({ width: 0 }) };
  return new Proxy(own, { get: (t, k) => (k in t ? t[k] : noop), set: (t, k, v) => { t[k] = v; return true; } });
}
function browser(dark) {
  const rect = { x: 0, y: 0, left: 0, top: 0, right: VIEW_W, bottom: VIEW_H, width: VIEW_W, height: VIEW_H };
  const ctx = inertContext();
  const cv = absorb({ getBoundingClientRect: () => rect, getContext: () => ctx });
  const canvas = () => absorb({ getContext: () => ctx });
  const document = absorb({
    getElementById: id => (id === 'cv' ? cv : absorb()),
    createElement: tag => (tag === 'canvas' ? canvas() : absorb()),
    documentElement: absorb(), body: absorb(), activeElement: null,
  });
  const tokens = dark ? TOKENS.dark : TOKENS.light;
  const window = {};
  window.parent = window;
  const query = { bare: '1' };
  return {
    document, window,
    matchMedia: q => ({ matches: q === '(prefers-color-scheme: dark)' ? dark : false, addEventListener: noop, addListener: noop }),
    getComputedStyle: () => ({ getPropertyValue: k => (k in tokens ? tokens[k] : '') }),
    devicePixelRatio: 1,
    location: { search: '?bare=1', hash: '', pathname: '/', href: 'file:///tree_watch.html?bare=1' },
    URLSearchParams: class { get(k) { return k in query ? query[k] : null; } has(k) { return k in query; } },
    URL: class { constructor() { throw new TypeError('no URL in the backdrop'); } },
    fetch: () => ({ then() { return this; }, catch() { return this; } }),
    EventSource: class { close() {} },
    addEventListener: noop, removeEventListener: noop,
    setInterval: () => 0, setTimeout: () => 0, clearInterval: noop, clearTimeout: noop, requestAnimationFrame: () => 0,
    localStorage: { getItem: () => null, setItem: noop, removeItem: noop },
    CSS: { escape: s => String(s) },
    Path2D: SvgPath,
  };
}
"""

SCENE = r"""export function scene(snapshot, options = {}) {
  const page = makePage(browser(options.dark !== false));
  const kept = options.placement;
  if (kept) {
    page.setLcache(new Map(kept.lcache));
    page.setScale(kept.scale);
    page.setOx(kept.ox ?? null);
  }
  page.receive(JSON.parse(JSON.stringify(snapshot)));
  const [w, h] = page.size();
  const c = new SvgCtx(w, h);
  page.drawBase(c);
  let a = 1e9, b = -1e9;
  for (const g of page.hits()) for (const x of g.t === 'l' ? [g.x] : [g.x1, g.x2]) { a = Math.min(a, x); b = Math.max(b, x); }
  return { list: JSON.parse(JSON.stringify(c.list())), W: w, H: h, middle: (a + b) / 2,
           placement: JSON.parse(JSON.stringify({ lcache: [...page.lcache()], scale: page.scale(), ox: page.ox() })) };
}
"""


def page_script(html):
    found = re.findall(r"<script>(.*?)</script>", html, re.S)
    if len(found) != 1:
        raise SystemExit("tree_watch.html holds %d script blocks, the build expects one" % len(found))
    return found[0]


def tokens(html):
    style = re.search(r"<style>(.*?)</style>", html, re.S).group(1)
    light = re.search(r"(?m)^:root\{([^}]*)\}", style)
    dark = re.search(r"@media \(prefers-color-scheme: dark\)\{:root:not\(\[data-theme=\"light\"\]\)\{([^}]*)\}\}", style)
    if not light or not dark:
        raise SystemExit("tree_watch.html: the :root token blocks are not where the build reads them")
    parse = lambda block: {k.strip(): v.strip() for k, v in (d.split(":", 1) for d in block.split(";") if d.strip())}
    return {"light": parse(light.group(1)), "dark": parse(dark.group(1))}


def build():
    raw = PAGE.read_bytes()
    html = raw.decode("utf-8")
    script = page_script(html)
    params = ", ".join(SHADOWED)
    return "".join([
        "// @ts-nocheck\n",
        "// Generated by lab/backdrop/build.py from plugin/server/tree_watch.html and lab/backdrop/svg_ctx.js; rebuild, do not edit.\n",
        "export const PAGE_SHA = %s;\n" % json.dumps(hashlib.sha1(raw).hexdigest()),
        "const VIEW_W = %d, VIEW_H = %d;\n" % (VIEW_W, VIEW_H),
        "const TOKENS = %s;\n" % json.dumps(tokens(html), sort_keys=True),
        "const [SvgCtx, SvgPath] = (() => {\n", SVG_CTX.read_text(encoding="utf-8"), "\nreturn [SvgCtx, SvgPath];\n})();\n",
        ENV,
        "function makePage({ %s }) {\n" % params,
        "return (function () {\n", script,
        "\nreturn { receive, drawBase, hits: () => HITS, size: () => [W, H],\n"
        "  lcache: () => LCACHE, setLcache: v => { LCACHE = v; }, scale: () => SCALE_KEPT, setScale: v => { SCALE_KEPT = v; },\n"
        "  ox: () => OX_KEPT, setOx: v => { OX_KEPT = v; } };\n",
        "})();\n}\n",
        SCENE,
    ])


DISCOVER = r"""
const fs = require('fs');
const SvgCtx = require(process.argv[2]);
const script = fs.readFileSync(process.argv[3], 'utf8');
const ES = new Set(JSON.parse(process.argv[4]));
const snaps = JSON.parse(fs.readFileSync(process.argv[5], 'utf8'));
const seen = new Set();
const absorb = () => new Proxy(function () {}, { get: (_, k) => (typeof k === 'symbol' ? (k === Symbol.iterator ? function* () {} : k === Symbol.toPrimitive ? () => '' : undefined) : absorb()), set: () => true, apply: () => absorb(), construct: () => absorb() });
const stubs = { document: absorb(), window: {}, matchMedia: () => ({ matches: true }), getComputedStyle: () => ({ getPropertyValue: () => '#888888' }),
  devicePixelRatio: 1, Path2D: SvgCtx.SvgPath, URLSearchParams: class { get(k) { return k === 'bare' ? '1' : null; } } };
const probe = new Proxy({}, {
  has(_, k) { if (typeof k !== 'string' || ES.has(k)) return false; seen.add(k); return true; },
  get(_, k) { return typeof k === 'symbol' ? undefined : (k in stubs ? stubs[k] : absorb()); },
  set() { return true; },
});
for (const snap of snaps) {
  const page = new Function('__probe', 'with (__probe) { return (function () {' + script + '\nreturn { receive, drawBase, size: () => [W, H] }; })(); }')(probe);
  page.receive(snap);
  const [w, h] = page.size();
  page.drawBase(new SvgCtx(w, h));
}
process.stdout.write(JSON.stringify([...seen].sort()));
"""


def free_names(snapshots):
    """The names the page's script reaches outside itself while it loads, receives and draws."""
    node = shutil.which("node")
    if not node:
        raise SystemExit("--globals needs node on the PATH")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / "discover.cjs").write_text(DISCOVER, encoding="utf-8")
        (tmp / "script.js").write_text(page_script(PAGE.read_text(encoding="utf-8")), encoding="utf-8")
        (tmp / "snaps.json").write_text(json.dumps(snapshots), encoding="utf-8")
        done = subprocess.run([node, str(tmp / "discover.cjs"), str(SVG_CTX), str(tmp / "script.js"),
                               json.dumps(ECMASCRIPT), str(tmp / "snaps.json")], capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(done.stderr)
    return json.loads(done.stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--globals", action="store_true")
    args = ap.parse_args()
    if args.globals:
        corpus = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "lab" / "corpus").glob("*.json"))
                  if p.stem != "index"]
        names = free_names(corpus)
        print("free names: " + " ".join(names))
        missing = [n for n in names if n not in SHADOWED]
        if missing:
            sys.exit("not shadowed: " + " ".join(missing))
        return
    text = build()
    if args.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            sys.exit("%s is not what build.py makes from the page; run python3 lab/backdrop/build.py" % OUT.relative_to(ROOT))
        print("%s is current (%d bytes)" % (OUT.relative_to(ROOT), len(text.encode())))
        return
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s (%d bytes)" % (OUT.relative_to(ROOT), len(text.encode())))


if __name__ == "__main__":
    main()
