"""Compare the imported lessons with a local Git checkout. Never write to either tree."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

if __package__:
    from .build_readme import check_pdf_manifest
else:
    from build_readme import check_pdf_manifest

ROOT = Path(__file__).resolve().parents[1]
DECK_URL = "https://axroadmap.com/decks"
# The platform maintains these generators separately. Their published output is still checked.
PLATFORM_TOOLS = {
    "09-python-uv/tools/gen.py", "11-gh-cli/tools/mock_github.py",
    "29-docker-basics/tools/gen.py", "54-html-basics/tools/gen.py",
    "55-html-text/tools/gen.py", "56-html-links-images/tools/gen.py",
    "56-html-links-images/tools/lpserver.js", "58-html-forms/tools/shots.js",
}


def blob_id(path):
    size = path.stat().st_size
    digest = hashlib.sha1(f"blob {size}\0".encode(), usedforsecurity=False)
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def compare(repo, revision, root=ROOT):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args]).decode()

    def tree(commit):
        for entry in git("ls-tree", "-r", "-z", commit).split("\0"):
            if entry:
                meta, name = entry.split("\t", 1)
                yield name, meta.split()[-1]

    source = json.loads((root / "course-source.json").read_text())
    current = json.loads((root / "curriculum.json").read_text())
    manifest = check_pdf_manifest(root, current)
    main = git("rev-parse", "--verify", "--end-of-options", revision + "^{commit}").strip()
    expected = json.loads(git("show", main + ":curriculum.json"))
    errors = []
    if main != source["main"]:
        errors.append(f"main {source['main'][:10]} -> {main[:10]}")
    if current["pages"] != DECK_URL:
        errors.append("curriculum.json / pages")
    for key in ("extras", "updates"):
        if current[key] != expected[key]:
            errors.append(f"curriculum.json / {key}")
    chapters = {c["dir"]: c for c in current["chapters"]}
    if [c["dir"] for c in current["chapters"]] != [c["dir"] for c in expected["chapters"]]:
        errors.append("chapter order or membership changed")
    for c in expected["chapters"]:
        if any(chapters.get(c["dir"], {}).get(k) != v for k, v in c.items()):
            errors.append("metadata: " + c["dir"])
    # Use the first commit on the release branch, even when the authoring branch is older.
    history = git("log", "--first-parent", "--no-renames", "--diff-filter=A",
                  "--format=@%cs", "--name-only", main, "--", "[0-9]*-*/README.md")
    dates = {}
    for line in history.splitlines():
        if line.startswith("@"):
            day = line[1:]
        elif line.endswith("/README.md") and line.split("/")[0] in chapters:
            dates[line.split("/")[0]] = day
    if dates != source["published"] or set(dates) != set(chapters):
        errors.append("publication dates differ or repository history is incomplete")
    files = {
        name: digest for name, digest in tree(main)
        if re.match(r"(?:\d{2,}-[^/]+|extras|updates|templates)/", name) and name not in PLATFORM_TOOLS
    }
    exercises = {name: digest for name, digest in tree(source["practiceSource"])
                 if re.fullmatch(r"\d{2,}-[^/]+/(practice|quiz)\.json", name)}
    if not exercises:
        errors.append("exercise source is empty")
    readmes = {Path(name).with_name("README.md").as_posix() for name in manifest}
    readmes.add("extras/README.md")
    for name in manifest.keys() - files.keys():
        errors.append(f"PDF missing from source: {name}")
    for name, digest in (exercises | files).items():
        if name in manifest:
            original = subprocess.check_output(["git", "-C", str(repo), "cat-file", "blob", digest])
            item = manifest[name]
            if len(original) != item["bytes"] or hashlib.sha256(original).hexdigest() != item["sha256"]:
                errors.append(f"PDF differs from source: {name}")
            continue
        # Keep the two case-sensitive Next.js examples separate on macOS and Windows.
        target = name.replace("97-next-special-files/tools/pages/Loading/", "97-next-special-files/tools/pages/loading_uppercase/")
        path = root / target
        if not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
            errors.append(name)
            continue
        if name in readmes:
            original = git("cat-file", "blob", digest)
            updated = original.replace("](" + expected["pages"] + "/", "](" + DECK_URL + "/")
            if path.read_bytes() != updated.encode():
                errors.append(name)
            continue
        # The capture tool now reads visible text through the browser’s HTML parser.
        # Verify both the upstream and adapted copies, just as we do for renamed assets.
        if name == "95-nextjs-setup/tools/shots.js":
            if (digest != "838505911db634226ab875b9a60b33f095710740" or
                    blob_id(path) != "ec3792457fdddca173bea7d7fdb688d747151b3d"):
                errors.append(name)
            continue
        if name in ("97-next-special-files/tools/pages.py", "97-next-special-files/tools/pages/scenarios.json"):
            expected_bytes = git("show", main + ":" + name).replace('"Loading":', '"loading_uppercase":').encode()
            if path.read_bytes() != expected_bytes:
                errors.append(target)
            continue
        if blob_id(path) != digest:
            errors.append(name)
    if errors:
        raise SystemExit(f"{len(errors)} differences:\n" + "\n".join(errors[:40]))
    print(f"{main[:10]} · {len(chapters)} chapters · {len(files)} source files · {len(exercises)} exercise files OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="local fullstack-ax-ai-engineer clone with main and develop history")
    parser.add_argument("--ref", default="origin/main", help="Git revision to check (default: origin/main)")
    args = parser.parse_args()
    compare(args.repo, args.ref)
