"""Add a repository to the verification corpus as a manifest of paths and line counts.

    python3 lab/fetch_corpus2.py jazzband/django-silk --group A

Shallow-clones, records every tracked file, deletes the clone. The manifest is the only
thing kept, so lab/corpus2 stays about a megabyte however many repos it holds.
"""

import argparse, json, pathlib, shutil, subprocess, sys, tempfile

CORPUS2 = pathlib.Path(__file__).resolve().parents[1] / "lab" / "corpus2"


def git(where, *args):
    return subprocess.run(["git", "-C", str(where), "-c", "core.quotePath=false"] + list(args),
                          check=True, capture_output=True, text=True).stdout


def manifest(owner_repo, into):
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
    return {"name": owner_repo.split("/")[-1], "url": url, "head": head, "files": files}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repos", nargs="+", metavar="OWNER/REPO")
    ap.add_argument("--group", default="A", help="A siblings, B C++, C Java and TypeScript")
    args = ap.parse_args()

    CORPUS2.mkdir(parents=True, exist_ok=True)
    index_path = CORPUS2 / "index.json"
    index = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() else []

    for owner_repo in args.repos:
        work = pathlib.Path(tempfile.mkdtemp(prefix="corpus2-"))
        try:
            doc = manifest(owner_repo, work / "clone")
        finally:
            shutil.rmtree(work, ignore_errors=True)
        (CORPUS2 / (doc["name"] + ".json")).write_text(json.dumps(doc), encoding="utf-8")
        row = {"name": doc["name"], "file_count": len(doc["files"]),
               "total_lines": sum(f["ln"] for f in doc["files"]), "group": args.group}
        index = [r for r in index if r["name"] != doc["name"]] + [row]
        print("%-24s %5d files  %8d lines  group %s  %s"
              % (doc["name"], row["file_count"], row["total_lines"], args.group, doc["head"][:9]))

    index.sort(key=lambda r: (r["group"], r["name"]))
    index_path.write_text(json.dumps(index, indent=1), encoding="utf-8")
    print("\n%d manifests in %s" % (len(index), CORPUS2))


if __name__ == "__main__":
    main()
