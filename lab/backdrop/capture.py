"""Record the product's drawing as SVG, pack it without loss and measure how far it is from the canvas.

    python3 lab/backdrop/capture.py react                      a corpus snapshot
    python3 lab/backdrop/capture.py . --center 0.9             a repository's live drawing
    python3 lab/backdrop/capture.py . --install scene.svg      also write the scene there
    python3 lab/backdrop/capture.py snap.json --center 0.9     a snapshot file, as Tree.snapshot() gives it
"""

import argparse, base64, json, pathlib, re, subprocess, sys, urllib.parse
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from browser import OUTCOMES, launched, page_file, snapshots

SVG_CTX = (HERE / "svg_ctx.js").read_text(encoding="utf-8")
# 2026-11-26: the app counts the scene as an escaped string, so quotes count twice; a scene
# 130,195 characters raw (138,765 escaped) was refused without a word
MAX = 131072
LAYER = 90000
MIDDLE = None
CLASS = "z-"


def escaped(svg):
    return len(json.dumps(svg))


TOK = re.compile(r"[MLCQZ]|-?\d+(?:\.\d+)?(?:e-?\d+)?")
ARITY = {"M": 2, "L": 2, "C": 6, "Q": 4, "Z": 0}


def short(v, dec):
    s = ("%.*f" % (dec, v)).rstrip("0").rstrip(".") if dec else "%d" % round(v)
    if s in ("-0", "", "-"):
        return "0"
    if s.startswith("0."):
        return s[1:]
    if s.startswith("-0."):
        return "-" + s[2:]
    return s


def relative(d, dec=1):
    """Absolute path data to relative, exact at `dec` decimals: the rounding is carried, not accumulated."""
    toks = TOK.findall(d)
    out, prev, i = [], None, 0
    ox = oy = sx = sy = 0.0
    while i < len(toks):
        c = toks[i]
        i += 1
        n = ARITY[c]
        v = [float(x) for x in toks[i:i + n]]
        i += n
        if c == "Z":
            out.append("z")
            ox, oy, prev = sx, sy, "z"
            continue
        nums = []
        for j in range(0, n, 2):
            nums += [short(round(v[j] - ox, dec), dec), short(round(v[j + 1] - oy, dec), dec)]
        ox += round(v[-2] - ox, dec)
        oy += round(v[-1] - oy, dec)
        if c == "M":
            sx, sy = ox, oy
        s = ""
        for k, p in enumerate(nums):
            if k and not p.startswith("-") and not (p.startswith(".") and "." in nums[k - 1]):
                s += " "
            s += p
        lc = c.lower()
        if lc == prev and lc != "m":
            last = out[-1]
            joined = s.startswith("-") or (s.startswith(".") and "." in re.split(r"[ a-z-]", last)[-1])
            out.append(("" if joined else " ") + s)
        else:
            out.append(lc + s)
        prev = lc
    return "".join(out)


def merged(items):
    """A fill followed by a stroke of the same path, transform and clip becomes one element painting both."""
    out = []
    for it in items:
        last = out[-1] if out else None
        if (last and last["tag"] == it["tag"] == "path" and last["d"] == it["d"] and last["t"] == it["t"]
                and last["clip"] == it["clip"] and "stroke" not in last["a"] and last["a"].get("fill") != "none"
                and it["a"].get("fill") == "none" and not last.get("n", 1) > 1):
            a = dict(last["a"])
            a.update({k: v for k, v in it["a"].items() if k != "fill"})
            out[-1] = dict(last, a=a, n=2)
        else:
            out.append(dict(it, n=1))
    return out


def classes(items):
    """One class per distinct style, the most used getting the shortest names."""
    count = {}
    for it in items:
        it["k"] = tuple(sorted(it["a"].items()))
        count[it["k"]] = count.get(it["k"], 0) + 1
    names = {}
    for key in sorted(count, key=lambda k: (-count[k], k)):
        k, s = len(names), ""
        while True:
            s = chr(97 + k % 26) + s
            k = k // 26 - 1
            if k < 0:
                break
        names[key] = CLASS + s
    return names


def css_value(v):
    m = re.fullmatch(r"rgb\((\d+),(\d+),(\d+)\)", v)
    if m:
        return "#%02x%02x%02x" % tuple(int(x) for x in m.groups())
    return re.sub(r"(?<![\d.])0\.(\d)", r".\1", v)


