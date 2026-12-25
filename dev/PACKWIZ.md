# Packwiz Cheatsheet

Use this guide when adding, removing, or updating NTNH mods.

See the [official Packwiz documentation](https://packwiz.infra.link/) for command details.

## Prerequisites

Install Packwiz if necessary. Packwiz has no tagged releases; download the latest prebuilt binary for your system from [nightly.link](https://nightly.link/packwiz/packwiz/workflows/go/main) (see the [installation guide](https://packwiz.infra.link/installation/)) and put it on your `PATH`. The release workflows do the same through [`.github/actions/setup-packwiz`](../.github/actions/setup-packwiz/action.yml), and compile a pinned commit with Go only if that download fails.

Useful commands:

```bash
packwiz list
packwiz refresh
```

Run these from the repository root. NTNH is already initialized, so do not run `packwiz init` or an import command.

## Important rules

- Keep the JAR in `mods/` so the repository remains directly launchable.
- Keep its metadata in `mods/<project-slug>.pw.toml`.
- Use a stable project slug without the mod version, such as `angelica.pw.toml`.
- Set `pin = true` on every mod.
- Add every mod to [`packwiz-sources.json`](../packwiz-sources.json), unless it is listed in `RAW_MODS` in [`package-release.py`](package-release.py).
- Run `packwiz refresh` after every add, removal, or metadata edit.
- Refresh from a clean checkout. A launched dev instance rewrites `config/` files (for example `fastcraft.ini`, `guidenh.cfg`, `splash.properties`), so refreshing the live instance records hashes for files that are not in the pack.
- Source priority: NTNH GitHub -> GTNH GitHub -> other GitHub -> Modrinth/CurseForge.
- Client-only mods need `side = "client"` and an entry in [`server/client-only.txt`](../server/client-only.txt).

## Add a mod (interactive)

```bash
python dev/add-mod.py
```

Paste a GitHub, Modrinth or CurseForge link (a link to a specific release, version or file selects it), or the path to a local `.jar`. The script lists the Forge 1.7.10 versions to pick from, downloads and verifies the JAR, writes the pinned `mods/<slug>.pw.toml`, adds the `packwiz-sources.json` entry, adds client-only mods to `server/client-only.txt`, adds rows to [`docs/mod-credits.md`](../docs/mod-credits.md) and [`docs/pack-audit.md`](../docs/pack-audit.md) (name, author and license come from the provider, and you can edit each one before it is written), and runs `packwiz refresh`. It warns about mods already in the pack and about required dependencies it cannot find.

A local `.jar` is looked up on Modrinth and CurseForge by its hash first. If neither has it, it becomes a raw mod (`RAW_MODS` and the server ignore exception are filled in) or a direct download from a URL you give.

The manual steps below do the same by hand.

## Add a CurseForge mod

Use the project URL and exact file ID when possible:

```bash
packwiz curseforge add "https://www.curseforge.com/minecraft/mc-mods/PROJECT" --file-id FILE_ID
```

Packwiz will download the selected JAR and create its metadata. Rename the metadata file to a stable project slug if needed, then run:

```bash
packwiz pin PROJECT-SLUG
packwiz refresh
```

## Add a Modrinth mod

```bash
packwiz modrinth add "https://modrinth.com/mod/PROJECT" --version-id VERSION_ID
packwiz pin PROJECT-SLUG
packwiz refresh
```

## Add a GitHub mod

Prefer an exact asset-name pattern so Packwiz cannot select a sources or development JAR:

```bash
packwiz github add OWNER/REPOSITORY --regex '^project-[0-9.]+-1\.7\.10\.jar$'
packwiz pin PROJECT-SLUG
packwiz refresh
```

Use `NTNewHorizons/REPOSITORY` for NTNH mods and `GTNewHorizons/REPOSITORY` for GTNH mods.

## Add a direct-download mod

Use this only when the mod is not hosted on CurseForge, Modrinth, or GitHub Releases:

```bash
packwiz url add "Project Name" "https://example.com/project.jar"
packwiz pin PROJECT-SLUG
packwiz refresh
```

Direct-download mods are reported as manual by the automated updater.

## Raw mods

Use raw mode when Packwiz cannot distribute a mod, such as a mod that is not open-source yet. Immersive Vehicles: Legacy and ProspectingCraft are currently distributed this way.

- Keep the JAR in `mods/`.
- Do not create a `.pw.toml` file.
- Do not add the mod to `packwiz-sources.json`.
- Add the JAR path to `RAW_MODS` in [`package-release.py`](package-release.py).
- Unless the mod is client-only, add a `!/mods/<name>-*.jar` exception to [`server/packwiz-server.ignore`](../server/packwiz-server.ignore), or the server pack will not include it.

Release packaging copies raw JARs into `overrides/mods/` for CurseForge and Modrinth, and into `mods/` for Native and MMC/Prism. The Native archive is also the Technic Platform package: it carries the Forge universal JAR as `bin/modpack.jar` (left out of MMC/Prism), so the Technic pack page should point to `.../releases/download/<tag>/NTNH-<tag>-Native.zip`.

## Java 17+ (LWJGL3ify) builds

Every release also gets a Java 17+ build of each package, made from the Java 8 one by [`package-release.py`](package-release.py):

| Package | How it runs on Java 17+ |
| --- | --- |
| `NTNH-<version>-MMC_Prism-Java17.zip` | LWJGL3ify's instance components (`mmc-pack.json`, `patches/`, `libraries/`) replace LWJGL2, so the game starts directly on modern Java and Prism picks the runtime. |
| `NTNH-<version>-CurseForge-Java17.zip` | `minecraft.patches` and `javaVersion` in `manifest.json`, with the patches in `overrides/`. The CurseForge app applies them the same way. |
| `NTNH-<version>-Native-Java17.zip`, `NTNH-<version>-Modrinth-Java17.mrpack` | The mod JAR only. The game starts on Java 8 and LWJGL3ify asks which Java 17+ runtime to relaunch with. |
| Server (NTNH-Server repo, release ZIP and Packwiz pack) | One package for both: [`server/sync.sh`](../server/sync.sh) adds `lwjgl3ify-forgePatches.jar`, `java9args.txt` and `lwjgl3ify/<mod>.jar`, and the NTNH-Server `start.sh` / `start.bat` launch through them when they find Java 17+. |

LWJGL3ify is never part of the Java 8 pack: do not add it with Packwiz or to `packwiz-sources.json` (the build fails if you do). Its version is pinned in [`lwjgl3ify.json`](lwjgl3ify.json). To update it, change `version` and the file names there, then run:

```bash
python3 dev/lwjgl3ify.py fetch --update-hashes
```

Review the new hashes in the diff before committing.

## Server sync

[`server/sync.sh`](../server/sync.sh) copies the server side of the pack into an NTNH-Server checkout. `sync-server.yml` runs it for every release (into NTNH-Server `main`, then publishes the server release), and `sync-beta.yml` runs it nightly from `updates/upcoming` into the `beta` branch.

- [`server/client-only.txt`](../server/client-only.txt): client-only mods and files, never copied to the server.
- [`server/sync-exclude.txt`](../server/sync-exclude.txt): NTNH-only files (repository tooling), plus files that NTNH-Server owns (its start, install and update scripts, README, `libraries/`, server jars). The sync neither copies nor deletes them; change those in NTNH-Server.
- [`server/packwiz-server.ignore`](../server/packwiz-server.ignore): becomes the server repo's `.packwizignore`.

## Update `packwiz-sources.json`

Packwiz does not update the custom source lock. After adding a mod, add an object for it to [`packwiz-sources.json`](../packwiz-sources.json).

Copy a nearby entry with the same source type. The important fields are:

| Source | Required fields |
| --- | --- |
| CurseForge | `path`, `source`, `url`, `project-id`, `file-id`, `sha256`, `side`, `metafile` |
| Modrinth | `path`, `source`, `url`, `mod-id`, `version`, `sha256`, `side`, `metafile` |
| GitHub | `path`, `source`, `url`, `project`, `sha256`, `side`, `metafile` |
| Direct | `path`, `source`, `url`, `sha256`, `side`, `metafile` |

For GitHub, `source` must be `ntnh`, `gtnh`, or `github` according to the owner.

Calculate the local SHA-256 with:

```bash
sha256sum "mods/FILE.jar"
```

## Remove a mod

Find the metadata slug with `packwiz list`, then run:

```bash
packwiz remove PROJECT-SLUG
```

Also remove that mod's object from [`packwiz-sources.json`](../packwiz-sources.json). Review and remove its configuration separately if it should no longer be distributed.

Finish with:

```bash
packwiz refresh
packwiz list
```

## Update mods

All mods are pinned, so do not use `packwiz update --all`.

Preview available updates without changing files:

```bash
python dev/update-mods.py
```

Apply all supported updates:

```bash
python dev/update-mods.py --apply
```

Update selected mods only:

```bash
python dev/update-mods.py --only angelica --apply
```

Use `--include-prereleases` only when beta, alpha, or prerelease builds are intentional.

The updater downloads and verifies replacements, updates JARs and metadata, keeps them pinned, refreshes `index.toml`, and writes `MOD_UPDATE_CHANGELOG.md`. When a provider renames a mod (for example fentlib became angellib), the pinned metadata file is renamed to the new slug as well, keeping [`packwiz-sources.json`](../packwiz-sources.json) in sync. Metadata deliberately named differently from the download filename (for example `ae2fluidcraft-rework.pw.toml` hosting `ae2fc-*.jar`) is never renamed. Directly hosted mods without an update API are listed for manual handling.

The newest release is chosen by version number, not publish date, so a backport published after a newer line (MrTJPCore 1.3.8 after 1.4.1) is never picked as an update. The Minecraft version (`1.7.10`) in a label is ignored. Labels without a version number, such as commit-hash snapshots, fall back to publish date.

`MOD_UPDATE_CHANGELOG.md` gets one section per mod: a link to the compare view or release page, then the changes as bullets. GitHub boilerplate (headings, *New Contributors*, *Full Changelog*, bot dependency bumps) is dropped, and PR links are shortened to `#123`.

## Hold a mod

The updater cannot see cross-mod dependencies, so an update can break other mods (for example angellib 1.0.0 renamed the fentlib packages, and minemoticon/anextratouch still linked the old namespace). To keep a mod on its current version, set a truthy `hold` field on its [`packwiz-sources.json`](../packwiz-sources.json) entry:

```json
"hold": "angellib 1.0.0 is a breaking rename; minemoticon/anextratouch still link the old namespace."
```

Held mods are skipped before any provider call and reported as `HELD <metafile>: <reason>`; the changelog lists them under **Held**, and `--apply` never rewrites their entries. Remove the field to release the hold.

## Finish any change

```bash
packwiz refresh
packwiz list
git diff --check
./build-packwiz.sh
```

Review the changed JARs, metadata, source lock, changelog, and generated archives before committing.
