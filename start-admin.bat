@echo off
cd /d "%~dp0"
python admin_server.py
if errorlevel 1 pause