def rule(key):
    return ";".join("%s:%s" % (k, css_value(v)) for k, v in key if (k, v) != ("fill", "none"))


def attr(v):
    return str(v).replace("&", "&amp;").replace("<", "&lt;").replace("'", "&apos;")


def element(it, names, with_t):
    t = " transform='%s'" % it["t"] if with_t and it["t"] else ""
    if it["tag"] == "text":
        return "<text class='%s'%s x='%s' y='%s'>%s</text>" % (
            names[it["k"]], t, it["x"], it["y"], attr(it["text"]).replace(">", "&gt;"))
    return "<path class='%s'%s d='%s'/>" % (names[it["k"]], t, relative(it["d"]))


def local_clips(scene, items):
    """Clips drawn under the same transform as every element they clip: written in that local space,
    they nest inside the element's transform group and need no transform of their own."""
    ok = {c: True for c in scene["clips"]}
    for it in items:
        for c in it["clip"]:
            if it["t"] != scene["clips"][c]["t"]:
                ok[c] = False
    return {c for c, v in ok.items() if v}


def layer(scene, items, names, local=frozenset()):
    """One complete SVG painting `items` in order, with the styles and clips they use.

    Nesting is clips with their own transform, then the transform, then clips local to it; clips
    intersect, so their order does not change what is painted."""
    body, outer_open, i = [], [], 0

    def shift(opened, want):
        n = 0
        while n < len(opened) and n < len(want) and opened[n] == want[n]:
            n += 1
        out = "</g>" * (len(opened) - n) + "".join("<g clip-path='url(#%s)'>" % c for c in want[n:])
        opened[:] = want
        return out

    while i < len(items):
        outer = [c for c in items[i]["clip"] if c not in local]
        t = items[i]["t"]
        j = i
        while (j < len(items) and items[j]["t"] == t
               and [c for c in items[j]["clip"] if c not in local] == outer):
            j += 1
        body.append(shift(outer_open, outer))
        seg = items[i:j]
        if not t or (len(seg) == 1 and not any(c in local for c in seg[0]["clip"])):
            body.extend(element(it, names, True) for it in seg)
        else:
            inner_open, parts = [], []
            for it in seg:
                parts.append(shift(inner_open, [c for c in it["clip"] if c in local]))
                parts.append(element(it, names, False))
            parts.append(shift(inner_open, []))
            body.append("<g transform='%s'>%s</g>" % (t, "".join(parts)))
        i = j
    body.append(shift(outer_open, []))
    used = sorted({it["k"] for it in items}, key=lambda k: names[k])
    css = "".join(".%s{%s}" % (names[k], rule(k)) for k in used)
    ids = sorted({c for it in items for c in it["clip"]}, key=lambda c: int(c.split("-")[1]))
    defs = "".join("<clipPath id='%s'><path%s%s d='%s'/></clipPath>" % (
        c, " transform='%s'" % scene["clips"][c]["t"] if scene["clips"][c]["t"] and c not in local else "",
        " clip-rule='evenodd'" if scene["clips"][c]["rule"] == "evenodd" else "", relative(scene["clips"][c]["d"]))
        for c in ids)
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %d %d' preserveAspectRatio='xMidYMid slice'>"
            "<style>%s</style>%s<g fill='none' stroke='none' stroke-linecap='round' stroke-linejoin='round'>%s</g></svg>"
            % (scene["width"], scene["height"], css, "<defs>%s</defs>" % defs if defs else "", "".join(body)))


DEFS = re.compile(r"<defs>(.*?)</defs>", re.S)
STYLE = re.compile(r"<style>(.*?)</style>", re.S)
EMPTY_PATH = re.compile(r"<path([^>]*?) d='([^']*)'/>")


def in_style(t, f):
    m = STYLE.search(t)
    return t[:m.start(1)] + f(m.group(1)) + t[m.end(1):] if m else t


def add_defs(t, defs):
    if "<defs>" in t:
        return t.replace("<defs>", "<defs>" + defs, 1)
    return re.sub(r"</style>", lambda m: "</style><defs>%s</defs>" % defs, t, count=1)


