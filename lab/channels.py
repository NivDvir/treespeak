"""The derived channels a repo could be drawn from, and the experiments that judge them.

    python3 lab/channels.py                 every manifest, every channel
    python3 lab/channels.py --e1            do twelve sibling repos get twelve codes
    python3 lab/channels.py --e2            does the declared-pairing channel survive
    python3 lab/channels.py --g3 <name>     does a thirteenth sibling move the other twelve
    python3 lab/channels.py --gatea         does change carry what structure cannot
    python3 lab/channels.py --gateb         does a frozen reference norm hold
    python3 lab/channels.py --gatec         does the state bin say anything the skeleton does not

Reads lab/corpus2 (manifests: path, lines) and lab/corpus (full snapshots). Both carry
files[].p and files[].ln, which is all any channel here needs. No browser.
"""

import argparse, gzip, json, math, os, pathlib, re, statistics as st, sys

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
#
# Re-placed against the 88-repo global reference, because the first set was read off twelve
# Django plugins and mapped that garden rather than the world: its top size edge was 500
# files, where the world's median repository has 616 and its q3 has 2,096 (2026-09-14).
EDGES = {"n": [250, 600, 2000],       # a small library, a substantial package, a large project
         "D": [-1.2, -.5, 0],         # mass-depth offset: where the weight sits against the paths
         "P1": [.45, .60, .75],       # share of files under the biggest top-level directory
         "F": [2.5, 3.5, 5.5],        # mean fan-out; the halves keep whole numbers off an edge
         "Dlt": [-.5, -.25, 0],
         "fresh": [.25, .45, .65],    # share of files touched in this repo's most recent tenth
         "age": [180, 450, 900],      # median file age in days: half a year, over one, over two
         "churn": [.28, .35, .45],    # how concentrated the commits are (Herfindahl)
         "spread": [450, 750, 1150],  # interquartile age range in days
         # A week, a month, half a year. These are the one set the reference cannot place:
         # 76 of its 88 repositories were captured within thirty days of a commit, because it
         # is a sample of live open source, and a developer's own shelf is not (2026-09-14).
         "recency": [7, 30, 180]}     # days since this repository last saw any work

STATIC = ("n", "D", "P1", "F", "Dlt")
CHANGE = ("recency", "fresh", "age", "spread", "churn")

# The world the law has to hold across, and the crowded garden it has to survive.
FAMILIES = (("Django plugins", "A"), ("JS and TypeScript", "GJS"), ("Python", "GPY"),
            ("Java and Kotlin", "GJV"), ("Go", "GGO"), ("PHP", "GPHP"),
            ("Ruby", "GRB"), ("Rust", "GRS"), ("C#", "GCS"),
            # the dormant six were left out of the first version of this list, which is the one
            # group where a change channel is weakest — the omission flattered the gate
            ("dormant", "GD"))

def bin_of(ch, x):
    return sum(1 for t in EDGES[ch] if x >= t)

def populations():
    """Everything dated, the global reference it is normed against, and the test set."""
    global NOW
    docs = dated_siblings()
    NOW = max(d["head_time"] for d in docs.values()) if docs else None
    docs = {n: d for n, d in docs.items()}
    grp = groups_of(CORPUS2)
    ref = {n: d for n, d in docs.items() if (grp.get(n) or "").startswith("G")}
    sibs = {n: d for n, d in docs.items() if grp.get(n) == "A"}
    return docs, ref, sibs

NOW = None  # a shared wall clock, set by populations(); a live viewer has one, a manifest does not

