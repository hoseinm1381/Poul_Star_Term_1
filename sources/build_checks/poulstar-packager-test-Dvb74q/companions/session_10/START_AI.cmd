@echo off
setlocal
node "%~dp0..\..\sources\launch_sample.mjs" 10 --configure-ai
if errorlevel 1 pause
