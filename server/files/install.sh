#!/bin/bash
# NTNH Server installer and updater. Run it again to update.
#   curl -fsSL https://raw.githubusercontent.com/NTNewHorizons/NTNH-Server/main/install.sh | bash
# Beta: put PACKWIZ_URL=<beta pack.toml> before bash. The choice is saved in .ntnh-pack-url.
set -euo pipefail

main() {
    if [ -f "${BASH_SOURCE[0]:-}" ]; then
        cd "$(dirname "${BASH_SOURCE[0]}")"
    fi

    local default_url="https://raw.githubusercontent.com/NTNewHorizons/NTNH-Server/main/pack.toml"
    local installer_url="https://github.com/packwiz/packwiz-installer/releases/latest/download/packwiz-installer.jar"
    local url="${PACKWIZ_URL:-$(cat .ntnh-pack-url 2>/dev/null || echo "$default_url")}"

    for cmd in curl java; do
        command -v "$cmd" >/dev/null || { echo "ERROR: '$cmd' is required."; exit 1; }
    done

    # Installs from the old ZIP updater have no Packwiz state, so Packwiz cannot
    # remove their outdated mods. Set them aside once and download a clean set.
    if [ ! -f packwiz.json ] && [ -d mods ] && [ ! -e mods.old ]; then
        echo "Old install found: moving mods/ to mods.old/"
        mv mods mods.old
    fi

    echo "Installing NTNH Server from $url"
    # Run directly: the usual bootstrapper needs the rate-limited GitHub API.
    [ -f packwiz-installer.jar ] ||
        { curl -fL --retry 3 -o packwiz-installer.jar.part "$installer_url" && mv packwiz-installer.jar.part packwiz-installer.jar; }
    java -cp packwiz-installer.jar link.infra.packwiz.installer.Main -g -s server "$url"

    echo "$url" > .ntnh-pack-url
    [ -f server-args.txt ] ||
        echo '-Xms4G -Xmx8G -XX:+UseG1GC -XX:+UnlockExperimentalVMOptions -XX:MaxGCPauseMillis=100' > server-args.txt
    chmod +x start.sh install.sh update.sh
    echo "Done. Start the server with ./start.sh"
}

main
exit
