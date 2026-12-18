#!/usr/bin/env python3
"""Add a mod to NTNH interactively.

Run `python dev/add-mod.py` and paste a GitHub, Modrinth or CurseForge link, or
the path to a local .jar. The script picks the file, downloads and verifies it,
writes the pinned `mods/<slug>.pw.toml`, adds the `packwiz-sources.json` entry,
handles client-only and raw mods, and runs `packwiz refresh`.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

_spec = importlib.util.spec_from_file_location("update_mods", Path(__file__).with_name("update-mods.py"))
updater = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(updater)

ROOT = updater.ROOT
SOURCES_FILE = updater.SOURCES_FILE
MODS = ROOT / "mods"
CLIENT_ONLY = ROOT / "server" / "client-only.txt"
SERVER_IGNORE = ROOT / "server" / "packwiz-server.ignore"
PACKAGE_RELEASE = ROOT / "dev" / "package-release.py"
MOD_CREDITS = ROOT / "docs" / "mod-credits.md"
PACK_AUDIT = ROOT / "docs" / "pack-audit.md"
CURSEFORGE_API = "https://api.curse.tools/v1/cf"
USER_AGENT = "NTNH-mod-adder/1.0"
JUNK_JAR = re.compile(r"(?i)[-_.+](?:sources|dev|deobf|api|javadoc|src|preshadow|slim)(?=[-_.+])")
RELEASE_TYPES = {1: "release", 2: "beta", 3: "alpha"}


class Abort(Exception):
    pass


# ---------------------------------------------------------------- prompts


def ask(prompt, default=None):
    suffix = f" [{default}]" if default not in (None, "") else ""
    try:
        value = input(f"{prompt}{suffix}: ").strip()
    except EOFError:
        raise Abort("no input")
    return value or (default if default is not None else "")


def confirm(prompt, default=True):
    value = ask(f"{prompt} ({'Y/n' if default else 'y/N'})").lower()
    return default if not value else value.startswith("y")


def choose(prompt, options, default=0):
    """options: list of (label, value). Returns the chosen value."""
    if len(options) == 1:
        print(f"{prompt}: {options[0][0]}")
        return options[0][1]
    print(f"{prompt}:")
    for index, (label, _) in enumerate(options, 1):
        print(f"  {index:>2}. {label}{'   <- default' if index - 1 == default else ''}")
    while True:
        value = ask("Number", str(default + 1))
        if value.isdigit() and 1 <= int(value) <= len(options):
            return options[int(value) - 1][1]
        print("  Enter one of the numbers above.")


# ---------------------------------------------------------------- helpers


def write_lf(path, text):
    """Write text keeping the file's line endings (the repository stores files as-is,
    `* -text`, with both LF and CRLF files). New files get LF, like Packwiz writes."""
    path = Path(path)
    crlf = path.exists() and b"\r\n" in path.read_bytes()
    with open(path, "w", encoding="utf-8", newline="\r\n" if crlf else "\n") as output:
        output.write(text)


def slugify(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def post_json(url, payload):
    """POST JSON, re-posting across redirects (curse.tools 302s every call)."""
    data = json.dumps(payload).encode()

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None

    opener = urllib.request.build_opener(NoRedirect)
    for _ in range(5):
        request = urllib.request.Request(
            url,
            data=data,
            headers={"User-Agent": USER_AGENT, "Content-Type": "application/json", "Accept": "application/json"},
        )
        try:
            with opener.open(request, timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code in (301, 302, 307, 308) and error.headers.get("Location"):
                location = urllib.parse.urljoin(url, error.headers["Location"])
                url = location.replace("http://", "https://", 1)
                continue
            raise
    raise RuntimeError(f"Too many redirects for {url}")


def get_json_or_none(api, url):
    try:
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def curseforge_fingerprint(data):
    """CurseForge's MurmurHash2 (seed 1) over the file with whitespace bytes removed."""
    data = data.translate(None, b"\t\n\r ")
    m, mask = 0x5BD1E995, 0xFFFFFFFF
    length = len(data)
    h = (1 ^ length) & mask
    whole = length - length % 4
    for (k,) in struct.iter_unpack("<I", data[:whole]):
        k = (k * m) & mask
        k ^= k >> 24
        k = (k * m) & mask
        h = ((h * m) & mask) ^ k
    tail = data[whole:]
    if len(tail) >= 3:
        h ^= tail[2] << 16
    if len(tail) >= 2:
        h ^= tail[1] << 8
    if tail:
        h ^= tail[0]
        h = (h * m) & mask
    h ^= h >> 13
    h = (h * m) & mask
    return h ^ (h >> 15)