def change(doc):
    """What has been happening here. Needs lab/fetch_history.py to have run: a clone rewrites
    every mtime, so the dates come from git log.

    Freshness used to be "the share of files touched in the last 90 days", measured from each
    repository's own newest commit. That is two different questions wearing one name, and the
    seam only shows under a live viewer's single clock: the garden's minimum pairwise distance
    fell from 2 to 1, and ninety quiet days took the channel to 0.00 bits, because an absolute
    window empties for every dormant repository at once. Split (2026-09-14):

      recency  how long since this repository saw any work at all, on the shared clock. One
               number per repository. A dormant repository gets a large one, never a blank.
      fresh    what share of the files were touched in the most recent tenth of this
               repository's own life. Scale-free, so a quiet decade and a busy week are each
               described in their own terms, and no clock can empty it.

    Both are state, not identity. The oldest surviving file's last change stands in for the
    repository's beginning; a manifest carries no first commit.
    """
    dated = [f for f in doc["files"] if "mt" in f]
    if not dated or not doc.get("head_time"):
        return None
    head = doc["head_time"]
    ages = [(head - f["mt"]) / DAY for f in dated]
    span = max(ages) or 1.0
    work = {}
    for f in dated:
        top = f["p"].split("/")[0] if "/" in f["p"] else "(root)"
        work[top] = work.get(top, 0) + f.get("ch", 0)
    total = sum(work.values()) or 1
    q = st.quantiles(ages, n=4) if len(ages) > 3 else [0, 0, 0]
    return {"age": st.median(ages),
            "span": span,
            "recency": ((NOW or head) - head) / DAY,
            "fresh": sum(1 for a in ages if a <= span * 0.10) / len(ages),
            "churn": sum((v / total) ** 2 for v in work.values()),
            "spread": q[2] - q[0]}

def dated_siblings():
    return {(doc.get("name") or stem): doc for stem, doc in docs_in(CORPUS2) if change(doc)}

def entropy(labels):
    n = len(labels)
    counts = {}
    for x in labels:
        counts[x] = counts.get(x, 0) + 1
    return -sum((v / n) * math.log2(v / n) for v in counts.values())

def gate_a():
    """Does change carry what structure cannot — and can this gate say no?

    The first version could not. Its fail condition, "where every static channel gives 0.00",
    was false: the best static channel gives 1.83, and the 0.00 it referred to was the entropy
    of *language* over twelve Python packages, which could not have been anything else. And the
    rule took the maximum of four change channels against half of a 2.00-bit ceiling: over 400
    runs with every bin edge jittered by ±30% it never failed once.

    Rebuilt (Niv, 2026-09-14). Change has to *beat* structure, by a margin that n=12 can see,
    and it has to survive the population where change is weakest.

      A1  on the garden, the best change channel exceeds the best static channel by 0.25 bits
      A2  on the dormant six, some change channel still clears 1.0 bit

    Predicted before the run: A1 fails at about +0.07, A2 passes on recency. A gate that says
    no is the point; the vision then goes back on the table rather than being rescued.
    """
    docs, ref, sibs = populations()
    grp = groups_of(CORPUS2)
    dorm = {n: d for n, d in docs.items() if grp.get(n) == "GD"}
    if len(sibs) < 2:
        raise SystemExit("no dated manifests — run lab/fetch_history.py first")
    out = {}
    for label, pool in (("the world: %d repositories" % len(ref), ref),
                        ("the garden: %d Django plugins" % len(sibs), sibs),
                        ("the dormant: %d quiet repositories" % len(dorm), dorm)):
        rows = {n: dict(change(d), **metrics(d["files"])) for n, d in pool.items()}
        names = sorted(rows)
        print("\n--- %s ---\n" % label)
        print("%-9s%-9s%11s%11s%11s%7s" % ("channel", "kind", "min", "median", "max", "bits"))
        bits = {}
        for ch in CHANGE + STATIC:
            v = [rows[n][ch] for n in names]
            bits[ch] = entropy([bin_of(ch, x) for x in v])
            print("%-9s%-9s%11.2f%11.2f%11.2f%7.2f"
                  % (ch, "change" if ch in CHANGE else "static",
                     min(v), st.median(v), max(v), bits[ch]))

        def shape(chs):
            cs = {n: tuple(bin_of(c, rows[n][c]) for c in chs) for n in names}
            gap = min(apart(cs[a], cs[b]) for i, a in enumerate(names) for b in names[i + 1:])
            return len(set(cs.values())), gap

        print()
        for tag, chs in (("structure only", STATIC),
                         ("structure + fresh", STATIC + ("fresh",)),
                         ("change only", CHANGE)):
            d, gap = shape(chs)
            print("%-20s distinct %3d/%-3d minimum pairwise distance %d" % (tag, d, len(names), gap))
        out[label.split(":")[0]] = (max(CHANGE, key=lambda c: bits[c]),
                                    max(bits[c] for c in CHANGE),
                                    max(STATIC, key=lambda c: bits[c]),
                                    max(bits[c] for c in STATIC))

    cb, cv, sb, sv = out["the garden"]
    a1 = (cv - sv) >= 0.25
    print("\nA1  in the garden %s gives %.2f bits against the best static channel %s at %.2f,"
          % (cb, cv, sb, sv))
    print("    a margin of %+.2f where 0.25 is needed  ->  %s" % (cv - sv, "PASS" if a1 else "FAIL"))
    db, dv = out["the dormant"][0], out["the dormant"][1]
    a2 = dv >= 1.0
    print("A2  among the quiet repositories %s still gives %.2f bits, needs 1.0  ->  %s"
          % (db, dv, "PASS" if a2 else "FAIL"))
    print("\nGATE A  %s" % ("PASS" if a1 and a2 else "FAIL"))

