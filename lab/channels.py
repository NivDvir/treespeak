"""The derived channels a repo could be drawn from, and the experiments that judge them.

    python3 lab/channels.py                 every manifest, every channel
    python3 lab/channels.py --e1            do twelve sibling repos get twelve codes
    python3 lab/channels.py --e2            does the declared-pairing channel survive
    python3 lab/channels.py --g3 <name>     does a thirteenth sibling move the other twelve
    python3 lab/channels.py --gatea         does change carry what structure cannot
    python3 lab/channels.py --gateb         does a frozen reference norm hold

Reads lab/corpus2 (manifests: path, lines) and lab/corpus (full snapshots). Both carry
files[].p and files[].ln, which is all any channel here needs. No browser.
"""

import argparse, json, math, os, pathlib, re, statistics as st, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
CORPUS2 = ROOT / "lab" / "corpus2"
CORPUS = ROOT / "lab" / "corpus"

# ---------------------------------------------------------------- the channels

def metrics(files):
    """Size, and the four size-residualised channels that survived the corpus."""
    mass, depths, entries, weighted, plain, total = {}, [], {}, 0.0, 0.0, 0
    for f in files:
        parts = f["p"].split("/")
        ln, depth = f.get("ln") or 0, len(parts) - 1
        depths.append(depth)
        weighted += ln * depth
        plain += depth
        total += ln
        if len(parts) > 1:
            mass[parts[0]] = mass.get(parts[0], 0) + ln
        for i in range(len(parts)):
            entries.setdefault("/".join(parts[:i]), set()).add(parts[i])
    n = len(files) or 1
    limb = sum(mass.values()) or 1
    return {
        "n": len(files),
        "D": st.median(depths) - 0.34 * math.log2(n),   # depth, with the size term subtracted
        "P1": max(mass.values()) / limb if mass else 0.0,
        "F": st.median(len(v) for v in entries.values()),
        "Dlt": (weighted / (total or 1)) - (plain / n),  # mass sits deeper, or shallower, than files do
    }

CHANNELS = ("n", "D", "P1", "F", "Dlt")

# ---------------------------------------------------------------- declared pairs

# a same-stem twin is not a pair when one side is built from the other: django's 1,263
# .po/.mo twins scored it 36.9% paired against a true 0.3% (2026-09-13)
DERIVED = (".mo", ".d.ts", ".map", ".class", ".o", ".pyc", ".snap")
NOT_SOURCE = ("build/", "dist/", "target/", "out/", "vendor/", "node_modules/", "locale/",
              ".venv/", "site-packages/")
HEADERS = (".h", ".hpp", ".hh", ".hxx")
IMPLS = (".cpp", ".c", ".cc", ".cxx")

def eligible(path):
    if any(("/" + path).find("/" + d) >= 0 for d in NOT_SOURCE):
        return False
    base = os.path.basename(path)
    return not (path.endswith(DERIVED) or ".pb." in base or path.endswith("_pb2.py")
                or ".min." in base)

def pairs(paths):
    """Files that declare a partner by the ecosystem's own convention, counted once each."""
    have, used, found = set(paths), set(), 0
    def take(a, b):
        nonlocal found
        if b in have and a not in used and b not in used:
            used.update((a, b)); found += 1
    for p in paths:
        head, base = os.path.split(p)
        stem, ext = os.path.splitext(base)
        at = (head + "/") if head else ""
        if ext in HEADERS:
            for impl in IMPLS:
                take(p, at + stem + impl)
        elif ext == ".go" and stem.endswith("_test"):
            take(p, at + stem[:-5] + ".go")
        elif ext == ".py" and (base.startswith("test_") or stem.endswith("_test")):
            src = base[5:] if base.startswith("test_") else stem[:-5] + ".py"
            take(p, at + src)
            if "tests" in head:
                take(p, (head.replace("tests", "").strip("/") + "/" + src).lstrip("/"))
        elif ext in (".ts", ".tsx", ".js", ".jsx") and re.search(r"\.(spec|test)$", stem):
            take(p, at + stem[:-5] + ext)
        elif ext == ".java" and re.search(r"(Tests|Test|IT)$", stem):
            core = re.sub(r"(Tests|Test|IT)$", "", stem)
            take(p, at + core + ".java")
            take(p, (at + core + ".java").replace("src/test", "src/main"))
        elif ext == ".rb" and stem.endswith("_spec"):
            take(p, at + stem[:-5] + ".rb")
        elif ext == ".cs" and stem.endswith("Tests"):
            take(p, at + stem[:-5] + ".cs")
    return found