def github_source(owner):
    return {"ntnewhorizons": "ntnh", "gtnewhorizons": "gtnh"}.get(owner.lower(), "github")


def side_from_curseforge(file):
    versions = {value.lower() for value in file.get("gameVersions", [])}
    return "client" if "client" in versions and "server" not in versions else "both"


# ---------------------------------------------------------------- providers


def github_credit(owner, repo, api):
    project = f"{owner}/{repo}"
    team = {"ntnh": "NTNH Team", "gtnh": "GTNH Team"}.get(github_source(owner), owner)
    credit = {"name": repo, "author": team, "url": f"https://github.com/{project}",
              "license": "N/A", "license_url": "N/A"}
    try:
        info = api.json(f"https://api.github.com/repos/{project}/license", github=True)
        if info.get("license", {}).get("spdx_id") not in (None, "NOASSERTION"):
            credit["license"] = info["license"]["name"]
        credit["license_url"] = info.get("html_url") or "N/A"
    except RuntimeError:
        pass  # no license file
    return credit


def resolve_github(owner, repo, tag, asset_name, api):
    project = f"{owner}/{repo}"
    print(f"Looking up GitHub releases of {project}...")
    releases = [release for release in api.github_releases(project, 3) if not release["draft"]]
    for release in releases:
        release["jars"] = [
            asset for asset in release.get("assets", [])
            if asset["name"].lower().endswith(".jar") and not JUNK_JAR.search(asset["name"])
        ]
    releases = [release for release in releases if release["jars"]]
    if not releases:
        raise Abort(f"{project} has no GitHub releases with a .jar asset")
    if tag:
        release = next((release for release in releases if release["tag_name"] == tag), None)
        if not release:
            raise Abort(f"Release {tag} of {project} has no usable .jar asset")
    else:
        releases.sort(key=lambda release: updater.parse_time(updater.github_time(release)), reverse=True)
        shown = releases[:15]
        default = next((index for index, release in enumerate(shown) if not release["prerelease"]), 0)
        release = choose(
            "Release",
            [
                (f"{release['tag_name']}{' (prerelease)' if release['prerelease'] else ''}"
                 f"  {(updater.github_time(release) or '')[:10]}", release)
                for release in shown
            ],
            default,
        )
    jars = release["jars"]
    if asset_name:
        jars = [asset for asset in jars if asset["name"] == asset_name] or jars
    asset = choose("JAR", [(asset["name"], asset) for asset in jars])
    candidate = {
        "source": github_source(owner),
        "project": project,
        "name": repo,
        "filename": asset["name"],
        "url": asset["browser_download_url"],
        "expected": {},
        "slug": slugify(repo),
        "side": "both",
        "version": release["tag_name"],
        "credit": github_credit(owner, repo, api),
    }
    try:
        _, _, _, _, regex = updater.github_asset_template(asset["browser_download_url"])
    except ValueError as error:
        print(f"\n! The automatic updater cannot track this asset: {error}.")
        if not confirm("Add it as a direct download instead (updates become manual)?"):
            raise Abort("cancelled")
        candidate["source"] = "direct"
        return candidate
    candidate["update"] = {"github": {"slug": project, "tag": release["tag_name"], "regex": regex}}
    return candidate


