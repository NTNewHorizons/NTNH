#!/usr/bin/env bash
# Generate the server Packwiz pack in an NTNH-Server checkout.
#
# Usage: server/sync.sh <path to NTNH-Server checkout>
# Needs rsync, python3 and packwiz on PATH. Used by sync-server.yml.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$(cd "${1:?usage: server/sync.sh <NTNH-Server checkout>}" && pwd)"

# 1. Pack content, then the server's own files (scripts, README, Docker).
rsync -a --delete --filter="merge $ROOT/server/sync.rules" "$ROOT/" "$DEST/"
rsync -a "$ROOT/server/files/" "$DEST/"

cd "$DEST"

# 2. Java 17+ support: start.sh launches through LWJGL3ify there. The mod stays
#    outside mods/ so Java 8 never loads it.
if compgen -G "mods/lwjgl3ify*.jar" > /dev/null; then
  echo "ERROR: LWJGL3ify must not be in mods/; it is pinned in dev/lwjgl3ify.json." >&2
  exit 1
fi
declare -A LWJGL3IFY
FETCHED="$(python3 "$ROOT/dev/lwjgl3ify.py" fetch)"
while IFS='=' read -r key path; do
  LWJGL3IFY[$key]="${path%$'\r'}"
done <<< "$FETCHED"
mkdir -p lwjgl3ify
cp "${LWJGL3IFY[mod]}" lwjgl3ify/
cp "${LWJGL3IFY[forgePatches]}" lwjgl3ify-forgePatches.jar
cp "${LWJGL3IFY[java9args]}" java9args.txt

# 3. Packwiz index. Mods are downloaded from their metadata, so only the raw
#    JARs that the index lists stay in git.
packwiz refresh
find mods -name '*.jar' | while IFS= read -r jar; do
  grep -qxF "file = \"$jar\"" index.toml || rm "$jar"
done
