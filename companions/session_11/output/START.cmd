@echo off
setlocal
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
 echo Install Node.js 24 or newer, then reopen this file.
 pause
 exit /b 1
)
node scripts/start-sample.mjs 11 %*
if errorlevel 1 pause
