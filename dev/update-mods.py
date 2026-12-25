#!/usr/bin/env python3
import argparse
import concurrent.futures
import datetime as dt
import fnmatch
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tempfile
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request


ROOT = Path(__file__).resolve().parent.parent
SOURCES_FILE = ROOT / "packwiz-sources.json"
MINECRAFT_VERSION = "1.7.10"
GITHUB_SOURCES = {"ntnh", "gtnh", "github"}


class HTMLTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in {"br", "p", "div", "li", "h1", "h2", "h3", "pre"}:
            self.parts.append("\n")
        if tag == "li":
            self.parts.append("- ")

    def handle_endtag(self, tag):
        if tag in {"p", "div", "li", "h1", "h2", "h3", "pre"}:
            self.parts.append("\n")

    def handle_data(self, data):
        self.parts.append(data)

    def text(self):
        value = "".join(self.parts).replace("\r", "")
        value = re.sub(r"[ \t]+\n", "\n", value)
        value = re.sub(r"\n{3,}", "\n\n", value)
        return value.strip()


def parse_time(value):
    if not value:
        return dt.datetime.min.replace(tzinfo=dt.timezone.utc)
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))


MINECRAFT_TOKEN = re.compile(r"(?i)(?:mc)?1\.7\.(?:10|x)")
# A trailing build number counts too: OpenFM "0.1.0-45" is (0, 1, 0, 45).
VERSION_NUMBER = re.compile(r"(?<![0-9A-Za-z])[vV]?(\d+(?:\.\d+)+)(?:[-_+](\d+))?(?![0-9A-Za-z])")


def version_key(label):
    """Numeric version of a release label, or None when it has none.

    The Minecraft version (1.7.10) is ignored, so "modularui2-2.4.7-1.7.10" gives
    (2, 4, 7). Commit-hash snapshots such as "c49b5f4-snapshot" give None.
    """
    if not label:
        return None
    match = VERSION_NUMBER.search(MINECRAFT_TOKEN.sub(" ", label))
    if not match:
        return None
    parts = [int(part) for part in match.group(1).split(".")]
    if match.group(2):
        parts.append(int(match.group(2)))
    while len(parts) > 1 and parts[-1] == 0:
        parts.pop()
    return tuple(parts)


def is_newer(candidate_label, candidate_time, current_label, current_time):
    """Order releases by version number, falling back to publish time.

    Publish time alone is wrong when a project backports a fix to an older line:
    MrTJPCore 1.3.8 was published after 1.4.1, and the updater downgraded to it.
    """
    candidate_key = version_key(candidate_label)
    current_key = version_key(current_label)
    if candidate_key and current_key and candidate_key != current_key:
        return candidate_key > current_key
    return parse_time(candidate_time) > parse_time(current_time)


def newest(entries, label, time):
    best = None
    for entry in entries:
        if best is None or is_newer(label(entry), time(entry), label(best), time(best)):
            best = entry
    return best


def toml_string(value):
    return json.dumps(value, ensure_ascii=True)


def github_token(explicit):
    if explicit:
        return explicit
    if os.environ.get("GITHUB_TOKEN"):
        return os.environ["GITHUB_TOKEN"]
    try:
        return subprocess.check_output(["gh", "auth", "token"], text=True, stderr=subprocess.DEVNULL).strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None


class API:
    def __init__(self, token=None):
        self.token = token

    def json(self, url, github=False):
        headers = {"User-Agent": "NTNH-mod-updater/1.0", "Accept": "application/json"}
        if github:
            headers.update(
                {
                    "Accept": "application/vnd.github+json",
                    "X-GitHub-Api-Version": "2022-11-28",
                }
            )
            if self.token:
                headers["Authorization"] = f"Bearer {self.token}"
        last_error = None
        for attempt in range(4):
            try:
                request = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(request, timeout=120) as response:
                    return json.load(response)
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
                last_error = error
                time.sleep(2**attempt)
        raise RuntimeError(f"Failed to request {url}: {last_error}")

    def github_releases(self, project, pages):
        releases = []
        for page in range(1, pages + 1):
            batch = self.json(
                f"https://api.github.com/repos/{project}/releases?per_page=100&page={page}", github=True
            )
            releases.extend(batch)
            if len(batch) < 100:
                break
        return releases