def dedup(t, least=12):
    """Path data written twice or more is defined once and drawn through <use>, also inside a clipPath."""
    count = {}
    for d in (m.group(2) for m in EMPTY_PATH.finditer(t)):
        count[d] = count.get(d, 0) + 1
    ids = {}
    for d in sorted((d for d, n in count.items() if n > 1 and len(d) >= least), key=lambda d: -count[d]):
        ids[d] = "p-%d" % (len(ids) + 1)
    if not ids:
        return t
    t = EMPTY_PATH.sub(lambda m: "<use%s href='#%s'/>" % (m.group(1), ids[m.group(2)]) if m.group(2) in ids else m.group(0), t)
    return add_defs(t, "".join("<path id='%s' d='%s'/>" % (i, d) for d, i in ids.items()))


def share_clips(t):
    """Identical clipPaths written once; a clip group closed and reopened at once becomes one."""
    m = DEFS.search(t)
    if not m:
        return t
    first, alias = {}, {}
    for cid, body in re.findall(r"<clipPath id='(c-\d+)'>(.*?)</clipPath>", m.group(1)):
        if body in first:
            alias[cid] = first[body]
        else:
            first[body] = cid
    if not alias:
        return t
    defs = re.sub(r"<clipPath id='(c-\d+)'>.*?</clipPath>", lambda x: "" if x.group(1) in alias else x.group(0), m.group(1))
    t = t[:m.start(1)] + defs + t[m.end(1):]
    t = re.sub(r"url\(#(c-\d+)\)", lambda x: "url(#%s)" % alias.get(x.group(1), x.group(1)), t)
    again = re.compile(r"<g clip-path='url\(#(c-\d+)\)'>((?:(?!<g |</g>).)*)</g><g clip-path='url\(#\1\)'>")
    prev = None
    while prev != t:
        prev, t = t, again.sub(r"<g clip-path='url(#\1)'>\2", t)
    return t


def rules(t):
    m = STYLE.search(t)
    return dict(re.findall(r"\.([\w-]+)\{([^}]*)\}", m.group(1))) if m else {}


def paint_order(t):
    """A stroke and then a fill of the same path become one path painting its stroke first."""
    css, made = rules(t), {}
    pair = re.compile(r"<path class='([\w-]+)'((?: transform='[^']*')?) d='([^']*)'/><path class='([\w-]+)'\2 d='\3'/>")

    def one(m):
        a, b = css[m.group(1)], css[m.group(4)]
        if "fill:" in a or "stroke:" not in a or "fill:" not in b or "stroke:" in b:
            return m.group(0)
        key = (m.group(1), m.group(4))
        made.setdefault(key, CLASS + "p%d" % len(made))
        return "<path class='%s'%s d='%s'/>" % (made[key], m.group(2), m.group(3))

    t = pair.sub(one, t)
    if not made:
        return t
    used = set(re.findall(r"class='([\w-]+)'", t))
    return in_style(t, lambda s: re.sub(r"\.([\w-]+)\{[^}]*\}", lambda x: x.group(0) if x.group(1) in used else "", s)
                    + "".join(".%s{%s;%s;paint-order:stroke}" % (n, css[b], css[a]) for (a, b), n in made.items()))


LEAF = re.compile(r"<g transform='([^']*)'>((?:(?!<g |</g>)<[^>]*>[^<]*|<g clip-path='[^']*'>(?:(?!<g |</g>)<[^>]*>[^<]*)*</g>)*)</g>")


def leaf_groups(t, least=40):
    """Identical transform-group bodies defined once as <g id> and drawn through <use transform>."""
    count = {}
    for m in LEAF.finditer(t):
        count[m.group(2)] = count.get(m.group(2), 0) + 1
    ids = {}
    for body in sorted((b for b, n in count.items() if n > 1 and len(b) > least), key=lambda b: -count[b]):
        ids[body] = "g-%d" % (len(ids) + 1)
    if not ids:
        return t
    t = LEAF.sub(lambda m: "<use transform='%s' href='#%s'/>" % (m.group(1), ids[m.group(2)]) if m.group(2) in ids else m.group(0), t)
    return add_defs(t, "".join("<g id='%s'>%s</g>" % (i, b) for b, i in ids.items()))


