@echo off
echo ============================================================
echo Starting Airspace Copilot Services
echo ============================================================
echo.
echo NOTE: Make sure n8n is running on http://localhost:5678
echo       Import n8n_workflow.json in n8n UI
echo.

echo [1/3] Starting MCP Server on port 8001...
start "MCP Server" cmd /k "python mcp_server.py"
timeout /t 3 /nobreak >nul

echo [2/3] Starting Backend API on port 8000...
start "Backend API" cmd /k "python backend_api.py"
timeout /t 3 /nobreak >nul

echo [3/3] Services starting...
echo.
echo ============================================================
echo Services Started!
echo ============================================================
echo.
echo n8n:          http://localhost:5678 (should be running)
echo MCP Server:   http://localhost:8001
echo Backend API:  http://localhost:8000
echo Health Check: http://localhost:8000/api/health
echo.
echo Next: Start Frontend with: cd frontend ^&^& npm run dev
echo.
echo Press any key to check status...
pause >nul
python startup.py status