def channel_allows(current, candidate, include_prereleases=False):
    if include_prereleases:
        return True
    ranks = {"release": 0, "beta": 1, "alpha": 2}
    return ranks.get(candidate, 2) <= ranks.get(current, 0)


def github_asset_template(url):
    path = urllib.parse.urlparse(url).path
    marker = "/releases/download/"
    if marker not in path:
        raise ValueError("not a GitHub release asset URL")
    remainder = path.split(marker, 1)[1]
    encoded_tag, encoded_asset = remainder.split("/", 1)
    tag = urllib.parse.unquote(encoded_tag)
    asset = urllib.parse.unquote(encoded_asset)
    for version in (tag, tag.removeprefix("v")):
        if version and version in asset:
            prefix, suffix = asset.split(version, 1)
            regex = "^" + re.escape(prefix) + ".+" + re.escape(suffix) + "$"
            return tag, asset, prefix, suffix, regex
    raise ValueError(f"release tag {tag!r} is not present in asset {asset!r}")


def matching_github_asset(release, prefix, suffix):
    variants = [release["tag_name"], release["tag_name"].removeprefix("v")]
    names = {prefix + version + suffix for version in variants if version}
    matches = [asset for asset in release.get("assets", []) if asset["name"] in names]
    return matches[0] if len(matches) == 1 else None


def minecraft_track(value):
    match = re.search(r"(?:^|[+_-])(1\.7(?:\.10|\.x))(?:$|[+_-])", value, re.IGNORECASE)
    return match.group(1).lower() if match else None


def file_brand(filename_stem):
    match = re.match(r"^(?P<slug>.+?)(?P<sep>[\s_\-._]+)(?P<version>[vV]?[\d_\-._]+)", filename_stem)
    if not match:
        return None
    slug = match["slug"].strip("_-. ")
    return slug if re.search(r"[A-Za-z]", slug) else None


def metafile_rename(source_item, update):
    """Return a new pinned metafile name when the provider renamed the mod itself.

    Guarded so it only fires when the metadata stem matches the current download
    identity (for example a mod called fentlib.pw.toml hosting fentlib-0.0.55.jar),
    the new file brand differs from that stem, and the target slot is free. This
    skips all version bumps and metadata deliberately named against convention.
    """
    metafile = PurePosixPath(source_item["metafile"])
    stem = metafile.name.removesuffix(".pw.toml") or metafile.stem
    old_name = Path(source_item["path"]).name
    if not old_name.lower().startswith(stem.lower()):
        return None
    slug = file_brand(Path(update["filename"]).stem)
    if not slug or slug.lower() == stem.lower():
        return None
    proposed = (metafile.parent / f"{slug}.pw.toml").as_posix()
    if (ROOT / proposed).exists():
        print(f"RENAME SKIPPED {metafile.as_posix()}: {proposed} already exists", flush=True)
        return None
    print(f"RENAME {metafile.as_posix()} -> {proposed}", flush=True)
    return proposed


def github_time(release):
    return release.get("published_at") or release.get("created_at")


def plan_github(item, api, args):
    current_tag, current_asset, prefix, suffix, regex = github_asset_template(item["url"])
    track = minecraft_track(current_tag) or minecraft_track(current_asset)
    releases = api.github_releases(item["project"], args.max_github_pages)
    releases = [release for release in releases if not release["draft"]]
    releases.sort(key=lambda release: parse_time(release.get("published_at") or release.get("created_at")))
    current_index = next((index for index, release in enumerate(releases) if release["tag_name"] == current_tag), None)
    if current_index is None:
        return {"status": "manual", "reason": f"GitHub tag {current_tag} was not found"}
    current = releases[current_index]
    eligible = []
    for release in releases:
        if release is current or not is_newer(
            release["tag_name"], github_time(release), current_tag, github_time(current)
        ):
            continue
        if release["prerelease"] and not (args.include_prereleases or current["prerelease"]):
            continue
        asset = matching_github_asset(release, prefix, suffix)
        if asset and track and track not in {
            minecraft_track(release["tag_name"]),
            minecraft_track(asset["name"]),
        }:
            asset = None
        if asset:
            eligible.append((release, asset))
    if not eligible:
        return {"status": "current", "version": current_tag}
    target_release, target_asset = newest(
        eligible, lambda entry: entry[0]["tag_name"], lambda entry: github_time(entry[0])
    )
    changes = [
        {
            "version": release["tag_name"],
            "url": release["html_url"],
            "body": (release.get("body") or "No changelog supplied.").strip(),
        }
        for release, _ in eligible
        if release is target_release
        or not is_newer(
            release["tag_name"], github_time(release),
            target_release["tag_name"], github_time(target_release),
        )
    ]
    return {
        "status": "update",
        "old_version": current_tag,
        "new_version": target_release["tag_name"],
        "filename": target_asset["name"],
        "url": target_asset["browser_download_url"],
        "changes": changes,
        "update": {
            "github": {
                "slug": item["project"],
                "tag": target_release["tag_name"],
                "regex": regex,
            }
        },
    }


