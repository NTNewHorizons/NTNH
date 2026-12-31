#!/bin/bash
# NTNH Server launcher. Java 8 or Java 17+ (21 recommended).
#   ./start.sh            start the server
#   ./start.sh --update   update the pack
# Memory and JVM flags: server-args.txt (or the JVM_OPTS variable).
set -e
cd "$(dirname "$0")"

if [ "${1:-}" = "--update" ]; then
    exec bash ./install.sh
fi

VERSION="$(java -version 2>&1 | sed -n 's/.*version "\([^"]*\)".*/\1/p' | head -n1)"
MAJOR="${VERSION#1.}"
MAJOR="${MAJOR%%[!0-9]*}"

# LWJGL3ify is only for Java 17+, so it is added to mods/ here and not by the pack.
rm -f mods/lwjgl3ify-*.jar
if [ "${MAJOR:-0}" -eq 8 ]; then
    ARGS=()
    JAR="forge-1.7.10-10.13.4.1614-1.7.10-universal.jar"
elif [ "${MAJOR:-0}" -ge 17 ]; then
    ARGS=(@java9args.txt)
    JAR="lwjgl3ify-forgePatches.jar"
    cp lwjgl3ify/lwjgl3ify-*.jar mods/
else
    echo "ERROR: Java 8 or Java 17+ is required, found: ${VERSION:-none}"
    exit 1
fi

if [ ! -f "$JAR" ]; then
    echo "ERROR: $JAR is missing. Run ./start.sh --update"
    exit 1
fi

echo "eula=true" > eula.txt

if [ -z "${JVM_OPTS+set}" ] && [ -f server-args.txt ]; then
    JVM_OPTS="$(tr '\r\n' '  ' < server-args.txt)"
fi

echo "Starting NTNH Server on Java $VERSION"
exec java $JVM_OPTS "${ARGS[@]}" -jar "$JAR" nogui
