@echo off
echo Starting DIXP System...

REM Check for debug flag
if "%1"=="debug" (
    set DEBUG_FLAG=true
    echo Debug mode enabled
) else (
    set DEBUG_FLAG=false
)

REM Check if .env file exists
if not exist .env (
    echo ERROR: .env file not found. Please create it with your OPENAI_API_KEY.
    echo Example: OPENAI_API_KEY=your-key-here
    pause
    exit /b 1
)

REM Check if virtual environment exists and activate it
if exist "C:\Users\avina\Codes\DRS-AI\venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call "C:\Users\avina\Codes\DRS-AI\venv\Scripts\activate.bat"
) else (
    echo ERROR: Virtual environment not found at C:\Users\avina\Codes\DRS-AI\venv
    echo Please create it with: python -m venv C:\Users\avina\Codes\DRS-AI\venv
    pause
    exit /b 1
)

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found in PATH.
    echo Please install Python and add it to your PATH.
    pause
    exit /b 1
)

REM Check if required packages are installed
python -c "import flask, openai, psycopg2, dotenv" >nul 2>&1
if errorlevel 1 (
    echo ERROR: Required packages not installed.
    echo Run: pip install -r requirements.txt
    pause
    exit /b 1
)

echo All checks passed. Starting services...

echo Starting MCP DRES Server on port 3001...
if "%DEBUG_FLAG%"=="true" (
    start "MCP-DRES-Server" cmd /k "python mcp_servers\mcp_dres_server.py --debug"
) else (
    start "MCP-DRES-Server" cmd /k "python mcp_servers\mcp_dres_server.py"
)

echo Starting MCP Database Server on port 3002...
if "%DEBUG_FLAG%"=="true" (
    start "MCP-Database-Server" cmd /k "python mcp_servers\mcp_database_server.py --debug"
) else (
    start "MCP-Database-Server" cmd /k "python mcp_servers\mcp_database_server.py"
)

echo Waiting 3 seconds for servers to initialize...
timeout /t 3 /nobreak >nul

echo Starting Main Application on port 5000...
if "%DEBUG_FLAG%"=="true" (
    start "DIXP-Main-App" cmd /k "python app.py --debug"
) else (
    start "DIXP-Main-App" cmd /k "python app.py"
)

echo.
echo DIXP System started successfully!
echo.
echo Services running on:
echo - MCP DRES Server:    http://localhost:3001
echo - MCP Database Server: http://localhost:3002
echo - Main API:           http://localhost:5000
echo.
echo Press any key to exit (servers will continue running)...
pause >nul