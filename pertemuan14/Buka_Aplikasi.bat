@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -m streamlit run 09_deployment_streamlit.py --server.address 127.0.0.1
) else if exist "%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe" (
    "%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe" -m streamlit run 09_deployment_streamlit.py --server.address 127.0.0.1
) else (
    python -m streamlit run 09_deployment_streamlit.py --server.address 127.0.0.1
)
pause
