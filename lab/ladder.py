"""The Stage C ladder: one hue, fixed lightness, chroma alone carrying a state bin.

    python3 lab/ladder.py                 the ladder for both themes, and the distance between steps
    python3 lab/ladder.py --steps 3
    python3 lab/ladder.py --recipes       one workbench recipe per step, as JSON
    python3 lab/ladder.py --write         the same, as lab/strategies/state_chroma_<k>/strategy.json
    python3 lab/ladder.py --bark          how far apart the brand colours of the major technologies sit, in dE2000

The settled table says what colour may do if it does anything at all: one hue with a magnitude,
fixed lightness, chroma only, three to four steps at least three just-noticeable differences
apart, on canopy mass only. This builds that ladder from the product's own tokens and measures
it rather than asserting it.

  hue        the hue of the product's `added` green in OKLCH, the one hue the drawing already
             spends on life
  lightness  the OKLab lightness of the product's `frozen` token, per theme, so step 0 is the
             achromatic canopy the product draws today and the ladder never touches lightness
  chroma     step k of K sits at k/(K-1) of the largest chroma the sRGB gamut holds at that
             lightness and hue, found by bisection
  distance   CIEDE2000 between neighbouring steps, in CIELAB under D65. dE2000 was scaled so
             that 1.0 is about one just-noticeable difference, so "three JND" reads as
             dE2000 >= 3.0 between neighbours

Predicted before the run (2026-10-07): four steps clear 3.0 in both themes, neighbours five to
nine dE2000 apart, the dark theme's steps closer together than the light theme's because the
gamut is narrower at its lightness.

Why chroma and not hue: A1 ranks hue and saturation last for decoding a quantity, and the plan
accepts that cost for a three-to-four-level state read on canopy mass. What it cannot accept is
lightness variation, which the identity band rides on ("a constant hue is harmless but its
lightness is not"). Thin limbs stay out of it: below about twenty arc minutes a field falls
into small-field tritanopia and the chroma is not seen anyway.

The bark (Niv's word, 2026-10-08, twice): a limb takes the colour of its main technology, and
the colour is the one developers already know it by, GitHub's language colour. Six botanical
tints were tried first and read as nothing. `--bark` reads each technology's `bg` from the page's BADGE registry and
measures the pairwise CIEDE2000 of the twelve most common technologies, as shown on the light
theme. There is no bar to pass: the brands are given, and where two sit close the Made-of card
names them. Pre-registered expectation: at least three of the 66 pairs fall under 8.0, the
closest Python against TypeScript, two blues, near 5.
"""

import argparse, json, math, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGE = ROOT / "plugin" / "server" / "tree_watch.html"
STRATEGIES = ROOT / "lab" / "strategies"
JND = 1.0
NEEDED = 3 * JND

# ---------------------------------------------------------------- colour spaces

def parse_hex(h):
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", h.strip())
    if not m:
        raise ValueError("not a six-digit hex colour: %r" % h)
    n = int(m.group(1), 16)
    return ((n >> 16) & 255) / 255.0, ((n >> 8) & 255) / 255.0, (n & 255) / 255.0

def to_hex(rgb):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(c * 255))) for c in rgb)

def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def delin(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055

def oklab(rgb):
    """sRGB (0..1) to OKLab, Ottosson's matrices."""
    r, g, b = (lin(c) for c in rgb)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)

def oklab_to_linear(lab):
    L, a, b = lab
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)

def oklch(rgb):
    L, a, b = oklab(rgb)
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360

def from_oklch(L, C, h):
    """sRGB (0..1) from OKLCH, or None when the colour falls outside the gamut."""
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    out = oklab_to_linear((L, a, b))
    if any(c < -1e-6 or c > 1 + 1e-6 for c in out):
        return None
    return tuple(delin(min(1.0, max(0.0, c))) for c in out)

def max_chroma(L, h, lo=0.0, hi=0.5):
    """The largest chroma the sRGB gamut holds at this lightness and hue, by bisection."""
    for _ in range(40):
        mid = (lo + hi) / 2
        if from_oklch(L, mid, h) is None:
            hi = mid
        else:
            lo = mid
    return lo

def cielab(rgb):
    """sRGB (0..1) to CIELAB under D65."""
    r, g, b = (lin(c) for c in rgb)
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = (0.2126729 * r + 0.7151522 * g + 0.0721750 * b) / 1.0
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > (6 / 29) ** 3 else t / (3 * (6 / 29) ** 2) + 4 / 29
    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)