# ---------------------------------------------------------------- the frozen norm

# The skeleton is structure and nothing else. It used to carry `fresh`, and that was the only
# reason it reached a minimum pairwise distance of 2 — identity was riding on health, against
# the rule that health must never touch the silhouette. Freshness is state now, and the
# skeleton is honestly marginal: twelve distinct codes at distance 1 (Niv, 2026-09-14).
NORM_CHANNELS = STATIC

def readings(doc):
    c = change(doc)
    return dict(metrics(doc["files"]), **(c or {}))

def norm_from(read):
    """Bin edges frozen on a reference population. Quartiles are safe here, and only here:
    the edges come from the reference, never from the repos being drawn, which is what G3
    settled — install-local edges moved 6 of 12 siblings, frozen edges moved 0."""
    out = {}
    for ch in NORM_CHANNELS:
        v = sorted(r[ch] for r in read.values())
        at = lambda q: v[min(len(v) - 1, int(q * len(v)))]
        out[ch] = [at(0.25), at(0.5), at(0.75)]
    return out

def against(norm, r):
    return tuple(sum(1 for t in norm[ch] if r[ch] >= t) for ch in NORM_CHANNELS)

def gate_b():
    """The skeleton must stay put, and it must not be a map of one garden.

    G3 settled that the repos being drawn cannot move the edges. Two questions are left:
    whether a reference population moves them, and whether numbers read off one ecosystem
    still hold across the world. The constants were re-placed for the second (2026-09-14).

    There used to be a B2 here reporting that constants cannot be moved by a reference corpus.
    It was a print statement: true by definition, computed from nothing, and printed in the
    same column as the criteria that were actually measured. Removed (2026-09-14).
    """
    docs, ref, sibs = populations()
    read = {n: readings(d) for n, d in docs.items()}
    grp = groups_of(CORPUS2)
    code = lambda n: tuple(bin_of(c, read[n][c]) for c in NORM_CHANNELS)

    names = sorted(sibs)
    codes = {n: code(n) for n in names}
    for n in names:
        print("   %-24s%s" % (n, codes[n]))
    gap = min(apart(codes[a], codes[b]) for i, a in enumerate(names) for b in names[i + 1:])
    distinct = len(set(codes.values()))
    # The bar was distance 2, and the skeleton only ever reached it with `fresh` inside the
    # code. Freshness is state, so the bar comes down to 1 and the marginality is stated
    # rather than bought (Niv, 2026-09-14).
    b1 = distinct == len(names) and gap >= 1
    print("\nB1  the garden separates: distinct %d/%d, minimum pairwise distance %d  ->  %s"
          % (distinct, len(names), gap, "PASS" if b1 else "FAIL"))
    if gap < 2:
        print("    one bin flip anywhere collapses a pair. This is a thin skeleton and the plan")
        print("    says so: a code that dies on one flip is not a face.")
    counts = {}
    for n in ref:
        counts[code(n)] = counts.get(code(n), 0) + 1
    top = max(counts.values())
    b3 = top <= 0.10 * len(ref)
    print("B3  no bin swallows the world: %d codes over %d repositories, the fullest holds %d"
          " (%.0f%%), ceiling 10%%  ->  %s"
          % (len(counts), len(ref), top, 100.0 * top / len(ref), "PASS" if b3 else "FAIL"))

    print("\n    every homogeneous portfolio, against the same frozen numbers:")
    b4 = True
    for label, g in FAMILIES:
        fam = sorted(n for n in docs if grp.get(n) == g)
        if len(fam) < 6:
            continue
        cs = [code(n) for n in fam]
        far = min(apart(a, b) for i, a in enumerate(cs) for b in cs[i + 1:])
        ok = len(set(cs)) >= math.ceil(.8 * len(fam))
        b4 = b4 and ok
        note = "ok" if ok else "SHORT"
        if far == 0:
            note += ", and %d share a code" % (len(fam) - len(set(cs)) + 1)
        print("      %-20s distinct %2d/%-3d minimum distance %d   %s"
              % (label, len(set(cs)), len(fam), far, note))
    print("B4  each portfolio keeps four fifths of its repositories apart  ->  %s"
          % ("PASS" if b4 else "FAIL"))

    # The case against quantiles has changed shape. Over a 22-repo reference, dropping one
    # repo moved up to 10 of the 12; over 110 it moves 1. Size fixes most of it, so what
    # keeps the constants is no longer instability: it is that a constant needs no
    # population to exist, ships nothing, and can be read out in words (2026-09-14).
    truth = {n: against(norm_from(read), read[n]) for n in names}
    worst = 0
    for drop in sorted(read):
        nm = norm_from({k: v for k, v in read.items() if k != drop})
        worst = max(worst, sum(1 for n in names if against(nm, read[n]) != truth[n]))
    print("\n    quantile edges over this %d-repo reference move %d of the %d in the garden when"
          % (len(read), worst, len(names)))
    print("    one repo leaves the reference — it was 10 of 12 over 22. Still not zero, and it")
    print("    would mean shipping the population; the constants stay.")

    print("\nGATE B  %s" % ("PASS" if b1 and b3 and b4 else "FAIL"))