def numbers(t):
    """Leading zeros in transforms and text positions, #rrggbb as #rgb where exact, a text's x or y of 0 left out."""
    lead = lambda s: re.sub(r"(?<![\d.])(-?)0\.(\d)", r"\1.\2", s)
    t = re.sub(r"transform='([^']*)'", lambda m: "transform='%s'" % lead(m.group(1)), t)
    xy = lambda m: "" if m.group(2) == "0" else " %s='%s'" % (m.group(1), lead(m.group(2)))
    t = re.sub(r"<text [^>]*>", lambda m: re.sub(r" ([xy])='([^']*)'", xy, m.group(0)), t)
    return in_style(t, lambda s: re.sub(r"#([0-9a-f])\1([0-9a-f])\2([0-9a-f])\3(?=[;}])", r"#\1\2\3", s))


def base36(n):
    s = ""
    while True:
        s, n = "0123456789abcdefghijklmnopqrstuvwxyz"[n % 36] + s, n // 36
        if not n:
            return s


def short_ids(t):
    return re.sub(r"(id='|#)([pcg])-(\d+)\b", lambda m: "%s%s-%s" % (m.group(1), m.group(2), base36(int(m.group(3)))), t)


def noprefix(t):
    t = re.sub(r"class='%s([\w-]+)'" % CLASS, r"class='\1'", t)
    return in_style(t, lambda s: re.sub(r"\.%s([\w-]+)\{" % CLASS, r".\1{", s))


ROOT_G = "<g fill='none' stroke='none' stroke-linecap='round' stroke-linejoin='round'>"


def fold(t):
    """centered()'s <g opacity><svg ...> and layer()'s root <g> as one <g>, <style> and <defs> on the outer svg.
    Only where the inner svg is the stage's own box, so the outer one clips what the inner one did."""
    m = re.match(r"(<svg[^>]* viewBox='0 0 (\d+) (\d+)'[^>]*>)<g opacity='([^']*)'><svg x='0' y='0' width='\2' height='\3' viewBox='0 0 \2 \3'>"
                 r"(<style>.*?</style>)((?:<defs>.*?</defs>)?)" + re.escape(ROOT_G), t, re.S)
    if not m or not t.endswith("</g></svg></g></svg>"):
        return t
    return "%s%s%s<g opacity='%s'%s%s</g></svg>" % (
        m.group(1), m.group(5), m.group(6), m.group(4), ROOT_G[2:-1], ">" + t[m.end():-len("</g></svg></g></svg>")])


# 2026-12-19: each step drew 0 differing pixels against the unreduced scene in headless Chromium
LOSSLESS = (share_clips, paint_order, leaf_groups, dedup, numbers, short_ids, fold)


def reduced(t, steps=LOSSLESS):
    for step in steps:
        t = step(t)
    return t


def unescape(s):
    return re.sub(r"&(amp|lt|gt|quot|apos);", lambda m: {"amp": "&", "lt": "<", "gt": ">", "quot": '"', "apos": "'"}[m.group(1)], s)


def css_number(v):
    return "%.6g" % float(v) if "." in v else v


def css_out(prop, v):
    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", v, re.I)
    if m:
        h = m.group(1) if len(m.group(1)) == 6 else "".join(c * 2 for c in m.group(1))
        return "rgb(%d, %d, %d)" % tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    if prop == "font-family":
        return ", ".join(x.strip() for x in v.split(","))
    if prop == "stroke-dasharray":
        return ", ".join(css_out("", x) for x in re.split(r"[\s,]+", v.strip()))
    return re.sub(r"(?<![\w.#-])-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?", lambda n: css_number(n.group(0)), v)


def css_rule(m):
    decls = [d.split(":", 1) for d in m.group(2).split(";") if d.strip()]
    return ".%s { %s }" % (m.group(1), " ".join("%s: %s;" % (k.strip(), css_out(k.strip(), v.strip())) for k, v in decls))


