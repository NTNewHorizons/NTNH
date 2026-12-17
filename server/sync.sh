#!/usr/bin/env bash
# Sync the server side of this pack into an NTNH-Server checkout.
#
# Usage: server/sync.sh <path to NTNH-Server checkout>
# Needs rsync, python3 and packwiz on PATH. Used by sync-server.yml
# (releases -> main) and sync-beta.yml (updates/upcoming -> beta).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$(cd "${1:?usage: server/sync.sh <NTNH-Server checkout>}" && pwd)"

# 1. Pack content. Files that only NTNH-Server owns are excluded, so --delete
#    leaves them alone; client-only mods and files never reach the server.
rsync -a --delete \
  --exclude-from="$ROOT/server/sync-exclude.txt" \
  --exclude-from="$ROOT/server/client-only.txt" \
  "$ROOT/" "$DEST/"

cd "$DEST"

# 2. Java 17+ support. The NTNH-Server start scripts launch through LWJGL3ify
#    when they find Java 17+: ship its launch JAR, JVM flags and mod. The mod
#    stays outside mods/ so Java 8 never loads it.
if compgen -G "mods/lwjgl3ify*.jar" > /dev/null; then
  echo "ERROR: LWJGL3ify must not be in the server mods/ folder; it is pinned in dev/lwjgl3ify.json." >&2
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

# 3. Server Packwiz pack.
cp "$ROOT/server/packwiz-server.ignore" .packwizignore
packwiz refresh
