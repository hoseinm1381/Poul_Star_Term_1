@echo off
setlocal
node "%~dp0..\..\sources\launch_sample.mjs" 8 --offline
if errorlevel 1 pause
