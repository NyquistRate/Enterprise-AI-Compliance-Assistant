@echo off
setlocal
cd /d "%~dp0"
py -3.11 --version || (echo Install Python 3.11 from python.org first. & pause & exit /b 1)
if not exist .venv\Scripts\python.exe py -3.11 -m venv .venv || goto fail
.venv\Scripts\python.exe -m pip install --upgrade pip || goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
.venv\Scripts\python.exe manage.py admin --role admin || goto fail
echo Setup complete. Double-click Start_Windows.cmd to launch.
pause
exit /b 0
:fail
echo Setup failed. Read the error above before closing.
pause
exit /b 1
