@echo off
setlocal
node "%~dp0..\..\sources\launch_sample.mjs" 12 --offline
if errorlevel 1 pause
