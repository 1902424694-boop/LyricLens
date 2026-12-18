@echo off
setlocal
pushd "%~dp0" || exit /b 1
docker.exe compose down
if errorlevel 1 (
    echo Could not stop LyricLens. Check that Docker Desktop is running.
    popd
    pause
    exit /b 1
)
echo LyricLens stopped. The image is still available.
popd
pause
exit /b 0
