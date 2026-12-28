@echo off
setlocal
cd /d "%~dp0.."
".venv\Scripts\python.exe" -B -m uvicorn front.app:app --host 127.0.0.1 --port 8080
if errorlevel 1 pause
