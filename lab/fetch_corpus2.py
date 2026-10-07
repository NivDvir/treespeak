"""Add a repository to the verification corpus as a manifest of paths and line counts.

    python3 lab/fetch_corpus2.py jazzband/django-silk --group A
    python3 lab/fetch_corpus2.py vitejs/vite --group GJS --no-index
    python3 lab/fetch_corpus2.py --reindex

Shallow-clones, records every tracked file, deletes the clone. The manifest is the only
thing kept, and it is gzipped: 110 of them are 19 MB of JSON and 2 MB on disk.

With --no-index a run writes only the manifests it fetched, so many runs can go at once;
--reindex then rebuilds index.json from whatever manifests are on disk.
"""

import argparse, gzip, json, pathlib, shutil, subprocess, tempfile

CORPUS2 = pathlib.Path(__file__).resolve().parents[1] / "lab" / "corpus2"


def git(where, *args):
    return subprocess.run(["git", "-C", str(where), "-c", "core.quotePath=false"] + list(args),
                          check=True, capture_output=True, text=True).stdout


def manifest(owner_repo, into, group):
    url = "https://github.com/%s.git" % owner_repo
    subprocess.run(["git", "clone", "--depth", "1", "--single-branch", url, str(into)],
                   check=True, capture_output=True, text=True)
    head = git(into, "rev-parse", "HEAD").strip()
    files = []
    for rel in git(into, "ls-files").splitlines():
        blob = into / rel
        try:
            text = blob.read_bytes().decode("utf-8")
            files.append({"p": rel, "ln": text.count("\n"), "bin": False})
        except (UnicodeDecodeError, OSError):
            files.append({"p": rel, "ln": 0, "bin": True})
    return {"name": owner_repo.split("/")[-1], "url": url, "head": head,
            "group": group, "files": files}


def reindex():
    index_path = CORPUS2 / "index.json"
    was = ({r["name"]: r for r in json.loads(index_path.read_text(encoding="utf-8"))}
           if index_path.exists() else {})
    rows = []
    for path in sorted(CORPUS2.glob("*.json.gz")):
        doc = json.loads(gzip.decompress(path.read_bytes()).decode("utf-8"))
        if not isinstance(doc, dict) or "files" not in doc:
            continue
        rows.append({"name": doc["name"], "file_count": len(doc["files"]),
                     "total_lines": sum(f["ln"] for f in doc["files"]),
                     "group": doc.get("group") or was.get(doc["name"], {}).get("group", "?")})
    rows.sort(key=lambda r: (r["group"], r["name"]))
    index_path.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repos", nargs="*", metavar="OWNER/REPO")
    ap.add_argument("--group", default="A", help="which set the repo belongs to")
    ap.add_argument("--no-index", action="store_true", help="manifest only, for parallel runs")
    ap.add_argument("--reindex", action="store_true", help="rebuild index.json and stop")
    args = ap.parse_args()

    CORPUS2.mkdir(parents=True, exist_ok=True)
    if args.reindex:
        print("%d manifests in %s" % (len(reindex()), CORPUS2))
        return

    for owner_repo in args.repos:
        work = pathlib.Path(tempfile.mkdtemp(prefix="corpus2-"))
        try:
            doc = manifest(owner_repo, work / "clone", args.group)
        finally:
            shutil.rmtree(work, ignore_errors=True)
        (CORPUS2 / (doc["name"] + ".json.gz")).write_bytes(
            gzip.compress(json.dumps(doc).encode("utf-8"), 9))
        print("%-24s %5d files  %8d lines  group %s  %s"
              % (doc["name"], len(doc["files"]), sum(f["ln"] for f in doc["files"]),
                 args.group, doc["head"][:9]))

    if not args.no_index:
        print("\n%d manifests in %s" % (len(reindex()), CORPUS2))


if __name__ == "__main__":
    main()