def primary_modrinth_file(version):
    files = version.get("files", [])
    primary = [file for file in files if file.get("primary")]
    if len(primary) == 1:
        return primary[0]
    jars = [
        file
        for file in files
        if file["filename"].endswith(".jar")
        and not re.search(r"(?:sources|dev|api|javadoc)\.jar$", file["filename"], re.IGNORECASE)
    ]
    return jars[0] if len(jars) == 1 else None


def plan_modrinth(item, api, args):
    query = urllib.parse.urlencode(
        {
            "loaders": json.dumps(["forge"]),
            "game_versions": json.dumps([MINECRAFT_VERSION]),
        }
    )
    versions = api.json(f"https://api.modrinth.com/v2/project/{item['mod-id']}/version?{query}")
    versions.sort(key=lambda version: parse_time(version["date_published"]))
    current_index = next((index for index, version in enumerate(versions) if version["id"] == item["version"]), None)
    if current_index is None:
        return {"status": "manual", "reason": f"Modrinth version {item['version']} was not found"}
    current = versions[current_index]
    eligible = [
        version
        for version in versions
        if version is not current
        and is_newer(
            version["version_number"], version["date_published"],
            current["version_number"], current["date_published"],
        )
        and channel_allows(current["version_type"], version["version_type"], args.include_prereleases)
        and primary_modrinth_file(version)
    ]
    if not eligible:
        return {"status": "current", "version": current["version_number"]}
    target = newest(eligible, lambda version: version["version_number"], lambda version: version["date_published"])
    eligible = [
        version
        for version in eligible
        if version is target
        or not is_newer(
            version["version_number"], version["date_published"],
            target["version_number"], target["date_published"],
        )
    ]
    file = primary_modrinth_file(target)
    changes = [
        {
            "version": version["version_number"],
            "url": f"https://modrinth.com/mod/{item['mod-id']}/version/{version['id']}",
            "body": (version.get("changelog") or "No changelog supplied.").strip(),
        }
        for version in eligible
    ]
    return {
        "status": "update",
        "old_version": current["version_number"],
        "new_version": target["version_number"],
        "filename": file["filename"],
        "url": file["url"],
        "expected": file.get("hashes", {}),
        "changes": changes,
        "update": {"modrinth": {"mod-id": item["mod-id"], "version": target["id"]}},
    }


def curseforge_files(project_id, api):
    files = []
    index = 0
    while True:
        query = urllib.parse.urlencode(
            {"gameVersion": MINECRAFT_VERSION, "index": index, "pageSize": 50}
        )
        response = api.json(f"https://api.curse.tools/v1/cf/mods/{project_id}/files?{query}")
        files.extend(response["data"])
        pagination = response["pagination"]
        index += pagination["resultCount"]
        if index >= pagination["totalCount"] or pagination["resultCount"] == 0:
            break
    return files


def curseforge_changelog(project_id, file_id, api):
    response = api.json(
        f"https://api.curse.tools/v1/cf/mods/{project_id}/files/{file_id}/changelog?raw=true"
    )
    body = response.get("data") or ""
    if "<" in body and ">" in body:
        parser = HTMLTextExtractor()
        parser.feed(body)
        body = parser.text()
    return body.strip() or "No changelog supplied."


