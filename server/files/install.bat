@echo off
rem NTNH Server installer and updater. Run it again to update.
rem Beta: set PACKWIZ_URL to the beta pack.toml first. The choice is saved in .ntnh-pack-url.
setlocal
cd /d "%~dp0"

if not defined PACKWIZ_URL if exist .ntnh-pack-url set /p PACKWIZ_URL=<.ntnh-pack-url
if not defined PACKWIZ_URL set "PACKWIZ_URL=https://raw.githubusercontent.com/NTNewHorizons/NTNH-Server/main/pack.toml"
set "INSTALLER_URL=https://github.com/packwiz/packwiz-installer/releases/latest/download/packwiz-installer.jar"

where java >nul 2>&1
if errorlevel 1 (
    echo ERROR: Java is required.
    pause
    exit /b 1
)

rem Installs from the old ZIP updater have no Packwiz state, so Packwiz cannot
rem remove their outdated mods. Set them aside once and download a clean set.
if not exist packwiz.json if exist mods if not exist mods.old (
    echo Old install found: moving mods to mods.old
    move mods mods.old >nul
)

echo Installing NTNH Server from %PACKWIZ_URL%
rem Run directly: the usual bootstrapper needs the rate-limited GitHub API.
if not exist packwiz-installer.jar powershell -NoProfile -Command "[Net.ServicePointManager]::SecurityProtocol = 'Tls12'; $ProgressPreference = 'SilentlyContinue'; Invoke-WebRequest -UseBasicParsing $env:INSTALLER_URL -OutFile packwiz-installer.jar"

rem One block: cmd reads it whole, so the update may replace this file.
(
    java -cp packwiz-installer.jar link.infra.packwiz.installer.Main -g -s server "%PACKWIZ_URL%"
    if errorlevel 1 (
        echo ERROR: the install failed. Run it again to continue.
        pause
        exit /b 1
    )
    >.ntnh-pack-url echo %PACKWIZ_URL%
    if not exist server-args.txt >server-args.txt echo -Xms4G -Xmx8G -XX:+UseG1GC -XX:+UnlockExperimentalVMOptions -XX:MaxGCPauseMillis=100
    echo Done. Start the server with start.bat
    pause
    exit /b 0
)
