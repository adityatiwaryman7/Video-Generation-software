# Aagron Smart Board AI Teacher — One-Click Windows Web Studio Launcher
Write-Host "Starting Aagron Smart Board AI Teacher Web Studio at http://127.0.0.1:8000 ..." -ForegroundColor Cyan
Write-Host "Interactive REST API Docs available at http://127.0.0.1:8000/docs" -ForegroundColor Gray
.\.venv_smartboard\Scripts\python.exe -m uvicorn smart_board.web.server:app --host 127.0.0.1 --port 8000