def resolve_modrinth(project_ref, version_ref, api):
    print(f"Looking up Modrinth project {project_ref}...")
    project = get_json_or_none(api, f"https://api.modrinth.com/v2/project/{urllib.parse.quote(project_ref)}")
    if not project:
        raise Abort(f"No Modrinth project {project_ref!r}")
    query = urllib.parse.urlencode(
        {"loaders": json.dumps(["forge"]), "game_versions": json.dumps([updater.MINECRAFT_VERSION])}
    )
    versions = api.json(f"https://api.modrinth.com/v2/project/{project['id']}/version?{query}")
    versions = [version for version in versions if updater.primary_modrinth_file(version)]
    if not versions:
        raise Abort(f"{project['title']} has no Forge {updater.MINECRAFT_VERSION} versions on Modrinth")
    versions.sort(key=lambda version: updater.parse_time(version["date_published"]), reverse=True)
    if version_ref:
        version = next(
            (v for v in versions if version_ref in (v["id"], v["version_number"])), None
        )
        if not version:
            raise Abort(f"Version {version_ref} is not a Forge {updater.MINECRAFT_VERSION} version of {project['title']}")
    else:
        shown = versions[:15]
        default = next((index for index, v in enumerate(shown) if v["version_type"] == "release"), 0)
        version = choose(
            "Version",
            [
                (f"{v['version_number']} ({v['version_type']})  {v['date_published'][:10]}"
                 f"  {updater.primary_modrinth_file(v)['filename']}", v)
                for v in shown
            ],
            default,
        )
    file = updater.primary_modrinth_file(version)
    side = "client" if project.get("server_side") == "unsupported" else "both"
    dependencies = [
        {"key": ("mod-id", dep["project_id"]), "id": dep["project_id"]}
        for dep in version.get("dependencies", [])
        if dep.get("dependency_type") == "required" and dep.get("project_id")
    ]
    for dep in dependencies:
        info = get_json_or_none(api, f"https://api.modrinth.com/v2/project/{dep['id']}")
        dep["name"] = info["title"] if info else dep["id"]
    return {
        "source": "modrinth",
        "name": project["title"],
        "filename": file["filename"],
        "url": file["url"],
        "expected": {k: v for k, v in file.get("hashes", {}).items() if k in ("sha1", "sha512")},
        "slug": project["slug"],
        "side": side,
        "version": version["version_number"],
        "mod-id": project["id"],
        "version-id": version["id"],
        "update": {"modrinth": {"mod-id": project["id"], "version": version["id"]}},
        "dependencies": dependencies,
        "credit": modrinth_credit(project, api),
    }


def modrinth_credit(project, api):
    page = f"https://modrinth.com/mod/{project['slug']}"
    license = project.get("license") or {}
    try:
        members = api.json(f"https://api.modrinth.com/v2/project/{project['id']}/members")
        owners = [m["user"]["username"] for m in members if m.get("role") == "Owner"] or \
                 [m["user"]["username"] for m in members]
    except RuntimeError:
        owners = []
    return {"name": project["title"], "author": " / ".join(owners[:2]), "url": page,
            "license": license.get("name")
            or re.sub(r"^LicenseRef-", "", license.get("id") or "N/A").replace("-", " "),
            "license_url": license.get("url") or page}