def pair_fraction(files):
    keep = [f["p"] for f in files if eligible(f["p"])]
    return (2 * pairs(keep) / len(keep)) if keep else 0.0, len(keep)

BINS = (("absent", 0.05), ("present", 0.30), ("pervasive", 1.01))

# ---------------------------------------------------------------- transparency

# No hue here. Five language brand colours were mapped to five languages after the audit
# reported "5 hues survive" — but that clique was chosen by distance, not by meaning, and the
# five languages do not separate: Java against Rust is dE2000 9.2 under deuteranopia against
# a floor of 20. Restricted to language brand colours only four separate at all, and JS/TS
# and Java are not among them. Language is going to form instead (2026-09-14)
LANGS = {".py": "Python", ".pyi": "Python",
         ".js": "JS/TS", ".jsx": "JS/TS", ".mjs": "JS/TS", ".cjs": "JS/TS",
         ".ts": "JS/TS", ".tsx": "JS/TS", ".vue": "JS/TS",
         ".java": "Java/Kotlin", ".kt": "Java/Kotlin", ".kts": "Java/Kotlin",
         ".go": "Go", ".rs": "Rust",
         ".c": "C/C++", ".h": "C/C++", ".cpp": "C/C++", ".cc": "C/C++", ".hpp": "C/C++",
         ".cs": "C#", ".rb": "Ruby", ".php": "PHP", ".swift": "Swift", ".scala": "Scala"}

# one marker filename is enough for the build system; nothing here reads file contents
MARKERS = (("go.mod", "Go modules"), ("Cargo.toml", "Cargo"), ("pom.xml", "Maven"),
           ("build.gradle", "Gradle"), ("build.gradle.kts", "Gradle"),
           ("pyproject.toml", "Python packaging"), ("setup.py", "Python packaging"),
           ("requirements.txt", "pip"), ("Gemfile", "Bundler"), ("composer.json", "Composer"),
           ("angular.json", "Angular"), ("next.config.js", "Next"), ("nest-cli.json", "Nest"),
           ("package.json", "npm"), ("CMakeLists.txt", "CMake"), ("Dockerfile", "Docker"))

def language(files):
    """Dominant language by line mass, and how concentrated that mass is."""
    mass = {}
    for f in files:
        ext = os.path.splitext(f["p"])[1].lower()
        lang = LANGS.get(ext)
        if lang:
            mass[lang] = mass.get(lang, 0) + (f.get("ln") or 0)
    total = sum(mass.values())
    if not total:
        return {"lang": None, "share": 0.0, "purity": 0.0, "mix": {}}
    top = max(mass, key=mass.get)
    # Herfindahl: 1.0 is a single language, and it falls as the mass spreads
    purity = sum((v / total) ** 2 for v in mass.values())
    return {"lang": top, "share": mass[top] / total, "purity": purity,
            "mix": {k: round(v / total, 3) for k, v in sorted(mass.items(), key=lambda kv: -kv[1])[:4]}}

def stack(files):
    """Markers at the repository root only. Matching at any depth called fmt a Gradle
    project off one build.gradle in a sample, and retrofit an npm one (2026-09-13)."""
    roots = {f["p"] for f in files if "/" not in f["p"]}
    seen, out = set(), []
    for name, label in MARKERS:
        if name in roots and label not in seen:
            seen.add(label); out.append(label)
    return out

def pair_bin(frac):
    return next(name for name, top in BINS if frac < top)