def plan_curseforge(item, api, args):
    project_id = item["project-id"]
    project = api.json(f"https://api.curse.tools/v1/cf/mods/{project_id}")["data"]
    current_file = api.json(
        f"https://api.curse.tools/v1/cf/mods/{project_id}/files/{item['file-id']}"
    )["data"]
    files = curseforge_files(project_id, api)
    files = [
        file
        for file in files
        if file.get("isAvailable", True)
        and channel_allows(
            {1: "release", 2: "beta", 3: "alpha"}.get(current_file["releaseType"], "alpha"),
            {1: "release", 2: "beta", 3: "alpha"}.get(file["releaseType"], "alpha"),
            args.include_prereleases,
        )
    ]
    files.sort(key=lambda file: parse_time(file["fileDate"]))
    eligible = [
        file
        for file in files
        if file["id"] != current_file["id"]
        and is_newer(file["displayName"], file["fileDate"], current_file["displayName"], current_file["fileDate"])
    ]
    if not eligible:
        return {"status": "current", "version": current_file["displayName"]}
    target = newest(eligible, lambda file: file["displayName"], lambda file: file["fileDate"])
    eligible = [
        file
        for file in eligible
        if file is target
        or not is_newer(file["displayName"], file["fileDate"], target["displayName"], target["fileDate"])
    ]
    if not target.get("downloadUrl"):
        return {
            "status": "manual",
            "reason": f"CurseForge file {target['id']} requires a manual download",
        }
    changes = [
        {
            "version": file["displayName"],
            "url": f"https://www.curseforge.com/minecraft/mc-mods/{project['slug']}/files/{file['id']}",
            "body": curseforge_changelog(project_id, file["id"], api),
        }
        for file in eligible
    ]
    hashes = {
        {1: "sha1", 2: "md5"}[entry["algo"]]: entry["value"]
        for entry in target.get("hashes", [])
        if entry["algo"] in {1, 2}
    }
    return {
        "status": "update",
        "old_version": current_file["displayName"],
        "new_version": target["displayName"],
        "filename": target["fileName"],
        "url": target["downloadUrl"],
        "expected": hashes,
        "changes": changes,
        "update": {
            "curseforge": {"project-id": project_id, "file-id": target["id"]}
        },
    }


def matches_only(item, patterns):
    if not patterns:
        return True
    values = [
        item["path"],
        item["metafile"],
        PurePosixPath(item["metafile"]).stem,
        item.get("project", ""),
        item.get("mod-id", ""),
    ]
    normalized_patterns = [
        pattern if any(character in pattern for character in "*?[") else f"*{pattern}*"
        for pattern in patterns
    ]
    return any(
        fnmatch.fnmatch(value.lower(), pattern.lower())
        for pattern in normalized_patterns
        for value in values
    )


def hold_reason(item):
    note = item.get("hold")
    if isinstance(note, str) and note.strip():
        return note.strip()
    return "marked held"


def plan_item(item, api, args):
    try:
        if item["source"] in GITHUB_SOURCES:
            result = plan_github(item, api, args)
        elif item["source"] == "modrinth":
            result = plan_modrinth(item, api, args)
        elif item["source"] == "curseforge":
            result = plan_curseforge(item, api, args)
        else:
            result = {"status": "manual", "reason": "No automatic update provider"}
    except Exception as error:
        result = {"status": "error", "reason": str(error)}
    return {**item, **result}


def download(update, destination):
    headers = {"User-Agent": "NTNH-mod-updater/1.0"}
    request = urllib.request.Request(update["url"], headers=headers)
    hashes = {name: hashlib.new(name) for name in {"sha256", *update.get("expected", {}).keys()}}
    with urllib.request.urlopen(request, timeout=300) as response, destination.open("wb") as output:
        while chunk := response.read(1024 * 1024):
            output.write(chunk)
            for digest in hashes.values():
                digest.update(chunk)
    actual = {name: digest.hexdigest() for name, digest in hashes.items()}
    for name, expected in update.get("expected", {}).items():
        if actual[name].lower() != expected.lower():
            raise RuntimeError(
                f"{update['metafile']}: downloaded {name} {actual[name]} does not match {expected}"
            )
    return actual["sha256"]


def render_metafile(path, update, sha256):
    current = tomllib.loads(path.read_text())
    lines = [
        f"name = {toml_string(Path(update['filename']).stem)}",
        f"filename = {toml_string(update['filename'])}",
        f"side = {toml_string(current.get('side', 'both'))}",
        "pin = true",
        "",
        "[download]",
        'hash-format = "sha256"',
        f"hash = {toml_string(sha256)}",
        f"url = {toml_string(update['url'])}",
    ]
    source, values = next(iter(update["update"].items()))
    lines += ["", f"[update.{source}]"]
    for key, value in values.items():
        lines.append(f"{key} = {value if isinstance(value, int) else toml_string(value)}")
    return "\n".join(lines) + "\n"