def resolve_curseforge(slug, project_id, file_id, api):
    if project_id is None:
        print(f"Looking up CurseForge project {slug}...")
        query = urllib.parse.urlencode({"gameId": 432, "classId": 6, "slug": slug})
        matches = api.json(f"{CURSEFORGE_API}/mods/search?{query}")["data"]
        if not matches:
            raise Abort(f"No CurseForge mod with slug {slug!r}")
        project = matches[0]
    else:
        project = api.json(f"{CURSEFORGE_API}/mods/{project_id}")["data"]
    if file_id:
        file = api.json(f"{CURSEFORGE_API}/mods/{project['id']}/files/{file_id}")["data"]
    else:
        files = [f for f in updater.curseforge_files(project["id"], api) if f.get("isAvailable", True)]
        if not files:
            raise Abort(f"{project['name']} has no {updater.MINECRAFT_VERSION} files on CurseForge")
        files.sort(key=lambda f: updater.parse_time(f["fileDate"]), reverse=True)
        shown = files[:15]
        default = next((index for index, f in enumerate(shown) if f["releaseType"] == 1), 0)
        file = choose(
            "File",
            [
                (f"{f['fileName']} ({RELEASE_TYPES.get(f['releaseType'], '?')})  {f['fileDate'][:10]}", f)
                for f in shown
            ],
            default,
        )
    url = file.get("downloadUrl")
    if not url:
        print("\n! The author disabled third-party downloads for this file. Using the CDN URL;"
              " the CurseForge export will list it as a manual download.")
        url = (f"https://edge.forgecdn.net/files/{file['id'] // 1000}/{file['id'] % 1000}/"
               f"{urllib.parse.quote(file['fileName'])}")
    dependencies = [
        {"key": ("project-id", dep["modId"]), "id": dep["modId"]}
        for dep in file.get("dependencies", [])
        if dep.get("relationType") == 3
    ]
    for dep in dependencies:
        try:
            dep["name"] = api.json(f"{CURSEFORGE_API}/mods/{dep['id']}")["data"]["name"]
        except RuntimeError:
            dep["name"] = str(dep["id"])
    return {
        "source": "curseforge",
        "name": project["name"],
        "filename": file["fileName"],
        "url": url,
        "expected": {
            {1: "sha1", 2: "md5"}[entry["algo"]]: entry["value"]
            for entry in file.get("hashes", [])
            if entry["algo"] in (1, 2)
        },
        "slug": project["slug"],
        "side": side_from_curseforge(file),
        "version": file["displayName"],
        "project-id": project["id"],
        "file-id": file["id"],
        "update": {"curseforge": {"project-id": project["id"], "file-id": file["id"]}},
        "dependencies": dependencies,
        "credit": curseforge_credit(project, api),
    }


def curseforge_credit(project, api):
    links = project.get("links") or {}
    page = links.get("websiteUrl") or f"https://www.curseforge.com/minecraft/mc-mods/{project['slug']}"
    credit = {"name": project["name"], "author": (project.get("authors") or [{"name": ""}])[0]["name"],
              "url": page, "license": "N/A", "license_url": f"{page}/license"}
    # CurseForge's API has no license; take it from the source repository when that is on GitHub.
    source = re.match(r"https?://github\.com/([^/]+)/([^/#?]+)", links.get("sourceUrl") or "")
    if source:
        credit["license"] = github_credit(source[1], source[2].removesuffix(".git"), api)["license"]
    return credit


def resolve_local(path, api):
    data = path.read_bytes()
    sha1 = hashlib.sha1(data).hexdigest()
    print("Searching Modrinth and CurseForge for this exact file...")
    found = None
    try:
        version = get_json_or_none(api, f"https://api.modrinth.com/v2/version_file/{sha1}?algorithm=sha1")
        if version and confirm(f"Found on Modrinth ({version['name']}). Add it from Modrinth?"):
            found = resolve_modrinth(version["project_id"], version["id"], api)
    except (urllib.error.URLError, RuntimeError) as error:
        print(f"  Modrinth lookup failed: {error}")
    if not found:
        try:
            result = post_json(f"{CURSEFORGE_API}/fingerprints/432", {"fingerprints": [curseforge_fingerprint(data)]})
            matches = result["data"]["exactMatches"]
            if matches and confirm(f"Found on CurseForge ({matches[0]['file']['displayName']}). Add it from CurseForge?"):
                found = resolve_curseforge(None, matches[0]["id"], matches[0]["file"]["id"], api)
        except (urllib.error.URLError, RuntimeError, KeyError) as error:
            print(f"  CurseForge lookup failed: {error}")
    if found:
        found["local"] = path
        return found

    print("\nThe file is not on Modrinth or CurseForge.")
    mode = choose(
        "How should it be distributed",
        [
            ("Raw mod: ship the JAR itself in the release archives (no Packwiz metadata)", "raw"),
            ("Direct download: I have a public URL for this exact file", "direct"),
            ("Cancel (use a GitHub link instead if it is released there)", None),
        ],
    )
    if not mode:
        raise Abort("cancelled")
    name = updater.file_brand(path.stem) or path.stem
    candidate = {
        "source": mode,
        "name": name,
        "filename": path.name,
        "expected": {"sha1": sha1},
        "slug": slugify(name),
        "side": "both",
        "version": path.stem,
        "local": path,
        "credit": {"name": name, "author": "", "url": "", "license": "N/A", "license_url": "N/A"},
    }
    if mode == "direct":
        candidate["url"] = ask("Download URL")
        if not candidate["url"].startswith("https://"):
            raise Abort("the URL must start with https://")
        candidate.pop("local")  # download it, so the hash check proves the URL serves this file
    return candidate


