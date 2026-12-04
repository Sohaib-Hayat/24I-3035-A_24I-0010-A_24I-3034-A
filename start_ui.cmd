@echo off
rem Starts the LIFELINE web interface and opens it in the browser (close this window to stop it).
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py ui\server.py) else (python ui\server.py)
pause