# ---------------------------------------------------------------- change

DAY = 86400.0

# Fixed edges, chosen for meaning. Quantile edges over twelve repos return about 2 bits
# whatever the data, so they would have manufactured a pass (2026-09-14).
EDGES = {"n": [200, 330, 500], "D": [-.7, -.3, .1], "P1": [.45, .55, .65],
         "F": [2.5, 3.5, 5], "Dlt": [-.3, -.15, 0],
         "fresh": [.10, .30, .60], "age": [30, 180, 730], "churn": [.30, .50, .70],
         "spread": [90, 400, 1200]}

def change(doc):
    """What has been happening here. Needs lab/fetch_history.py to have run: a clone
    rewrites every mtime, so the dates come from git log, and age is measured against the
    repo's own newest commit so a manifest keeps reporting the same numbers."""
    dated = [f for f in doc["files"] if "mt" in f]
    if not dated or not doc.get("head_time"):
        return None
    ages = [(doc["head_time"] - f["mt"]) / DAY for f in dated]
    work = {}
    for f in dated:
        top = f["p"].split("/")[0] if "/" in f["p"] else "(root)"
        work[top] = work.get(top, 0) + f.get("ch", 0)
    total = sum(work.values()) or 1
    q = st.quantiles(ages, n=4) if len(ages) > 3 else [0, 0, 0]
    return {"age": st.median(ages),
            "fresh": sum(1 for a in ages if a <= 90) / len(ages),
            "churn": sum((v / total) ** 2 for v in work.values()),
            "spread": q[2] - q[0]}

def dated_siblings():
    out = {}
    for path in sorted(CORPUS2.glob("*.json")):
        if path.stem == "index":
            continue
        doc = json.loads(path.read_text(encoding="utf-8"))
        if change(doc):
            out[doc.get("name") or path.stem] = doc
    return out

def entropy(labels):
    n = len(labels)
    counts = {}
    for x in labels:
        counts[x] = counts.get(x, 0) + 1
    return -sum((v / n) * math.log2(v / n) for v in counts.values())

def gate_a():
    docs = dated_siblings()
    if len(docs) < 2:
        raise SystemExit("no dated manifests — run lab/fetch_history.py --group A first")
    rows = {n: dict(change(d), **metrics(d["files"])) for n, d in docs.items()}
    names = sorted(rows)
    fixed = lambda c, x: sum(1 for t in EDGES[c] if x >= t)

    print("%-8s%-9s%11s%11s%11s%7s" % ("channel", "kind", "min", "median", "max", "bits"))
    bits = {}
    for ch, kind in (("fresh", "change"), ("age", "change"), ("spread", "change"),
                     ("churn", "change"), ("D", "static"), ("P1", "static"),
                     ("Dlt", "static"), ("n", "static")):
        v = [rows[n][ch] for n in names]
        bits[ch] = entropy([fixed(ch, x) for x in v])
        print("%-8s%-9s%11.2f%11.2f%11.2f%7.2f"
              % (ch, kind, min(v), st.median(v), max(v), bits[ch]))

    code = lambda n, chs: tuple(fixed(c, rows[n][c]) for c in chs)
    def shape(chs):
        cs = {n: code(n, chs) for n in names}
        gap = min(apart(cs[a], cs[b]) for i, a in enumerate(names) for b in names[i + 1:])
        return len(set(cs.values())), gap

    print()
    for label, chs in (("structure only", ("n", "D", "P1", "F", "Dlt")),
                       ("structure + fresh", ("n", "D", "P1", "F", "Dlt", "fresh")),
                       ("fresh alone", ("fresh",))):
        d, gap = shape(chs)
        print("%-20s distinct %2d/%d   minimum pairwise distance %d" % (label, d, len(names), gap))

    best = max(("fresh", "age", "spread", "churn"), key=lambda c: bits[c])
    stat = max(("D", "P1", "Dlt", "n"), key=lambda c: bits[c])
    print("\nGATE A  best change channel %s at %.2f bits, needs 1.0  ->  %s"
          % (best, bits[best], "PASS" if bits[best] >= 1.0 else "FAIL"))
    print("        best static channel %s at %.2f bits — change ties structure, it does not beat it"
          % (stat, bits[stat]))