# ---------------------------------------------------------------- colour as state

def cond_entropy(pairs):
    """H(Y | X) in bits, by plug-in over the (x, y) pairs given: each x's share times the
    entropy of the y's seen under it. With n points and k distinct x, at most n - k bits of
    structure can show, so the figure is only as honest as the count of x's with company."""
    by = {}
    for x, y in pairs:
        by.setdefault(x, []).append(y)
    n = len(pairs) or 1
    return sum(len(ys) / n * entropy(ys) for ys in by.values())

STAGE_C_CANDIDATE = "recency"

def gate_c():
    """Does the state channel colour would carry say anything the skeleton does not?

    The first Redundancy Bar conditioned on the file name, a unique key, and so was identically
    zero for everything. Rebuilt (Niv, 2026-09-14): H(colour bin | shape code) >= 0.5 bits over
    the 110-repo corpus, the shape code being the quantised structural tuple (n, D, P1, F, Dlt)
    the skeleton already draws, the colour bin the quantised state channel, both read against the
    frozen EDGES, and the estimate a plug-in conditional entropy with the counts printed beside it.

    The candidate is `recency`: Gate A left it standing on A2, the dormant six, where every
    other change channel gave 0.00. The other four are reported beside it, and the verdict is
    ruled on the candidate alone, because a bar that takes the best of five is the bar Gate A
    had to be rebuilt to remove.

    Predicted before the run (2026-10-07): the plug-in estimate is degenerate. 92 of the 110
    shape codes are singletons, so a code is nearly a unique key again, and H(C | code) lands
    under 0.3 bits for every channel. The bar then fails for a reason that has nothing to do
    with colour. Conditioned on one structural channel at a time, where every bin has company,
    each state channel keeps over 1.0 of its bits.
    """
    docs, ref, sibs = populations()
    if len(docs) < 20:
        raise SystemExit("no dated manifests — run lab/fetch_history.py first")
    read = {n: readings(d) for n, d in docs.items()}
    names = sorted(read)
    code = {n: tuple(bin_of(c, read[n][c]) for c in STATIC) for n in names}
    counts = {}
    for n in names:
        counts[code[n]] = counts.get(code[n], 0) + 1
    alone = sum(1 for v in counts.values() if v == 1)
    print("%d repositories, %d distinct shape codes, %d of them singletons; at most %d bits of"
          % (len(names), len(counts), alone, len(names) - len(counts)))
    print("conditional structure can show through a code this fine.\n")
    print("%-9s%8s%12s%8s   %s" % ("channel", "H(C)", "H(C|code)", "bar", "H(C|one channel): "
                                    + "  ".join("%4s" % c for c in STATIC)))
    verdict = {}
    for ch in CHANGE:
        bins = {n: bin_of(ch, read[n][ch]) for n in names}
        h = entropy(list(bins.values()))
        hc = cond_entropy([(code[n], bins[n]) for n in names])
        each = [cond_entropy([(code[n][i], bins[n]) for n in names]) for i in range(len(STATIC))]
        verdict[ch] = hc >= 0.5
        print("%-9s%8.2f%12.2f%8s   %s%s"
              % (ch, h, hc, "PASS" if verdict[ch] else "FAIL",
                 "  ".join("%4.2f" % v for v in each),
                 "   <- candidate" if ch == STAGE_C_CANDIDATE else ""))
    print("\n    the bar is met by a code with company, not by colour: a channel whose bins are")
    print("    spread evenly scores the same here as one that repeats the skeleton, because %d"
          % alone)
    print("    singleton codes carry no conditional entropy whichever colour sits on them.")
    print("\nGATE C  %s on %s — H(%s | shape code) %s 0.5 bits"
          % ("PASS" if verdict[STAGE_C_CANDIDATE] else "FAIL", STAGE_C_CANDIDATE,
             STAGE_C_CANDIDATE, ">=" if verdict[STAGE_C_CANDIDATE] else "<"))