def resolve(reference, api):
    reference = reference.strip().strip('"').strip("'")
    path = Path(reference).expanduser()
    if reference.lower().endswith(".jar") and path.is_file():
        return resolve_local(path.resolve(), api)
    if not re.match(r"(?i)https?://", reference):
        reference = "https://" + reference
    url = urllib.parse.urlparse(reference)
    host = url.netloc.lower().removeprefix("www.")
    parts = [urllib.parse.unquote(part) for part in url.path.split("/") if part]

    if host == "github.com" and len(parts) >= 2:
        owner, repo = parts[0], parts[1].removesuffix(".git")
        tag = asset = None
        if len(parts) >= 5 and parts[2] == "releases" and parts[3] in ("tag", "download"):
            tag = parts[4]
            asset = parts[5] if parts[3] == "download" and len(parts) > 5 else None
        return resolve_github(owner, repo, tag, asset, api)
    if host == "modrinth.com" and len(parts) >= 2:
        version = parts[3] if len(parts) >= 4 and parts[2] == "version" else None
        return resolve_modrinth(parts[1], version, api)
    if host.endswith("curseforge.com") and "mc-mods" in parts:
        index = parts.index("mc-mods")
        slug = parts[index + 1]
        rest = parts[index + 2:]
        file_id = int(rest[1]) if len(rest) >= 2 and rest[0] in ("files", "download") and rest[1].isdigit() else None
        return resolve_curseforge(slug, None, file_id, api)
    raise Abort(f"Not a GitHub, Modrinth or CurseForge mod link, or an existing .jar: {reference}")


# ---------------------------------------------------------------- writing


def render_metafile(candidate, sha256):
    lines = [
        f"name = {updater.toml_string(Path(candidate['filename']).stem)}",
        f"filename = {updater.toml_string(candidate['filename'])}",
        f"side = {updater.toml_string(candidate['side'])}",
        "pin = true",
        "",
        "[download]",
        'hash-format = "sha256"',
        f"hash = {updater.toml_string(sha256)}",
        f"url = {updater.toml_string(candidate['url'])}",
    ]
    if candidate.get("update"):
        source, values = next(iter(candidate["update"].items()))
        lines += ["", f"[update.{source}]"]
        for key, value in values.items():
            lines.append(f"{key} = {value if isinstance(value, int) else updater.toml_string(value)}")
    return "\n".join(lines) + "\n"


def source_entry(candidate, path, sha256, metafile):
    entry = {"path": path, "source": candidate["source"], "url": candidate["url"]}
    if candidate["source"] == "curseforge":
        entry.update({"project-id": candidate["project-id"], "file-id": candidate["file-id"]})
    elif candidate["source"] == "modrinth":
        entry.update({"mod-id": candidate["mod-id"], "version": candidate["version-id"]})
    entry.update({"sha256": sha256, "side": candidate["side"], "metafile": metafile})
    if candidate["source"] in updater.GITHUB_SOURCES:
        entry["project"] = candidate["project"]
    return entry


def fetch_jar(candidate, destination):
    """Put the JAR at destination and return its sha256, checking provider hashes."""
    if candidate.get("local"):
        data = Path(candidate["local"]).read_bytes()
        for name, expected in candidate.get("expected", {}).items():
            if hashlib.new(name, data).hexdigest().lower() != expected.lower():
                raise Abort(f"{candidate['local']} does not match the provider's {name}")
        if Path(candidate["local"]).resolve() != destination.resolve():
            destination.write_bytes(data)
        return hashlib.sha256(data).hexdigest()
    print(f"Downloading {candidate['url']}...")
    with tempfile.TemporaryDirectory(prefix="ntnh-add-mod-") as temp:
        staged = Path(temp) / "mod.jar"
        try:
            sha256 = updater.download({**candidate, "metafile": candidate["filename"]}, staged)
        except RuntimeError as error:
            raise Abort(str(error))
        shutil.move(str(staged), str(destination))
    return sha256


