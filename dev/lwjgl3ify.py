#!/usr/bin/env python3
"""Download and verify the pinned LWJGL3ify files used by the Java 17+ builds.

The version and SHA-256 of every file live in dev/lwjgl3ify.json. To update
LWJGL3ify, change the version and file names there, run
``python3 dev/lwjgl3ify.py fetch --update-hashes`` and review the diff.

Prints ``key=path`` lines, one per file, so shell scripts can source them.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import urllib.request


ROOT = Path(__file__).resolve().parent.parent
LOCK = Path(__file__).resolve().parent / "lwjgl3ify.json"
DEFAULT_CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "ntnh" / "lwjgl3ify"


def load_lock():
    return json.loads(LOCK.read_text(encoding="utf-8"))


def file_url(lock, entry):
    repository, version = lock["repository"], lock["version"]
    if entry.get("source"):
        return f"https://raw.githubusercontent.com/{repository}/{version}/{entry['name']}"
    return f"https://github.com/{repository}/releases/download/{version}/{entry['name']}"


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url, target):
    part = target.with_name(target.name + ".part")
    request = urllib.request.Request(url, headers={"User-Agent": "ntnh-release-build"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=120) as response, part.open("wb") as output:
                shutil.copyfileobj(response, output, length=1024 * 1024)
            part.replace(target)
            return
        except OSError:
            part.unlink(missing_ok=True)
            if attempt == 2:
                raise


def fetch(dest=None, update_hashes=False):
    """Return {key: Path} for every pinned file, downloading what is missing."""
    lock = load_lock()
    dest = Path(dest or DEFAULT_CACHE / lock["version"])
    dest.mkdir(parents=True, exist_ok=True)
    paths = {}
    changed = False
    for key, entry in lock["files"].items():
        target = dest / entry["name"]
        if target.is_file() and sha256(target) != entry["sha256"]:
            target.unlink()
        if not target.is_file():
            download(file_url(lock, entry), target)
        actual = sha256(target)
        if actual != entry["sha256"]:
            if not update_hashes:
                target.unlink()
                raise RuntimeError(
                    f"SHA-256 mismatch for {entry['name']}: expected {entry['sha256']}, got {actual}"
                )
            entry["sha256"] = actual
            changed = True
        paths[key] = target
    if changed:
        LOCK.write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8")
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    fetch_parser = sub.add_parser("fetch", help="download and verify every pinned file")
    fetch_parser.add_argument("--dest", type=Path, help=f"target folder (default: {DEFAULT_CACHE}/<version>)")
    fetch_parser.add_argument(
        "--update-hashes", action="store_true",
        help="record new hashes in dev/lwjgl3ify.json instead of failing (use after a version bump)",
    )
    args = parser.parse_args()
    for key, path in fetch(args.dest, args.update_hashes).items():
        print(f"{key}={path}")


if __name__ == "__main__":
    main()
