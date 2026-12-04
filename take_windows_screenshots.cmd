@echo off
cd /d "%~dp0"
start "LIFELINE screenshots" /max powershell -NoExit -ExecutionPolicy Bypass -Command "Set-Location -LiteralPath (Get-Location).Path; . .\experiments\screenshots_windows.ps1"
