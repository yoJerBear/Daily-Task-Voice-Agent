@echo off
REM One command launcher for Stream Deck / shortcuts. Runs voice standup, then opens the summary.
REM For text-only: run_standup.bat -Text
cd /d "%~dp0"
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_standup.ps1" %*
exit /b %ERRORLEVEL%
