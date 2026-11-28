@echo off
title LinkedIn Creator OS
cd /d "%~dp0"
python linkedin_os.py sync
echo Opening LinkedIn Creator OS at http://127.0.0.1:8010 ...
start "" http://127.0.0.1:8010
python -m http.server 8010
pause