def add_line(path, line, after=None):
    """Append line to a text file (after the last line matching `after`, if given)."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if line in lines:
        return
    position = len(lines)
    if after:
        matching = [index for index, value in enumerate(lines) if re.match(after, value)]
        if matching:
            position = matching[-1] + 1
    lines.insert(position, line)
    write_lf(path, "\n".join(lines) + "\n")


def add_raw_mod(relative):
    text = PACKAGE_RELEASE.read_text(encoding="utf-8")
    match = re.search(r"RAW_MODS = \((.*?)\n\)", text, re.S)
    if not match:
        raise Abort("RAW_MODS was not found in dev/package-release.py")
    if f'"{relative}"' in match.group(1):
        return
    insert = match.end() - 1
    text = text[:insert] + f'    "{relative}",\n' + text[insert:]
    write_lf(PACKAGE_RELEASE, text)


def table_rows(lines):
    return [index for index, line in enumerate(lines) if re.match(r"\| \d+ \|", line)]


def row_cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split(" | ")]


def add_table_row(path, cells):
    """Insert a row into a numbered docs table at its alphabetical place (by the
    name in the first cell after the number), then renumber the table."""
    lines = path.read_text(encoding="utf-8").splitlines()
    rows = table_rows(lines)
    name = cells[0] if path == MOD_CREDITS else cells[1]
    column = 1 if path == MOD_CREDITS else 2
    if any(row_cells(lines[index])[column].casefold() == name.casefold() for index in rows):
        print(f"  {path.relative_to(ROOT).as_posix()} already lists {name}, left unchanged.")
        return
    position = next(
        (index for index in rows if row_cells(lines[index])[column].casefold() > name.casefold()),
        (rows[-1] + 1) if rows else len(lines),
    )
    lines.insert(position, "| 0 | " + " | ".join(cell.replace("|", "/") for cell in cells) + " |")
    for number, index in enumerate(table_rows(lines), 1):
        lines[index] = re.sub(r"^\| \d+ \|", f"| {number} |", lines[index])
    write_lf(path, "\n".join(lines) + "\n")


def ask_credit(credit):
    print("\nCredits for docs/mod-credits.md and docs/pack-audit.md (Enter keeps the value):")
    return {
        "name": ask("  Mod name", credit["name"]),
        "author": ask("  Author(s)", credit["author"]),
        "url": ask("  Project URL", credit["url"]),
        "license": ask("  License", credit["license"]),
        "license_url": ask("  License URL", credit["license_url"]),
    }


def write_credit(credit, relative):
    add_table_row(MOD_CREDITS, [credit["name"], credit["author"] or "N/A", credit["url"] or "N/A",
                                credit["license"] or "N/A", credit["license_url"] or "N/A"])
    add_table_row(PACK_AUDIT, [relative, credit["name"], credit["license"] or "N/A"])


def packwiz_binary(explicit):
    for candidate in (explicit, ROOT / "packwiz.exe", ROOT / "packwiz", "packwiz.exe", "packwiz"):
        if candidate and (Path(candidate).is_file() or shutil.which(str(candidate))):
            return str(candidate)
    return None


# ---------------------------------------------------------------- main


def main():
    parser = argparse.ArgumentParser(description="Interactively add a mod to NTNH")
    parser.add_argument("reference", nargs="?", help="GitHub/Modrinth/CurseForge link or path to a .jar")
    parser.add_argument("--packwiz", default=os.environ.get("PACKWIZ_BIN"))
    parser.add_argument("--github-token")
    args = parser.parse_args()

    sources = json.loads(SOURCES_FILE.read_text())
    api = updater.API(updater.github_token(args.github_token))
    reference = args.reference or ask("Mod link (GitHub / Modrinth / CurseForge) or path to a local .jar")
    if not reference:
        raise Abort("nothing to add")
    candidate = resolve(reference, api)

    # Duplicates
    for item in sources:
        same_project = any(
            key in candidate and item.get(key) == candidate[key] for key in ("project", "mod-id", "project-id")
        )
        if same_project:
            print(f"\n! This project is already in the pack: {item['path']} ({item['metafile']}).")
            print("  Use `python dev/update-mods.py --only <slug> --apply` to update it instead.")
            if not confirm("Add it anyway?", default=False):
                raise Abort("cancelled")
    jar = MODS / candidate["filename"]
    if jar.exists() and not (candidate.get("local") and jar.resolve() == Path(candidate["local"]).resolve()):
        raise Abort(f"{jar.relative_to(ROOT).as_posix()} already exists")

    for dep in candidate.get("dependencies", []):
        key, value = dep["key"]
        wanted = slugify(dep["name"]).replace("-", "")
        present = any(
            item.get(key) == value
            or wanted in slugify(Path(item["metafile"]).name.removesuffix(".pw.toml")).replace("-", "")
            or wanted in slugify(Path(item["path"]).name).replace("-", "")
            for item in sources
        )
        print(f"Required dependency: {dep['name']} - "
              f"{'in the pack' if present else 'not found in the pack, check it and add it too'}")

    raw = candidate["source"] == "raw"
    while not raw:
        slug = slugify(ask("Metadata slug (mods/<slug>.pw.toml)", candidate["slug"]))
        if slug and not (MODS / f"{slug}.pw.toml").exists():
            break
        print(f"  mods/{slug}.pw.toml already exists, pick another slug.")
    candidate["side"] = choose(
        "Side",
        [("both (client and server)", "both"), ("client only", "client")],
        0 if candidate["side"] == "both" else 1,
    )
    brand = updater.file_brand(Path(candidate["filename"]).stem)
    pattern = f"mods/{brand}*.jar" if brand else f"mods/{candidate['filename']}"
    if candidate["side"] == "client":
        pattern = ask("Pattern for server/client-only.txt", pattern)

    credit = ask_credit(candidate["credit"])

    relative = f"mods/{candidate['filename']}"
    print("\nSummary")
    print(f"  Mod:      {candidate['name']} {candidate['version']}")
    print(f"  Source:   {candidate['source']}{' (' + candidate['url'] + ')' if candidate.get('url') else ''}")
    print(f"  JAR:      {relative}")
    print(f"  Side:     {candidate['side']}")
    if raw:
        print("  Raw mod:  added to RAW_MODS in dev/package-release.py"
              + ("" if candidate["side"] == "client" else " and server/packwiz-server.ignore"))
    else:
        print(f"  Metadata: mods/{slug}.pw.toml (pinned) + packwiz-sources.json")
    if candidate["side"] == "client":
        print(f"  Server:   {pattern} added to server/client-only.txt")
    print(f"  Credits:  {credit['name']} | {credit['author']} | {credit['license']}"
          " -> docs/mod-credits.md, docs/pack-audit.md")
    if not confirm("\nAdd it?"):
        raise Abort("cancelled")

    sha256 = fetch_jar(candidate, jar)
    if raw:
        add_raw_mod(relative)
        if candidate["side"] != "client":
            ignore = f"!/mods/{brand}-*.jar" if brand else f"!/{relative}"
            add_line(SERVER_IGNORE, ignore, after=r"!/mods/")
    else:
        metafile = f"mods/{slug}.pw.toml"
        write_lf(ROOT / metafile, render_metafile(candidate, sha256))
        sources.append(source_entry(candidate, relative, sha256, metafile))
        write_lf(SOURCES_FILE, json.dumps(sources, indent=2) + "\n")
    if candidate["side"] == "client":
        add_line(CLIENT_ONLY, pattern, after=r"mods/")
    write_credit(credit, relative)
    print(f"Added {relative}.")

    if not raw:
        packwiz = packwiz_binary(args.packwiz)
        if packwiz:
            subprocess.run([packwiz, "refresh"], cwd=ROOT, check=True)
        else:
            print("! Packwiz not found; run `packwiz refresh` yourself.")
    print("\nStill to do by hand: configs/scripts for the mod and a CHANGELOG.md line,"
          " then review `git status` and `git diff`.")


if __name__ == "__main__":
    try:
        main()
    except Abort as error:
        print(f"Aborted: {error}")
        sys.exit(1)
    except (RuntimeError, urllib.error.URLError) as error:
        print(f"Failed: {error}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nAborted.")
        sys.exit(1)
