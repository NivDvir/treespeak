"""The coarser tiers of a drawn list, for a scene too large for the app at full detail.

    full     the list as drawn
    pixel    the lean list with path coordinates and translations on whole pixels, rotations in whole
             degrees and the linear part of a matrix to 3 decimals
    coarse   pixel, and inside each leaf the items drawn under a clip (a two-tone leaf's second half, the veil) dropped

`pixel` and `coarse` work on the lean list, as `capture.lean_drops` leaves it; every function returns a new list.
"""

import re

import capture

TIERS = ("full", "pixel", "coarse")
NUM = re.compile(r"-?\d+(?:\.\d+)?(?:e-?\d+)?")
TRANSLATE = re.compile(r"translate\(([^)]*)\)")
MATRIX = re.compile(r"matrix\(([^)]*)\)")
ROTATE = re.compile(r"rotate\(([^)]*)\)")


def args(s):
    return s.replace(",", " ").split()


def whole(v):
    # 2026-12-19: Python's round, halves to even, is what the reference scenes were made with
    return "%d" % round(float(v))


def fixed(v, places):
    s = ("%.*f" % (places, float(v))).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def whole_path(d):
    """Every number of absolute path data on a whole pixel."""
    return NUM.sub(lambda m: whole(m.group(0)), d)


def whole_translation(t):
    """Translations, and a matrix's translation, on whole pixels."""
    if not t:
        return t
    t = TRANSLATE.sub(lambda m: "translate(%s)" % " ".join(whole(x) for x in args(m.group(1))), t)

    def matrix(m):
        v = args(m.group(1))
        v[4], v[5] = whole(v[4]), whole(v[5])
        return "matrix(%s)" % " ".join(v)

    return MATRIX.sub(matrix, t)


def turned(t):
    """Rotations in whole degrees and a matrix's linear part to 3 decimals."""
    if not t:
        return t

    def rotate(m):
        v = args(m.group(1))
        return "rotate(%s)" % " ".join([whole(v[0])] + v[1:])

    def matrix(m):
        v = args(m.group(1))
        v[:4] = [fixed(x, 3) for x in v[:4]]
        return "matrix(%s)" % " ".join(v)

    return MATRIX.sub(matrix, ROTATE.sub(rotate, t))


def lean(scene):
    return dict(scene, items=[it for it in scene["items"] if not capture.lean_drops(it)])


def leaves(items):
    """Index runs of two or more consecutive items under one transform, with no text among them: the leaves."""
    out, run = [], []
    for n, it in enumerate(items):
        if run and it["t"] and it["t"] == items[run[-1]]["t"]:
            run.append(n)
            continue
        if len(run) >= 2:
            out.append(run)
        run = [n] if it["t"] else []
    if len(run) >= 2:
        out.append(run)
    return [r for r in out if not any(items[n]["tag"] == "text" for n in r)]


def unveiled(scene):
    """Inside each leaf, the items drawn under a clip dropped."""
    items = scene["items"]
    drop = {n for r in leaves(items) for n in r if items[n]["clip"]}
    return dict(scene, items=[it for n, it in enumerate(items) if n not in drop])


def on_pixels(scene):
    items = [dict(it, t=turned(whole_translation(it["t"])), **({"d": whole_path(it["d"])} if it["tag"] == "path" else {}))
             for it in scene["items"]]
    clips = {k: dict(c, d=whole_path(c["d"]), t=turned(whole_translation(c["t"]))) for k, c in scene["clips"].items()}
    return dict(scene, items=items, clips=clips)


def pixel(scene):
    return on_pixels(lean(scene))


def coarse(scene):
    return on_pixels(unveiled(lean(scene)))


def at(tier, scene):
    return {"full": lambda s: s, "pixel": pixel, "coarse": coarse}[tier](scene)
