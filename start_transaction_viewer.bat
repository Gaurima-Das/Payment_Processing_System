@echo off
echo Starting Transaction Viewer...
cd /d %~dp0
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    streamlit run frontend/transaction_viewer.py --server.port 8502
) else (
    echo Virtual environment not found. Please run: python -m venv venv
    pause
)