def rewritten(svg):
    """The scene as the desktop app writes it out again where it shows still: every tag closed, attributes in
    double quotes, each <style> rule as Chromium's cssText gives it, joined with nothing."""
    out, pos = [], 0
    for m in re.finditer(r"<(/?)([\w:-]+)((?:\s+[\w:.-]+\s*=\s*(?:'[^']*'|\"[^\"]*\"))*)\s*(/?)>|<!--.*?-->", svg, re.S):
        if m.group(0).startswith("<!"):
            out.append(text_out(svg[pos:m.start()]) + m.group(0))
            pos = m.end()
            continue
        text = svg[pos:m.start()]
        pos = m.end()
        if out and out[-1] == "<style>":
            out.append(re.sub(r"\.([\w-]+)\s*\{([^}]*)\}\s*", css_rule, text))
        else:
            out.append(text_out(text))
        if m.group(1):
            out.append("</%s>" % m.group(2))
            continue
        attrs = "".join(' %s="%s"' % (k, unescape(v[1:-1]).replace("&", "&amp;").replace('"', "&quot;")
                                       .replace("<", "&lt;").replace(">", "&gt;").replace("\xa0", "&nbsp;"))
                        for k, v in re.findall(r"([\w:.-]+)\s*=\s*('[^']*'|\"[^\"]*\")", m.group(3)))
        out.append("<%s%s>" % (m.group(2), attrs) + ("</%s>" % m.group(2) if m.group(4) else ""))
    out.append(text_out(svg[pos:]))
    return "".join(out)


