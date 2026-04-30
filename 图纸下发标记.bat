@echo off
setlocal enabledelayedexpansion
for /f "delims=" %%a in ('dir /ad /b 2^>nul') do (
    set "folder=%%a"
    echo !folder! | findstr /c:"(已下发)" >nul
    if errorlevel 1 (
        ren "!folder!" "(已下发) !folder!"
        echo 标记: !folder!
    )
)
pause