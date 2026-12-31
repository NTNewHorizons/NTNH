@echo off
rem NTNH Server launcher. Java 8 or Java 17+ (21 recommended).
rem   start.bat            start the server
rem   start.bat --update   update the pack
rem Memory and JVM flags: server-args.txt (or the JVM_OPTS variable).
setlocal
cd /d "%~dp0"

if /i "%~1"=="--update" "%~dp0install.bat"

set "VERSION="
for /f "tokens=3" %%v in ('java -version 2^>^&1 ^| findstr /c:" version "') do if not defined VERSION set "VERSION=%%~v"
set "MAJOR=0"
for /f "tokens=1,2 delims=.-+_" %%a in ("%VERSION%") do if "%%a"=="1" (set "MAJOR=%%b") else set "MAJOR=%%a"

rem LWJGL3ify is only for Java 17+, so it is added to mods here and not by the pack.
del /q mods\lwjgl3ify-*.jar 2>nul
if %MAJOR% equ 8 (
    set "ARGS="
    set "JAR=forge-1.7.10-10.13.4.1614-1.7.10-universal.jar"
) else if %MAJOR% geq 17 (
    set "ARGS=@java9args.txt"
    set "JAR=lwjgl3ify-forgePatches.jar"
    copy /y lwjgl3ify\lwjgl3ify-*.jar mods\ >nul
) else (
    echo ERROR: Java 8 or Java 17+ is required, found: %VERSION%
    pause
    exit /b 1
)

if not exist "%JAR%" (
    echo ERROR: %JAR% is missing. Run install.bat
    pause
    exit /b 1
)

>eula.txt echo eula=true

if not defined JVM_OPTS if exist server-args.txt set /p JVM_OPTS=<server-args.txt

echo Starting NTNH Server on Java %VERSION%
java %JVM_OPTS% %ARGS% -jar "%JAR%" nogui
pause