def text_out(s):
    return unescape(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\xa0", "&nbsp;")


# 2026-12-19: the engine counts the raw source; how the desktop counts its rewritten copy is unmeasured
REWRITTEN_COUNT = escaped


def size(svg):
    return max(escaped(svg), REWRITTEN_COUNT(rewritten(svg)))


def chunks(d, room):
    """Path data cut at subpath starts into pieces whose relative form stays under `room`."""
    out, cur = [], ""
    for sp in (x.strip() for x in re.split(r"(?=M)", d.strip()) if x.strip()):
        if cur and escaped(relative(cur + " " + sp)) > room:
            out.append(cur)
            cur = sp
        else:
            cur = (cur + " " + sp).strip()
    return out + [cur] if cur else out


def rejoined(items):
    out = []
    for it in items:
        if out and it.get("src") is not None and out[-1].get("src") == it["src"]:
            out[-1] = dict(out[-1], d=out[-1]["d"] + " " + it["d"])
        else:
            out.append(it)
    return out


def pack(scene, wrap=lambda s: s, budget=LAYER, steps=LOSSLESS):
    """The whole draw list, no element dropped, in as few layers as keep each written file under `budget`
    (None: one layer), each layer reduced by `steps`.

    A path too long for any layer is cut at subpath starts; the pieces are one path again inside a
    layer, so the only seam is where a layer ends. Returns [(file text, uncentered layer, seam)]."""
    items = []
    for i, it in enumerate(merged(scene["items"])):
        if budget and it["tag"] == "path" and escaped(relative(it["d"])) > budget // 2:
            items += [dict(it, d=c, src=i) for c in chunks(it["d"], budget // 4)]
        else:
            items.append(it)
    names = classes(items)
    local = local_clips(scene, items)
    build = lambda a, b: layer(scene, rejoined(items[a:b]), names, local)
    cost = lambda a, b: size(reduced(wrap(build(a, b)), steps))
    out, a = [], 0
    while a < len(items):
        if not budget or cost(a, len(items)) <= budget:
            b = len(items)
        else:
            lo, hi = a + 1, len(items)
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if cost(a, mid) <= budget:
                    lo = mid
                else:
                    hi = mid - 1
            b = lo
        flat = build(a, b)
        seam = b < len(items) and items[b].get("src") is not None and items[b - 1].get("src") == items[b]["src"]
        out.append((reduced(wrap(flat), steps), reduced(flat, steps), seam))
        a = b
    return out


def one_layer(scene, wrap, lean=True, steps=LOSSLESS):
    """The one Svg the app is handed: lossless, else lossless and lean, else refused.
    Returns (file text, uncentered layer, lean used, problems)."""
    for lean_now in (False, True) if lean else (False,):
        sc = dict(scene, items=[it for it in scene["items"] if not (lean_now and lean_drops(it))])
        text, flat, _ = pack(sc, wrap, None, steps)[0]
        problems = check(text)
        if not problems:
            return text, flat, lean_now, []
    return text, flat, lean_now, ["the scene does not fit one Svg%s: %s" % (", lossless or lean" if lean else "", p) for p in problems]


LINKED = ("clipPath", "mask", "pattern", "marker")


def structure(root):
    """Tag depth, clip paths, masks, patterns and markers together, <use> tags and ids, as the app counts them."""
    count, ids, deep, stack = {}, 0, 0, [(root, 1)]
    while stack:
        el, d = stack.pop()
        deep = max(deep, d)
        tag = el.tag.rsplit("}", 1)[-1]
        count[tag] = count.get(tag, 0) + 1
        ids += "id" in el.attrib
        stack.extend((c, d + 1) for c in el)
    linked = sum(count.get(k, 0) for k in LINKED)
    return {"depth": deep, "linked": linked, "use": count.get("use", 0), "ids": ids,
            "product": deep * min(linked + count.get("use", 0), ids)}


def check(svg):
    """The app's rules for a scene: refuse rather than hand it something it drops in silence."""
    problems = []
    if escaped(svg) > MAX:
        problems.append("%d escaped characters, over %d" % (escaped(svg), MAX))
    again = REWRITTEN_COUNT(rewritten(svg))
    if again > MAX:
        problems.append("%d characters once the app writes it out again, over %d" % (again, MAX))
    for i in re.findall(r"\bid='([^']*)'", svg) + re.findall(r'\bid="([^"]*)"', svg):
        if "-" not in i:
            problems.append("id %r has no hyphen" % i)
    for bad in ("@media", "shape-rendering", "<animate", "<set", "@keyframes", "animation"):
        if bad in svg:
            problems.append("contains %s" % bad)
    for style in re.findall(r"<style>(.*?)</style>", svg, re.S):
        if "\\" in style:
            problems.append("backslash in <style>")
    if len(re.findall(r"<style", svg)) > 1:
        problems.append("more than one <style>")
    for u in re.findall(r"url\(([^)]*)\)", svg):
        if not u.startswith("#"):
            problems.append("url(%s)" % u)
    for h in re.findall(r"\bhref\s*=\s*(?:'([^']*)'|\"([^\"]*)\")", svg):
        if not "".join(h).startswith("#"):
            problems.append("href %r is not a local #fragment" % "".join(h))
    for tag in re.findall(r"<[A-Za-z][^>]*>", svg):
        rest = re.sub(r"\s[\w:.-]+\s*=\s*(?:'[^']*'|\"[^\"]*\")", "", tag)
        if not re.fullmatch(r"<[\w:.-]+\s*/?>", rest):
            problems.append("an attribute without a quoted value in %s" % tag[:60])
            break
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as e:
        problems.append("not well-formed: %s" % e)
        return problems
    s = structure(root)
    if s["depth"] > 128:
        problems.append("%d levels of tags, over 128" % s["depth"])
    if s["linked"] > 256:
        problems.append("%d clip paths, masks, patterns and markers, over 256" % s["linked"])
    if s["product"] > 4096:
        problems.append("depth %d times %d links, over 4096" % (s["depth"], s["product"] // s["depth"]))
    return problems


def subpaths(d):
    return len(re.findall(r"[Mm]", d))


def painted(flat):
    """Subpaths an uncentered layer paints, counted from the file itself: a text counts one, a <use> what it
    draws, and a definition nothing until it is used."""
    css = rules(flat)
    root = ET.fromstring(flat)
    ns = "{http://www.w3.org/2000/svg}"
    byid = {el.get("id"): el for el in root.iter() if el.get("id")}

    def twice(el):
        rule = css.get(el.get("class"), "")
        return 2 if "fill:" in rule and "stroke:" in rule else 1

    def count(el, outer=None):
        tag = el.tag[len(ns):]
        if tag in ("defs", "clipPath", "style"):
            return 0
        if tag == "text":
            return 1
        if tag == "path":
            return subpaths(el.get("d")) * twice(outer if outer is not None else el)
        if tag == "use":
            ref = byid[el.get("href")[1:]]
            return count(ref, el) if ref.tag == ns + "path" else sum(count(c) for c in ref)
        return sum(count(c) for c in el)

    return count(root)


def centered(svg, w, h, stage=(1600, 1000), opacity=0.45):
    """The drawing in the middle of a wider stage, dimmed, so it sits behind the conversation."""
    sw, sh = stage
    head = re.match(r"<svg[^>]*>", svg).group(0)
    inner = svg.replace(head, "<svg x='%d' y='0' width='%d' height='%d' viewBox='0 0 %d %d'>"
                        % ((sw - w) // 2 + int(w / 2 - (MIDDLE or w / 2)), w, sh, w, h), 1)
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %d %d' preserveAspectRatio='xMidYMid slice'>"
            "<g opacity='%s'>%s</g></svg>" % (sw, sh, opacity, inner))


# 2026-12-06: this repository at 1.0.0 records to 240,000 escaped characters, and the app draws one Svg of 131,072
def lean_drops(it):
    a = it["a"]
    if it["tag"] == "text": return False
    stroked = a.get("fill") == "none"
    return stroked and (bool(it["clip"]) or a.get("stroke-width") == "2.1")


def capture(browser, path, w, h, dark, focus=None):
    name = path.stem
    pg = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1,
                          color_scheme="dark" if dark else "light")
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(path.as_uri() + "?bare=1" + ("&focus=" + urllib.parse.quote(focus) if focus else ""))
    pg.wait_for_timeout(400)
    pg.evaluate("() => { halos = () => {}; }")
    pg.add_script_tag(content=SVG_CTX)
    pg.evaluate("() => relayout()")
    scene = pg.evaluate("() => { const c = new SvgCtx(W, H), real = window.Path2D; window.Path2D = SvgPath;"
                        " try { drawBase(c); } finally { window.Path2D = real; } return {svg: c.svg(), list: c.list()}; }")
    canvas = pg.evaluate("() => BASE.toDataURL()")
    global MIDDLE
    MIDDLE = pg.evaluate("""() => { let a = 1e9, b = -1e9;
      for (const g of HITS) for (const x of g.t === 'l' ? [g.x] : [g.x1, g.x2]) { a = Math.min(a, x); b = Math.max(b, x); }
      return (a + b) / 2; }""")
    pg.close()
    if errs:
        raise SystemExit("%s: %s" % (name, errs[0]))
    return scene["svg"], scene["list"], canvas


def compare(browser, layers, canvas, w, h):
    """Differing pixels between the layers composited in order and the canvas, on alpha alone and on
    alpha or premultiplied colour, each at the same threshold."""
    if isinstance(layers, str):
        layers = [layers]
    pg = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    pg.set_content("<body style='margin:0'></body>")
    got = pg.evaluate("""async ([layers, png, w, h]) => {
      const load = s => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = s; });
      const grab = imgs => { const c = document.createElement('canvas'); c.width = w; c.height = h;
        const x = c.getContext('2d'); for (const img of imgs) x.drawImage(img, 0, 0, w, h); return x.getImageData(0, 0, w, h).data; };
      const svgs = []; for (const s of layers) svgs.push(await load('data:image/svg+xml;charset=utf-8,' + encodeURIComponent(s)));
      const a = grab(svgs), b = grab([await load(png)]);
      let alpha = 0, colour = 0, ink = 0;
      for (let i = 0; i < a.length; i += 4) {
        if (a[i + 3] > 8 || b[i + 3] > 8) ink++;
        const da = Math.abs(a[i + 3] - b[i + 3]) > 24;
        let dc = false;
        for (let k = 0; k < 3; k++) if (Math.abs(a[i + k] * a[i + 3] - b[i + k] * b[i + 3]) / 255 > 24) dc = true;
        if (da) alpha++;
        if (da || dc) colour++;
      }
      return {alpha, colour, ink};
    }""", [layers, canvas, w, h])
    pg.close()
    return got


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo", help="a repository path, a snapshot file (.json), or the name of a snapshot in lab/corpus")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--height", type=int, default=1000)
    ap.add_argument("--light", action="store_true")
    ap.add_argument("--center", type=float, metavar="OPACITY",
                    help="place the drawing in the middle of a 1600x1000 stage at this opacity")
    ap.add_argument("--budget", type=int, default=LAYER, help="escaped characters per layer before splitting")
    ap.add_argument("--focus", metavar="DIRECTORY", help="draw this directory alone, as a click on it would")
    ap.add_argument("--lean", action="store_true",
                    help="drop the lines drawn inside an organ and the halo round an untouched one, to fit a rich scene in one layer")
    ap.add_argument("--install", help="also write the one scene the store would write to this file: lossless, else lean, else none")
    ap.add_argument("--out", default=str(OUTCOMES / "backdrop"))
    args = ap.parse_args()
    out = pathlib.Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if (pathlib.Path(args.repo) / ".git").exists():
        name = pathlib.Path(args.repo).resolve().name
        html = subprocess.run([sys.executable, str(HERE.parents[1] / "plugin" / "server" / "tree_watch.py"),
                               "--repo", args.repo, "--static"], check=True, capture_output=True, text=True).stdout
        (out / "pages").mkdir(exist_ok=True)
        path = out / "pages" / (name + ".html")
        path.write_text(html, encoding="utf-8")
    elif args.repo.endswith(".json") and pathlib.Path(args.repo).is_file():
        name = pathlib.Path(args.repo).stem
        path = page_file(json.loads(pathlib.Path(args.repo).read_text(encoding="utf-8")), out / "pages", name)
    else:
        name = args.repo
        snap = dict(snapshots(args.repo)).get(args.repo)
        if snap is None:
            raise SystemExit("%s: neither a repository nor a snapshot in lab/corpus" % args.repo)
        path = page_file(snap, out / "pages", name)
    with launched() as browser:
        svg, scene, canvas = capture(browser, path, args.width, args.height, not args.light, args.focus)
        (out / (name + ".svg")).write_text(svg, encoding="utf-8")
        (out / (name + ".png")).write_bytes(base64.b64decode(canvas.split(",", 1)[1]))
        if args.lean:
            scene = dict(scene, items=[it for it in scene["items"] if not lean_drops(it)])
        wrap = (lambda s: centered(s, args.width, args.height, opacity=args.center)) if args.center else (lambda s: s)
        thin = False
        if args.install:
            text, flat, thin, refused = one_layer(scene, wrap)
            if thin:
                scene = dict(scene, items=[it for it in scene["items"] if not lean_drops(it)])
            layers = [(text, flat, False)]
        else:
            layers, refused = pack(scene, wrap, args.budget), []
        exact = compare(browser, svg, canvas, args.width, args.height)
        got = compare(browser, [flat for _, flat, _ in layers], canvas, args.width, args.height)
    dest = out / name
    dest.mkdir(exist_ok=True)
    for old in dest.glob("scene*.svg"):
        old.unlink()
    files = [dest / "scene.svg"] if len(layers) == 1 else [dest / ("scene-%d.svg" % (i + 1)) for i in range(len(layers))]
    if args.install and not refused:
        inst = pathlib.Path(args.install)
        files += [inst] if len(layers) == 1 else [inst.with_name("%s-%d%s" % (inst.stem, i + 1, inst.suffix))
                                                  for i in range(len(layers))]
    problems = list(refused)
    for i, f in enumerate(files if not refused else []):
        text = layers[i % len(layers)][0]
        f.write_text(text, encoding="utf-8")
        problems += ["%s: %s" % (f.name, p) for p in check(text)]
    recorded = sum(subpaths(it["d"]) if it["tag"] == "path" else 1 for it in scene["items"])
    kept = sum(painted(flat) for _, flat, _ in layers)
    seams = sum(1 for _, _, seam in layers if seam)
    pct = lambda n, d: 100 * n / max(1, d)
    print("%s: %d draw calls, %d subpaths recorded, %d painted (%d dropped); %d layer%s%s, escaped %s (limit %d, budget %d)"
          % (name, len(scene["items"]), recorded, kept, recorded - kept, len(layers), "" if len(layers) == 1 else "s",
             ", %d cut across layers" % seams if seams else "",
             " + ".join(str(escaped(t)) for t, _, _ in layers), MAX, args.budget)
          + ("; lean: the lines inside an organ dropped to fit one Svg" if thin else ""))
    print("  exact recording: alpha %d, alpha or colour %d of %d inked (%.2f%%, %.2f%%)"
          % (exact["alpha"], exact["colour"], exact["ink"], pct(exact["alpha"], exact["ink"]), pct(exact["colour"], exact["ink"])))
    print("  packed layers:   alpha %d, alpha or colour %d of %d inked (%.2f%%, %.2f%%)"
          % (got["alpha"], got["colour"], got["ink"], pct(got["alpha"], got["ink"]), pct(got["colour"], got["ink"])))
    print("  wrote " + (", ".join(str(f) for f in files) if not refused else "nothing"))
    if problems or kept != recorded:
        sys.exit("\n".join(problems + (["%d subpaths lost in packing" % (recorded - kept)] if kept != recorded else [])))


if __name__ == "__main__":
    main()