def de2000(one, two):
    """CIEDE2000 between two CIELAB colours (Sharma, Wu & Dalal 2005)."""
    L1, a1, b1 = one
    L2, a2, b2 = two
    rad, deg = math.radians, math.degrees
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2)
    Cm = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cm ** 7 / (Cm ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = deg(math.atan2(b1, a1p)) % 360 if (a1p or b1) else 0.0
    h2p = deg(math.atan2(b2, a2p)) % 360 if (a2p or b2) else 0.0
    dLp, dCp = L2 - L1, C2p - C1p
    if C1p * C2p == 0:
        dhp = 0.0
    elif abs(h2p - h1p) <= 180:
        dhp = h2p - h1p
    elif h2p - h1p > 180:
        dhp = h2p - h1p - 360
    else:
        dhp = h2p - h1p + 360
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(rad(dhp / 2))
    Lpm, Cpm = (L1 + L2) / 2, (C1p + C2p) / 2
    if C1p * C2p == 0:
        hpm = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hpm = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        hpm = (h1p + h2p + 360) / 2
    else:
        hpm = (h1p + h2p - 360) / 2
    T = (1 - 0.17 * math.cos(rad(hpm - 30)) + 0.24 * math.cos(rad(2 * hpm))
         + 0.32 * math.cos(rad(3 * hpm + 6)) - 0.20 * math.cos(rad(4 * hpm - 63)))
    dtheta = 30 * math.exp(-((hpm - 275) / 25) ** 2)
    RC = 2 * math.sqrt(Cpm ** 7 / (Cpm ** 7 + 25 ** 7))
    SL = 1 + 0.015 * (Lpm - 50) ** 2 / math.sqrt(20 + (Lpm - 50) ** 2)
    SC, SH = 1 + 0.045 * Cpm, 1 + 0.015 * Cpm * T
    RT = -math.sin(rad(2 * dtheta)) * RC
    return math.sqrt((dLp / SL) ** 2 + (dCp / SC) ** 2 + (dHp / SH) ** 2
                     + RT * (dCp / SC) * (dHp / SH))

def distance(hex_a, hex_b):
    return de2000(cielab(parse_hex(hex_a)), cielab(parse_hex(hex_b)))

# ---------------------------------------------------------------- the product's tokens

def tokens(page_text=None):
    """The `frozen` and `added` tokens per theme, read from the product page's own :root lines."""
    text = page_text if page_text is not None else PAGE.read_text(encoding="utf-8")
    out = {}
    for theme, rx in (("light", r"^:root\{([^}]*)\}"), ("dark", r':root\[data-theme="dark"\]\{([^}]*)\}')):
        m = re.search(rx, text, re.M)
        if not m:
            raise SystemExit("tree_watch.html carries no %s :root block" % theme)
        found = dict(re.findall(r"--([a-z]+):(#[0-9a-fA-F]{6})", m.group(1)))
        if "frozen" not in found or "added" not in found:
            raise SystemExit("the %s theme lacks a frozen or an added token" % theme)
        out[theme] = {"frozen": found["frozen"], "added": found["added"]}
    return out

def all_tokens(page_text=None):
    """Every colour token per theme, from the product page's own :root lines."""
    text = page_text if page_text is not None else PAGE.read_text(encoding="utf-8")
    out = {}
    for theme, rx in (("light", r"^:root\{([^}]*)\}"), ("dark", r':root\[data-theme="dark"\]\{([^}]*)\}')):
        m = re.search(rx, text, re.M)
        if not m:
            raise SystemExit("tree_watch.html carries no %s :root block" % theme)
        out[theme] = dict(re.findall(r"--([a-z-]+):(#[0-9a-fA-F]{6})", m.group(1)))
    return out

MAJOR = ("Python", "JavaScript", "TypeScript", "C", "C++", "Rust", "Go", "Java", "Kotlin", "C#", "Swift", "Ruby")
CLOSE = 8.0

def brands(page_text=None):
    """The brand colours as the page's BADGE registry carries them: technology name to its bg hex."""
    text = page_text if page_text is not None else PAGE.read_text(encoding="utf-8")
    m = re.search(r"const BADGE=\{(.*?)\};", text, re.S)
    if not m:
        raise SystemExit("tree_watch.html carries no BADGE registry")
    found = re.findall(r"(?:'([^']+)'|([A-Za-z][A-Za-z0-9#+]*)):R\('[a-z]+','[a-z]+','(#[0-9a-fA-F]{6})'", m.group(1))
    return {quoted or bare: bg for quoted, bare, bg in found}

def bark():
    found = brands()
    missing = [k for k in MAJOR if k not in found]
    if missing:
        raise SystemExit("the page's BADGE registry lacks %s" % ", ".join(missing))
    print("%-11s" % "" + "".join("%7s" % k[:6] for k in MAJOR))
    pairs = []
    for a in MAJOR:
        row = []
        for b in MAJOR:
            if a == b:
                row.append("%7s" % "-")
            else:
                d = distance(found[a], found[b])
                row.append("%7.1f" % d)
                if MAJOR.index(a) < MAJOR.index(b):
                    pairs.append((d, a, b))
        print("%-11s%s" % (a, "".join(row)))
    pairs.sort()
    close = [p for p in pairs if p[0] < CLOSE]
    print("\n%d of %d pairs under %.1f dE2000: %s" % (len(close), len(pairs), CLOSE,
          ", ".join("%s/%s %.1f" % (a, b, d) for d, a, b in close) or "none"))
    print("BADGE  closest pair %s / %s at %.1f dE2000; the brands are given, and the Made-of card names them where they sit close"
          % (pairs[0][1], pairs[0][2], pairs[0][0]))

# ---------------------------------------------------------------- the ladder

def ladder(frozen_hex, added_hex, steps=4):
    """Chroma steps at the frozen token's lightness and the added token's hue, step 0 achromatic."""
    L = oklch(parse_hex(frozen_hex))[0]
    hue = oklch(parse_hex(added_hex))[2]
    top = max_chroma(L, hue)
    out = []
    for k in range(steps):
        C = top * k / (steps - 1)
        rgb = from_oklch(L, C, hue)
        if rgb is None:
            raise SystemExit("step %d left the gamut at chroma %.3f" % (k, C))
        out.append({"step": k, "L": round(L, 4), "C": round(C, 4), "h": round(hue, 1), "hex": to_hex(rgb)})
    return out

def spacing(rungs):
    return [distance(a["hex"], b["hex"]) for a, b in zip(rungs, rungs[1:])]

def build(steps=4, page_text=None):
    toks = tokens(page_text)
    return {theme: ladder(t["frozen"], t["added"], steps) for theme, t in toks.items()}, toks

def recipes(ladders):
    steps = len(next(iter(ladders.values())))
    return [{"colors": {theme: {"frozen": rungs[k]["hex"]} for theme, rungs in ladders.items()}}
            for k in range(steps)]

def write_strategies(ladders):
    steps = len(next(iter(ladders.values())))
    for k, recipe in enumerate(recipes(ladders)):
        where = STRATEGIES / ("state_chroma_%d" % k)
        where.mkdir(parents=True, exist_ok=True)
        doc = {"title": "State chroma %d of %d" % (k, steps - 1),
               "hypothesis": "Canopy mass at step %d of a chroma-only ladder reads as a state level "
                             "against its neighbours without touching the lightness identity rides on." % k,
               "recipe": recipe}
        (where / "strategy.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
        print("wrote", where.relative_to(ROOT))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=4)
    ap.add_argument("--recipes", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--bark", action="store_true")
    args = ap.parse_args()
    if args.bark:
        bark()
        return
    if args.steps < 3 or args.steps > 4:
        raise SystemExit("the settled table says three or four steps")
    ladders, toks = build(args.steps)
    if args.recipes:
        print(json.dumps(recipes(ladders), indent=1))
        return
    if args.write:
        write_strategies(ladders)
        return
    worst = None
    for theme, rungs in ladders.items():
        t = toks[theme]
        fz = oklch(parse_hex(t["frozen"]))
        print("%s  frozen %s (L %.3f, C %.3f)  added %s (hue %.0f)" % (theme, t["frozen"], fz[0], fz[1], t["added"], rungs[0]["h"]))
        print("  %-5s%-9s%8s%8s%12s" % ("step", "hex", "L", "C", "dE2000 up"))
        gaps = spacing(rungs)
        for k, r in enumerate(rungs):
            up = ("%12.2f" % gaps[k]) if k < len(gaps) else ""
            print("  %-5d%-9s%8.3f%8.3f%s" % (r["step"], r["hex"], r["L"], r["C"], up))
        low = min(gaps)
        worst = low if worst is None else min(worst, low)
        print("  closest neighbours %.2f dE2000, needed %.1f  ->  %s\n" % (low, NEEDED, "ok" if low >= NEEDED else "SHORT"))
    print("LADDER  %d steps, closest neighbours over both themes %.2f dE2000  ->  %s"
          % (args.steps, worst, "holds" if worst >= NEEDED else "does not hold"))

if __name__ == "__main__":
    main()