PULL_REQUEST_LINE = re.compile(
    r"^(?P<title>.+?) by @(?P<author>[\w.-]+(?:\[bot\])?) in (?P<url>https://github\.com/\S+/pull/(?P<number>\d+))$"
)
NOISE_LINE = re.compile(
    r"(?i)^(?:\*\*)?full changelog|^automated release build|^no changelog supplied|"
    r"^(?:changelog|changes|what'?s changed)\s*:?$|^-{3,}$"
)
DEPENDENCY_BUMP = re.compile(r"(?i)^(?:bump|update|upgrade)\b.*\b(?:dependenc(?:y|ies)|deps|gradle|buildscript)\b")
SKIPPED_SECTIONS = ("new contributors",)


def changelog_items(body):
    """Turn release notes into short bullet lines without GitHub boilerplate."""
    items = []
    skipping = False
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    for raw in body.splitlines():
        line = raw.strip()
        if not line:
            continue
        heading = re.match(r"^#+\s*(.*?)\s*#*$", line)
        if heading:
            skipping = heading.group(1).lower().startswith(SKIPPED_SECTIONS)
            continue
        if skipping or NOISE_LINE.search(line):
            continue
        line = re.sub(r"^(?:[-*+]|\d+\.)\s+", "", line).strip()
        pull = PULL_REQUEST_LINE.match(line)
        if pull:
            if pull["author"].endswith("[bot]"):
                continue
            line = f"{pull['title']} ([#{pull['number']}]({pull['url']}))"
        if line and not DEPENDENCY_BUMP.search(line):
            items.append(line)
    return items


def changelog_link(update):
    project = update.get("project")
    if update["source"] in GITHUB_SOURCES and project:
        return f"https://github.com/{project}/compare/{update['old_version']}...{update['new_version']}"
    if update["changes"]:
        return update["changes"][-1]["url"]
    return None


