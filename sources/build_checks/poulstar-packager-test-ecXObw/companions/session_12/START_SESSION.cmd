@echo off
setlocal
where node >nul 2>nul
if errorlevel 1 (
 echo Install Node.js 24 or newer, then reopen this file.
 pause
 exit /b 1
)
node "%~dp0..\..\sources\launch_sample.mjs" 12
if errorlevel 1 pause
