"""Add per-file history to the manifests: when each file last changed, and how often.

    python3 lab/fetch_history.py                 every manifest in lab/corpus2
    python3 lab/fetch_history.py --group A       just the sibling set

The first fetch cloned at depth 1, which has no history at all, and a clone rewrites every
file's mtime to the moment it landed — so dates have to come from `git log`. Blobless clones
keep the whole history and none of the contents, which is all this needs.

Writes `head` time and, per file, `mt` (last change, unix) and `ch` (commits touching it)
back into the same manifest. Ages are measured against the repo's own newest commit, not
against today, so a manifest fetched next month still reports the same numbers.
"""

import argparse, gzip, json, pathlib, shutil, subprocess, tempfile

CORPUS2 = pathlib.Path(__file__).resolve().parents[1] / "lab" / "corpus2"


def history(url, into):
    subprocess.run(["git", "clone", "--filter=blob:none", "--no-checkout", "--single-branch",
                    url, str(into)], check=True, capture_output=True, text=True)
    out = subprocess.run(["git", "-C", str(into), "-c", "core.quotePath=false", "log",
                          "--format=%at", "--name-only", "--no-renames"],
                         check=True, capture_output=True, text=True).stdout
    last, count, when, head = {}, {}, None, 0
    for line in out.splitlines():
        if not line:
            continue
        if line.isdigit():
            when = int(line)
            head = max(head, when)
        elif when:
            # the log runs newest first, so the first sighting of a path is its last change
            last.setdefault(line, when)
            count[line] = count.get(line, 0) + 1
    return head, last, count


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group")
    ap.add_argument("--only", action="append")
    args = ap.parse_args()

    index = {r["name"]: r for r in json.loads((CORPUS2 / "index.json").read_text(encoding="utf-8"))}
    picks = [n for n in sorted(index)
             if (not args.group or index[n].get("group") == args.group)
             and (not args.only or n in args.only)]

    for name in picks:
        path = CORPUS2 / (name + ".json.gz")
        doc = json.loads(gzip.decompress(path.read_bytes()).decode("utf-8"))
        work = pathlib.Path(tempfile.mkdtemp(prefix="hist-"))
        try:
            head, last, count = history(doc["url"], work / "clone")
        finally:
            shutil.rmtree(work, ignore_errors=True)
        hit = 0
        for f in doc["files"]:
            if f["p"] in last:
                f["mt"], f["ch"], hit = last[f["p"]], count[f["p"]], hit + 1
        doc["head_time"] = head
        path.write_bytes(gzip.compress(json.dumps(doc).encode("utf-8"), 9))
        print("%-24s %5d files, %5d dated (%3.0f%%), newest commit %d"
              % (name, len(doc["files"]), hit, 100 * hit / max(1, len(doc["files"])), head))


if __name__ == "__main__":
    main()
