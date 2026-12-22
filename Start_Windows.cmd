@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run Setup_Windows.cmd first. & pause & exit /b 1)
start "Compliance API" cmd /k .venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
start "Compliance UI" cmd /k .venv\Scripts\python.exe -m streamlit run ui.py --server.address 127.0.0.1 --server.port 8501
echo Open http://localhost:8501 after both services start.
pause
