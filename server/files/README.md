# NTNH Server

Server pack for **Nuclear Tech: New Horizons** (Minecraft 1.7.10).

> This repository is generated from the [client repo](https://github.com/NTNewHorizons/NTNH) on every release. Changes made here are overwritten, so open PRs there: the server's own files are in [`server/files`](https://github.com/NTNewHorizons/NTNH/tree/main/server/files).

## Requirements

- 64-bit Java 8 or Java 17+ (21 recommended)
- 4 GB+ RAM

## Install

**Linux**

```bash
mkdir ntnh-server && cd ntnh-server
curl -fsSL https://raw.githubusercontent.com/NTNewHorizons/NTNH-Server/main/install.sh | bash
./start.sh
```

**Windows:** put [`install.bat`](https://raw.githubusercontent.com/NTNewHorizons/NTNH-Server/main/install.bat) into an empty folder, run it, then run `start.bat`.

**ZIP (hosting panels):** extract `ntnh-server-<version>.zip` from the [latest release](https://github.com/NTNewHorizons/NTNH-Server/releases/latest). It is the same install and updates the same way.

**Docker** (Java 8):

```bash
curl -O https://raw.githubusercontent.com/NTNewHorizons/NTNH-Server/main/docker-compose.yml
docker compose up -d
```

## Update

Stop the server, then run `./update.sh` or `update.bat`. For Docker: `docker compose pull && docker compose up -d --force-recreate`.

Updates go through [Packwiz](https://packwiz.infra.link/), so only changed files are downloaded and mods removed from the pack are deleted. Your world, `server.properties`, `server-args.txt`, player lists and mods you added yourself are not touched. A config you edited is only replaced when that file changes in the pack.

Updating a server installed before this system moves its `mods/` to `mods.old/` once. If you added your own mods, copy them back from there.

## Memory and Java flags

Edit `server-args.txt`, or set `JVM_OPTS` for one launch:

```bash
JVM_OPTS="-Xms2G -Xmx4G" ./start.sh
```

## Beta

The nightly beta is the same install with another pack URL. The folder remembers it, so later updates stay on beta.

```bash
curl -fsSL https://raw.githubusercontent.com/NTNewHorizons/NTNH-Server/beta/install.sh | PACKWIZ_URL=https://raw.githubusercontent.com/NTNewHorizons/NTNH-Server/beta/pack.toml bash
```

Docker: set `PACKWIZ_URL` to the same address before `docker compose up -d`.
