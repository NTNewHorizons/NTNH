#!/usr/bin/env bash
set -euo pipefail

PACKWIZ_BIN="${PACKWIZ_BIN:-packwiz}"
VERSION="$(awk -F '"' '/^version = / { print $2; exit }' pack.toml)"
OUTPUT_DIR="${OUTPUT_DIR:-dist}"
IMPORT_DIR="${XDG_CACHE_HOME:-$HOME/.cache}/packwiz/cache/import"

if [[ -z "$VERSION" ]]; then
  echo "Unable to read the modpack version from pack.toml" >&2
  exit 1
fi

mkdir -p "$OUTPUT_DIR" "$IMPORT_DIR"

# Seed Packwiz's import cache from this launchable workspace. This also handles
# manual-download files and avoids silently incomplete exports after network
# interruptions while Packwiz is retrieving large release assets.
shopt -s nullglob globstar
for file in mods/**/*.jar resourcepacks/*.zip; do
  install -m 0644 "$file" "$IMPORT_DIR/$(basename "$file")"
done

"$PACKWIZ_BIN" refresh
CURSEFORGE="$OUTPUT_DIR/NTNH-$VERSION-CurseForge.zip"
MODRINTH="$OUTPUT_DIR/NTNH-$VERSION-Modrinth.mrpack"
NATIVE="$OUTPUT_DIR/NTNH-$VERSION-Native.zip"
MMC_PRISM="$OUTPUT_DIR/NTNH-$VERSION-MMC_Prism.zip"
# Java 17+ (LWJGL3ify) variants, derived from the archives above. The pinned
# LWJGL3ify version lives in dev/lwjgl3ify.json.
CURSEFORGE_JAVA17="$OUTPUT_DIR/NTNH-$VERSION-CurseForge-Java17.zip"
MODRINTH_JAVA17="$OUTPUT_DIR/NTNH-$VERSION-Modrinth-Java17.mrpack"
NATIVE_JAVA17="$OUTPUT_DIR/NTNH-$VERSION-Native-Java17.zip"
MMC_PRISM_JAVA17="$OUTPUT_DIR/NTNH-$VERSION-MMC_Prism-Java17.zip"

# The Native archive is also the Technic Platform package, which wants the
# Forge universal JAR as bin/modpack.jar (1.7.10).
MC_VERSION="$(awk -F '"' '/^minecraft = / { print $2; exit }' pack.toml)"
FORGE_VERSION="$(awk -F '"' '/^forge = / { print $2; exit }' pack.toml)"
FORGE_ID="$MC_VERSION-$FORGE_VERSION-$MC_VERSION"
FORGE_URL="https://maven.minecraftforge.net/net/minecraftforge/forge/$FORGE_ID/forge-$FORGE_ID-universal.jar"
FORGE_JAR="${XDG_CACHE_HOME:-$HOME/.cache}/ntnh/forge-$FORGE_ID-universal.jar"
if [[ ! -f "$FORGE_JAR" ]]; then
  mkdir -p "$(dirname "$FORGE_JAR")"
  curl -fsSL --retry 3 -o "$FORGE_JAR.part" "$FORGE_URL"
  FORGE_SHA1="$(curl -fsSL --retry 3 "$FORGE_URL.sha1" | tr -d '[:space:]')"
  echo "$FORGE_SHA1  $FORGE_JAR.part" | sha1sum -c -
  mv "$FORGE_JAR.part" "$FORGE_JAR"
fi

"$PACKWIZ_BIN" curseforge export -o "$CURSEFORGE"
# The Modrinth package is distributed via GitHub Releases for Prism Launcher,
# not uploaded directly to Modrinth.com. Keep domain restrictions disabled so
# CurseForge CDN and Maven URLs remain downloads; Modrinth.com uploads only
# accept cdn.modrinth.com, github.com, raw.githubusercontent.com, gitlab.com.
"$PACKWIZ_BIN" modrinth export --restrictDomains=false -o "$MODRINTH"
python3 dev/package-release.py \
  --curseforge "$CURSEFORGE" \
  --modrinth "$MODRINTH" \
  --native "$NATIVE" \
  --mmc-prism "$MMC_PRISM" \
  --forge-jar "$FORGE_JAR" \
  --curseforge-java17 "$CURSEFORGE_JAVA17" \
  --modrinth-java17 "$MODRINTH_JAVA17" \
  --native-java17 "$NATIVE_JAVA17" \
  --mmc-prism-java17 "$MMC_PRISM_JAVA17"
