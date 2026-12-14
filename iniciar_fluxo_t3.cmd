@echo off
setlocal
"%~dp0.venv\Scripts\python.exe" "%~dp0Fluxo_T3_VOXCOM\rodar_no_t3.py" %*
exit /b %ERRORLEVEL%