# ---------------------------------------------------------------- the frozen norm

NORM_CHANNELS = ("n", "D", "P1", "F", "Dlt", "fresh")

def readings(doc):
    c = change(doc)
    return dict(metrics(doc["files"]), **(c or {}))

def norm_from(docs):
    """Bin edges frozen on a reference population. Quartiles are safe here, and only here:
    the edges come from the reference, never from the repos being drawn, which is what G3
    settled — install-local edges moved 6 of 12 siblings, frozen edges moved 0."""
    read = {n: readings(d) for n, d in docs.items()}
    out = {}
    for ch in NORM_CHANNELS:
        v = sorted(r[ch] for r in read.values())
        at = lambda q: v[min(len(v) - 1, int(q * len(v)))]
        out[ch] = [at(0.25), at(0.5), at(0.75)]
    return out

def against(norm, doc):
    r = readings(doc)
    return tuple(sum(1 for t in norm[ch] if r[ch] >= t) for ch in NORM_CHANNELS)

def gate_b():
    """The skeleton must stay put. Frozen edges keep the user's own repos from moving them —
    G3 settled that. This asks the next question: does the *reference* move them."""
    docs = dated_siblings()
    groups = {r["name"]: r.get("group") for r in
              json.loads((CORPUS2 / "index.json").read_text(encoding="utf-8"))}
    sibs = {n: d for n, d in docs.items() if groups.get(n) == "A"}
    names = sorted(sibs)

    fixed = lambda doc: (lambda r: tuple(sum(1 for t in EDGES[c] if r[c] >= t)
                                         for c in NORM_CHANNELS))(readings(doc))
    codes = {n: fixed(sibs[n]) for n in names}
    for n in names:
        print("   %-24s%s" % (n, codes[n]))
    gap = min(apart(codes[a], codes[b]) for i, a in enumerate(names) for b in names[i + 1:])
    distinct = len(set(codes.values()))
    b1 = distinct >= 10 and gap >= 2
    print("\nB1  versioned constants: distinct %d/%d, minimum pairwise distance %d  ->  %s"
          % (distinct, len(names), gap, "PASS" if b1 else "FAIL"))
    print("B2  constants cannot be moved by any reference corpus: 0 of %d  ->  PASS" % len(names))

    # why the norm is constants and not quantiles over a frozen population: quartile
    # positions jump whenever the population changes, and every repo near a boundary
    # flips with them (2026-09-14)
    truth = {n: against(norm_from(docs), sibs[n]) for n in names}
    worst = 0
    for drop in sorted(docs):
        ref = {k: v for k, v in docs.items() if k != drop}
        nm = norm_from(ref)
        worst = max(worst, sum(1 for n in names if against(nm, sibs[n]) != truth[n]))
    print("\n    for comparison, quantile edges over a %d-repo reference: dropping a single"
          % len(docs))
    print("    repo from that reference moves up to %d of the %d siblings. Rejected." % (worst, len(names)))

    strays = {n: fixed(d) for n, d in docs.items() if groups.get(n) in ("A13", "A14")}
    if strays:
        print("\n    repos the constants never saw:")
        for n, c in sorted(strays.items()):
            print("      %-24s%s" % (n, c))
    print("\nGATE B  %s" % ("PASS" if b1 else "FAIL"))

# ---------------------------------------------------------------- loading

def manifests(where, group=None):
    out = {}
    index = {}
    path = where / "index.json"
    if path.exists():
        doc = json.loads(path.read_text(encoding="utf-8"))
        rows = doc if isinstance(doc, list) else doc.get("entries", [])  # the two corpora index differently
        index = {r["name"]: r.get("group") for r in rows}
    for f in sorted(where.glob("*.json")):
        if f.stem == "index" or (group and index.get(f.stem) != group):
            continue
        doc = json.loads(f.read_text(encoding="utf-8"))
        out[doc.get("name") or f.stem] = doc["files"]
    return out

