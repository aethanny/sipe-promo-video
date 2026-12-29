@echo off
rem One-time setup on Windows 10 or 11: double-click this file.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install_windows.ps1"
set RESULT=%ERRORLEVEL%
if not "%1"=="/quiet" pause
exit /b %RESULT%