# ---------------------------------------------------------------- loading

def docs_in(where):
    """Every manifest in a corpus directory. corpus2 is gzipped, corpus is not."""
    for f in sorted(where.iterdir()):
        if f.name == "index.json":
            continue
        if f.name.endswith(".json.gz"):
            yield f.name[:-8], json.loads(gzip.decompress(f.read_bytes()).decode("utf-8"))
        elif f.name.endswith(".json"):
            yield f.name[:-5], json.loads(f.read_text(encoding="utf-8"))

def groups_of(where):
    path = where / "index.json"
    if not path.exists():
        return {}
    doc = json.loads(path.read_text(encoding="utf-8"))
    rows = doc if isinstance(doc, list) else doc.get("entries", [])  # the two corpora index differently
    return {r["name"]: r.get("group") for r in rows}

def manifests(where, group=None):
    index, out = groups_of(where), {}
    for stem, doc in docs_in(where):
        if not isinstance(doc, dict) or "files" not in doc:
            continue
        name = doc.get("name") or stem
        if group and index.get(name) != group:
            continue
        out[name] = doc["files"]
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
    path = CORPUS2 / (name + ".json.gz")
    if not path.exists():
        raise SystemExit("no manifest at %s — fetch it with lab/fetch_corpus2.py first" % path)
    doc = json.loads(gzip.decompress(path.read_bytes()).decode("utf-8"))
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
    ap.add_argument("--gatec", action="store_true")
    ap.add_argument("--e1", action="store_true")
    ap.add_argument("--e2", action="store_true")
    ap.add_argument("--g3", metavar="NAME")
    ap.add_argument("--local", action="store_true",
                    help="bin edges from the repos at hand, not from the reference corpus")
    args = ap.parse_args()
    if args.gateb:
        gate_b()
    elif args.gatec:
        gate_c()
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
