@echo off
setlocal
pushd "%~dp0" || exit /b 1
docker.exe compose version >nul 2>&1
if errorlevel 1 (
    echo Docker Compose is missing. Install Docker Desktop, then open it and try again.
    goto failed
)
rem Docker can end its output with LF only, which findstr /x misses on Windows.
set "dockerEngine="
for /f "delims=" %%E in ('docker.exe info --format "{{.OSType}}" 2^>nul') do set "dockerEngine=%%E"
if /i not "%dockerEngine%"=="linux" (
    echo Open Docker Desktop and wait for the Linux engine to start, then try again.
    goto failed
)
docker.exe compose config --quiet
if errorlevel 1 goto failed
if exist "lyriclens-linux-amd64.tar.gz" (
    echo Loading the bundled LyricLens image...
    docker.exe load --input "lyriclens-linux-amd64.tar.gz"
    if errorlevel 1 goto failed
    docker.exe compose up -d --no-build --wait --wait-timeout 90
) else (
    echo Building LyricLens from source...
    docker.exe compose up -d --build --wait --wait-timeout 90
)
if errorlevel 1 goto failed
echo LyricLens is ready. Open the following address in your browser.
for /f "tokens=*" %%A in ('docker.exe compose port lyriclens 8000') do echo http://%%A/
echo Close this window to keep running. Use stop-docker.cmd to stop LyricLens.
popd
pause
exit /b 0

:failed
echo Could not start LyricLens. See the Docker section in README.md.
popd
pause
exit /b 1