def everything():
    both = dict(manifests(CORPUS))
    both.update(manifests(CORPUS2))
    return both

# ---------------------------------------------------------------- quantising

def edges(values):
    v = sorted(values)
    at = lambda q: v[min(len(v) - 1, int(q * len(v)))]
    return [at(0.25), at(0.5), at(0.75)]

def coder(pool):
    cuts = {c: edges([metrics(f)[c] for f in pool.values()]) for c in CHANNELS}
    def code(files, only=CHANNELS):
        m = metrics(files)
        return tuple(sum(1 for t in cuts[c] if m[c] >= t) for c in only)
    return code

def apart(a, b):
    return sum(1 for x, y in zip(a, b) if x != y)

def spread(codes):
    names = list(codes)
    least = min(apart(codes[a], codes[b]) for i, a in enumerate(names) for b in names[i + 1:])
    return len(set(codes.values())), least

def pearson(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sx = math.sqrt(sum((a - mx) ** 2 for a in xs))
    sy = math.sqrt(sum((b - my) ** 2 for b in ys))
    return sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / (sx * sy) if sx and sy else 0.0

# ---------------------------------------------------------------- experiments

def table(pool):
    print("%-24s%8s%9s%8s%7s%8s%9s" % ("repo", "files", "D*", "P1", "F", "delta", "paired"))
    for name in sorted(pool):
        m = metrics(pool[name])
        frac, _ = pair_fraction(pool[name])
        print("%-24s%8d%9.2f%8.2f%7.1f%8.2f%8.1f%%"
              % (name, m["n"], m["D"], m["P1"], m["F"], m["Dlt"], 100 * frac))

def species(pool):
    """What the first glance is meant to deliver: what this repo is made of."""
    print("%-24s%-13s%7s%8s  %s" % ("repo", "language", "share", "purity", "stack"))
    for name in sorted(pool):
        g = language(pool[name])
        print("%-24s%-13s%6.0f%%%8.2f  %s"
              % (name, g["lang"] or "-", 100 * g["share"], g["purity"],
                 ", ".join(stack(pool[name])) or "-"))

def e1(extra=None, quiet=False, local=False):
    """Do twelve same-stack siblings come out as twelve different plants?

    local: put the bin edges on the sibling set itself, the install-local design.
    Otherwise they come from the whole reference corpus, and are the same for everyone.
    """
    sibs = manifests(CORPUS2, group="A")
    if extra:
        sibs.update(extra)
    pool = dict(sibs) if local else everything()
    pool.update(extra or {})
    code = coder(pool)
    codes = {n: code(f) for n, f in sibs.items()}
    if not quiet:
        for n in sorted(codes):
            print("   %-24s%s" % (n, codes[n]))
    distinct, least = spread(codes)
    print("\nE1  %d siblings, %d distinct codes, minimum pairwise distance %d"
          % (len(codes), distinct, least))
    verdict = ("PASS" if distinct >= 10 and least >= 2 else
               "FAIL" if distinct <= 7 else "INCONCLUSIVE")
    print("    pass needs >=10 distinct AND distance >=2; fail is <=7  ->  %s" % verdict)
    return codes

def e2():
    """The declared-pairing channel's own pre-registered kill conditions."""
    eco = {"fmt": "C++", "spdlog": "C++", "leveldb": "C++",
           "commons-lang": "Java", "retrofit": "Java", "spring-petclinic": "Java",
           "nest": "TS", "angular-cli": "TS", "gin-gonic/gin": "Go"}
    rows = []
    for name, files in everything().items():
        frac, keep = pair_fraction(files)
        rows.append((name, len(files), keep, frac, eco.get(name, "other")))
    for r in sorted(rows, key=lambda r: -r[3]):
        print("   %-24s%7d files%7d eligible%8.1f%%  %-10s %s"
              % (r[0], r[1], r[2], 100 * r[3], pair_bin(r[3]), r[4]))

    fired = []
    for lang, floor in (("C++", 0.30), ("Java", 0.15)):
        got = [r[3] for r in rows if r[4] == lang]
        worst = min(got) if got else 0.0
        ok = bool(got) and worst >= floor
        print("\nKC1 %s >= %.0f%%: lowest %.1f%%  ->  %s" % (lang, 100 * floor, 100 * worst, "pass" if ok else "FIRED"))
        if not ok:
            fired.append("KC1 " + lang)

    same = seen = 0
    for lang in sorted({r[4] for r in rows if r[4] != "other"}):
        bins = {pair_bin(r[3]) for r in rows if r[4] == lang}
        if sum(1 for r in rows if r[4] == lang) < 2:
            continue
        seen += 1
        same += len(bins) == 1
        print("KC2 %-6s bins %s  ->  %s" % (lang, sorted(bins), "same" if len(bins) == 1 else "SPLIT"))
    if seen < 4:
        # the condition was written for five ecosystems holding two repos each; it cannot
        # be met by a corpus with fewer, so it is reported and not counted (2026-09-13)
        print("KC2 same bin in %d of %d ecosystems — UNREACHABLE, needs 4 ecosystems of 2+ repos" % (same, seen))
    else:
        print("KC2 same bin in %d of %d ecosystems, needs 4  ->  %s" % (same, seen, "pass" if same >= 4 else "FIRED"))
        if same < 4:
            fired.append("KC2")

    r = abs(pearson([math.log(x[1]) for x in rows], [x[3] for x in rows]))
    print("KC3 |r| with log(files) = %.2f, needs < 0.5  ->  %s" % (r, "pass" if r < 0.5 else "FIRED"))
    if r >= 0.5:
        fired.append("KC3")

    big = {n: f for n, f in ((x[0], x[3]) for x in rows) if n in ("django/django", "facebook/react")}
    ok = all(f < 0.05 for f in big.values())
    print("KC4 %s, needs < 5%%  ->  %s"
          % (", ".join("%s %.1f%%" % (n, 100 * f) for n, f in big.items()), "pass" if ok else "FIRED"))
    if not ok:
        fired.append("KC4")
    print("\nE2  %s" % ("the channel dies: " + ", ".join(fired) if fired else "every condition held"))

def g3(name, local=False):
    """Adding a thirteenth sibling must not move the twelve already drawn."""
    path = CORPUS2 / (name + ".json")
    if not path.exists():
        raise SystemExit("no manifest at %s — fetch it with lab/fetch_corpus2.py first" % path)
    doc = json.loads(path.read_text(encoding="utf-8"))
    print("bin edges: %s\n" % ("the sibling set itself" if local else "the whole reference corpus"))
    before = e1(local=local)
    print("\n--- now with %s ---\n" % name)
    after = e1({name: doc["files"]}, local=local)
    moved = [n for n in before if n in after and before[n] != after[n]]
    print("\nG3  %d of the original %d moved: %s" % (len(moved), len(before), ", ".join(moved) or "none"))
    print("    pass is at most 2  ->  %s" % ("PASS" if len(moved) <= 2 else "FAIL"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--species", action="store_true")
    ap.add_argument("--gatea", action="store_true")
    ap.add_argument("--gateb", action="store_true")
    ap.add_argument("--e1", action="store_true")
    ap.add_argument("--e2", action="store_true")
    ap.add_argument("--g3", metavar="NAME")
    ap.add_argument("--local", action="store_true",
                    help="bin edges from the repos at hand, not from the reference corpus")
    args = ap.parse_args()
    if args.gateb:
        gate_b()
    elif args.gatea:
        gate_a()
    elif args.species:
        species(everything())
    elif args.g3:
        g3(args.g3, args.local)
    elif args.e1:
        e1(local=args.local)
    elif args.e2:
        e2()
    else:
        table(everything())


if __name__ == "__main__":
    main()
