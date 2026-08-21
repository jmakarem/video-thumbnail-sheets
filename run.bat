@echo off
setlocal
cd /d "%~dp0"
".venv\Scripts\python.exe" -m video_thumbnail_sheets %*
endlocal
