@echo off
setlocal
set ELECTRON_RUN_AS_NODE=
start "" "%~dp0desktop\node_modules\electron\dist\electron.exe" "%~dp0desktop" "--user-data-dir=%~dp0desktop\.local\profile"