def write_changelog(path, updates, manual, held):
    generated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    lines = ["# Mod Update Changelog", "", f"{generated} · {len(updates)} mods updated", ""]
    for update in sorted(updates, key=lambda update: PurePosixPath(update["metafile"]).name.lower()):
        name = PurePosixPath(update["metafile"]).name.removesuffix(".pw.toml")
        link = changelog_link(update)
        title = f"[{name}]({link})" if link else name
        old_version, new_version = (
            re.sub(r"\.jar$", "", update[key]) for key in ("old_version", "new_version")
        )
        lines += [f"### {title} `{old_version}` → `{new_version}`", ""]
        items = []
        for release in update["changes"]:
            for item in changelog_items(release["body"]):
                if item not in items:
                    items.append(item)
        if not items:
            items = ["No release notes."]
        lines += [f"- {item}" for item in items]
        lines.append("")
    if held:
        lines += ["## Held", ""]
        lines += [f"- `{PurePosixPath(item['metafile']).name}`: {hold_reason(item)}" for item in held]
        lines.append("")
    if manual:
        lines += ["## Check manually", ""]
        reasons = {}
        for item in manual:
            reasons.setdefault(item["reason"], []).append(f"`{PurePosixPath(item['metafile']).name}`")
        lines += [f"- {reason}: {', '.join(names)}" for reason, names in reasons.items()]
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def apply_updates(updates, manual, held, sources, args):
    packwiz = shutil.which(args.packwiz)
    if not packwiz:
        raise RuntimeError(f"Packwiz executable not found: {args.packwiz}")
    with tempfile.TemporaryDirectory(prefix="ntnh-mod-update-") as temp_dir:
        temp = Path(temp_dir)
        staged = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.download_workers) as executor:
            futures = {}
            for index, update in enumerate(updates):
                destination = temp / f"{index}.jar"
                futures[executor.submit(download, update, destination)] = (update, destination)
            for future in concurrent.futures.as_completed(futures):
                update, destination = futures[future]
                staged[update["metafile"]] = (destination, future.result())

        by_metafile = {item["metafile"]: item for item in sources}
        old_paths = []
        for update in updates:
            source_item = by_metafile[update["metafile"]]
            old_path = ROOT / source_item["path"]
            new_path = old_path.with_name(update["filename"])
            new_path.parent.mkdir(parents=True, exist_ok=True)
            staged_path, sha256 = staged[update["metafile"]]
            # shutil.move handles cross-device moves (/tmp vs repo on
            # different filesystems); os.replace does not (Errno 18).
            shutil.move(str(staged_path), str(new_path))
            if old_path != new_path:
                old_paths.append(old_path)

            old_metafile = source_item["metafile"]
            update["metafile"] = update.get("new_metafile") or old_metafile
            metafile = ROOT / update["metafile"]
            metafile.parent.mkdir(parents=True, exist_ok=True)
            metafile.write_text(render_metafile(ROOT / old_metafile, update, sha256))
            source_item["metafile"] = update["metafile"]
            if update["metafile"] != old_metafile:
                (ROOT / old_metafile).unlink()
            source_item.update(
                {
                    "path": new_path.relative_to(ROOT).as_posix(),
                    "url": update["url"],
                    "sha256": sha256,
                }
            )
            source_item.pop("project-id", None)
            source_item.pop("file-id", None)
            source_item.pop("mod-id", None)
            source_item.pop("version", None)
            source_item.pop("project", None)
            source_name, values = next(iter(update["update"].items()))
            if source_name == "github":
                source_item["project"] = values["slug"]
            else:
                source_item.update(values)

        for old_path in old_paths:
            old_path.unlink(missing_ok=True)
        SOURCES_FILE.write_text(json.dumps(sources, indent=2) + "\n")
        write_changelog(ROOT / args.changelog, updates, manual, held)
        subprocess.run([packwiz, "refresh"], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(
        description="Plan or apply pinned NTNH mod updates and aggregate their changelogs"
    )
    parser.add_argument("--apply", action="store_true", help="Apply the planned updates")
    parser.add_argument(
        "--include-prereleases", action="store_true", help="Allow beta, alpha, and GitHub prereleases"
    )
    parser.add_argument("--only", action="append", default=[], help="Only process matching mod globs")
    parser.add_argument("--changelog", default="MOD_UPDATE_CHANGELOG.md")
    default_packwiz = "packwiz.exe" if os.name == "nt" else "packwiz"
    parser.add_argument("--packwiz", default=os.environ.get("PACKWIZ_BIN", default_packwiz))
    parser.add_argument("--github-token")
    parser.add_argument("--max-github-pages", type=int, default=10)
    parser.add_argument("--download-workers", type=int, default=4)
    args = parser.parse_args()

    sources = json.loads(SOURCES_FILE.read_text())
    selected = [item for item in sources if matches_only(item, args.only)]
    held = [item for item in selected if item.get("hold")]
    selected = [item for item in selected if not item.get("hold")]
    token = github_token(args.github_token)
    if any(item["source"] in GITHUB_SOURCES for item in selected) and not token:
        raise RuntimeError("GitHub authentication is required; run `gh auth login` or set GITHUB_TOKEN")
    api = API(token)

    plans = []
    for index, item in enumerate(selected, 1):
        print(f"[{index}/{len(selected)}] Checking {item['metafile']}...", flush=True)
        plans.append(plan_item(item, api, args))

    updates = [item for item in plans if item["status"] == "update"]
    manual = [item for item in plans if item["status"] == "manual"]
    errors = [item for item in plans if item["status"] == "error"]
    current = [item for item in plans if item["status"] == "current"]
    print(
        f"\nUpdates: {len(updates)}; current: {len(current)}; "
        f"manual: {len(manual)}; held: {len(held)}; errors: {len(errors)}"
    )
    for update in updates:
        print(f"UPDATE {update['metafile']}: {update['old_version']} -> {update['new_version']}")
        update["new_metafile"] = metafile_rename(update, update)
    for item in held:
        print(f"HELD {item['metafile']}: {hold_reason(item)}")
    for item in manual:
        print(f"MANUAL {item['metafile']}: {item['reason']}")
    for item in errors:
        print(f"ERROR {item['metafile']}: {item['reason']}")

    if not args.apply:
        print("\nDry run only. Re-run with --apply to download, update, re-pin, and write the changelog.")
        return
    if errors:
        raise RuntimeError("Refusing to apply updates while provider checks have errors")
    apply_updates(updates, manual, held, sources, args)
    print(f"\nApplied {len(updates)} updates and wrote {args.changelog}.")


if __name__ == "__main__":
    main()
