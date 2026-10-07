"""Gate D — three absence markers, decided by rules written before the run.

    python3 lab/gate_d.py             every dated manifest that shows a marker, and the verdict
    python3 lab/gate_d.py --all       every manifest, the quiet ones included

Stage D draws what needs you as absence — no tests, no CI, a subtree gone quiet — never as
disease, and never on the silhouette. Before any of it may be drawn, the markers have to be
trusted: one false alarm per session discredits the channel within a week. So Gate D
(Niv, 2026-09-14) is: on the 110 manifests, no repository shows more than one marker, each
marker decided by a rule written before the run and computed from the manifest alone. The old
escape hatch, "unless it genuinely lacks that thing", is gone: a marker that needs a human to
say whether it is fair is not a marker.

The rules, fixed here before the first run:

  no tests    no path matches a test convention. A directory named test, tests, spec, specs,
              __tests__ or testing at any depth counts for every language; otherwise a file is
              judged by its own extension — test_*.py and *_test.py, *_test.go, *_spec.rb and
              *_test.rb, *.test.js and *.spec.ts and their siblings, *Test.java, *Tests.kt,
              *Tests.cs, *Test.php, *Tests.swift, test_*.c and *_test.cpp, tests.rs, *_test.exs
              and *_test.dart.
  no CI       no CI configuration file: a GitHub workflow, .gitlab-ci.yml, .travis.yml, a
              CircleCI config, azure-pipelines.yml, a Jenkinsfile, AppVeyor, Drone, Bitbucket
              Pipelines, Buildkite, Cirrus, Woodpecker, Semaphore, TeamCity or Wercker.
  gone quiet  `recency` in its top bin: 180 days or more since the repository's newest commit,
              on the shared clock lab/channels.py sets, the newest commit in the whole corpus.

Predicted before the run (2026-10-07): five repositories sit in the top recency bin (bower,
docopt and gulp among them, three of the dormant six having been touched within the month);
at least one of those five, from the Travis era, also carries no CI file, so Gate D fails on
one or two repositories, all of them in the quiet group. No live repository shows two markers.
"No tests" fires on at most two of the 110.
"""

import argparse, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import channels

TEST_DIRS = {"test", "tests", "spec", "specs", "__tests__", "testing"}
TEST_FILES = (
    (".py", re.compile(r"^(test_.*|.*_test)\.py$")),
    (".go", re.compile(r"^.*_test\.go$")),
    (".rb", re.compile(r"^.*_(spec|test)\.rb$")),
    ((".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx"), re.compile(r"^.*\.(test|spec)\.(js|jsx|mjs|cjs|ts|tsx)$")),
    ((".java", ".kt", ".scala", ".groovy"), re.compile(r"^.*(Test|Tests|IT|Spec)\.(java|kt|scala|groovy)$")),
    (".cs", re.compile(r"^.*Tests?\.cs$")),
    (".php", re.compile(r"^.*Test\.php$")),
    (".swift", re.compile(r"^.*Tests?\.swift$")),
    ((".c", ".cc", ".cpp", ".cxx"), re.compile(r"^(test_.*|.*[_-]test)\.(c|cc|cpp|cxx)$")),
    (".rs", re.compile(r"^tests?\.rs$")),
    (".exs", re.compile(r"^.*_test\.exs$")),
    (".dart", re.compile(r"^.*_test\.dart$")),
)
CI_FILES = (
    re.compile(r"^\.github/workflows/[^/]+\.ya?ml$"),
    re.compile(r"^\.gitlab-ci\.yml$"),
    re.compile(r"^\.travis\.ya?ml$"),
    re.compile(r"^\.circleci/config\.yml$"),
    re.compile(r"^\.?azure-pipelines[^/]*\.ya?ml$"),
    re.compile(r"(^|/)Jenkinsfile[^/]*$"),
    re.compile(r"^\.?appveyor\.yml$"),
    re.compile(r"^\.drone\.ya?ml$"),
    re.compile(r"^bitbucket-pipelines\.yml$"),
    re.compile(r"^\.buildkite/"),
    re.compile(r"^\.cirrus\.yml$"),
    re.compile(r"^\.woodpecker(\.ya?ml|/)"),
    re.compile(r"^\.semaphore/"),
    re.compile(r"^\.teamcity/"),
    re.compile(r"^wercker\.yml$"),
)
QUIET_BIN = 3

def is_test(path):
    parts = path.split("/")
    if any(seg.lower() in TEST_DIRS for seg in parts[:-1]):
        return True
    name = parts[-1]
    ext = name[name.rfind("."):].lower() if "." in name else ""
    for exts, rx in TEST_FILES:
        if ext in (exts if isinstance(exts, tuple) else (exts,)) and rx.match(name):
            return True
    return False

def is_ci(path):
    return any(rx.search(path) for rx in CI_FILES)

def markers(files, recency_bin):
    """The absence markers this manifest shows, from the manifest alone."""
    paths = [f["p"] for f in files]
    out = []
    if not any(is_test(p) for p in paths):
        out.append("no tests")
    if not any(is_ci(p) for p in paths):
        out.append("no CI")
    if recency_bin >= QUIET_BIN:
        out.append("gone quiet")
    return out

def gate_d(show_all=False):
    docs, ref, sibs = channels.populations()
    if len(docs) < 20:
        raise SystemExit("no dated manifests — run lab/fetch_history.py first")
    grp = channels.groups_of(channels.CORPUS2)
    rows = []
    for name in sorted(docs):
        doc = docs[name]
        rec = channels.change(doc)["recency"]
        rows.append((name, grp.get(name) or "?", round(rec), markers(doc["files"], channels.bin_of("recency", rec))))
    print("%-24s%-6s%9s   %s" % ("repo", "group", "quiet d", "markers"))
    for name, g, rec, ms in rows:
        if ms or show_all:
            print("%-24s%-6s%9d   %s" % (name, g, rec, ", ".join(ms) or "-"))
    tally = {}
    for _, _, _, ms in rows:
        for m in ms:
            tally[m] = tally.get(m, 0) + 1
    print("\n    %d repositories; %s" % (len(rows), "; ".join("%s on %d" % (m, tally.get(m, 0))
                                                           for m in ("no tests", "no CI", "gone quiet"))))
    two = [(n, ms) for n, _, _, ms in rows if len(ms) > 1]
    for n, ms in two:
        print("    %s shows %d: %s" % (n, len(ms), ", ".join(ms)))
    print("\nGATE D  %s — %s"
          % ("PASS" if not two else "FAIL",
             "no repository shows more than one marker" if not two
             else "%d of %d repositories show more than one marker" % (len(two), len(rows))))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    gate_d(args.all)

if __name__ == "__main__":
    main()
