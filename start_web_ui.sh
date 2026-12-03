#!/usr/bin/env bash
# Aagron Smart Board AI Teacher — One-Click macOS/Linux Web Studio Launcher
echo "Starting Aagron Smart Board AI Teacher Web Studio at http://127.0.0.1:8000 ..."
echo "Interactive REST API Docs available at http://127.0.0.1:8000/docs"
./.venv_smartboard/bin/python -m uvicorn smart_board.web.server:app --host 127.0.0.1 --port 8000
