@echo off
setlocal
"%~dp0.venv\Scripts\python.exe" "%~dp0transcrever.py" %*
exit /b %errorlevel%
