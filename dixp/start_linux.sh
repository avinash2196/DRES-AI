#!/bin/bash

echo "Starting DIXP System..."

# Check for debug flag
if [ "$1" = "debug" ]; then
    export DEBUG=true
    echo "Debug mode enabled"
else
    export DEBUG=false
fi

# Check if virtual environment exists and activate it
if [ -f venv/bin/activate ]; then
    source venv/bin/activate
elif [ -f .venv/bin/activate ]; then
    source .venv/bin/activate
else
    echo "WARNING: No virtual environment found. Make sure dependencies are installed."
fi

# Check if Python is available
if ! command -v python &> /dev/null; then
    echo "ERROR: Python not found in PATH."
    exit 1
fi

echo "Starting MCP DRES Server on port 3001..."
if [ "$DEBUG" = "true" ]; then
    nohup python mcp_servers/mcp_dres_server.py --debug > logs/dres_server.log 2>&1 &
else
    nohup python mcp_servers/mcp_dres_server.py > logs/dres_server.log 2>&1 &
fi
DRES_PID=$!
echo "DRES Server PID: $DRES_PID"

echo "Starting MCP Database Server on port 3002..."
if [ "$DEBUG" = "true" ]; then
    nohup python mcp_servers/mcp_database_server.py --debug > logs/db_server.log 2>&1 &
else
    nohup python mcp_servers/mcp_database_server.py > logs/db_server.log 2>&1 &
fi
DB_PID=$!
echo "Database Server PID: $DB_PID"

echo "Waiting 3 seconds for servers to initialize..."
sleep 3

echo "Starting Main Application on port 5000..."
if [ "$DEBUG" = "true" ]; then
    nohup python app.py --debug > logs/main_app.log 2>&1 &
else
    nohup python app.py > logs/main_app.log 2>&1 &
fi
APP_PID=$!
echo "Main App PID: $APP_PID"

# Save PIDs to a file for stopping later
echo "$DRES_PID" > .dixp_pids
echo "$DB_PID" >> .dixp_pids
echo "$APP_PID" >> .dixp_pids

echo ""
echo "DIXP System started successfully!"
echo ""
echo "Services running on:"
echo "- MCP DRES Server:    http://localhost:3001"
echo "- MCP Database Server: http://localhost:3002"
echo "- Main API:           http://localhost:5000"
echo ""
echo "Logs are being written to logs/ directory"
echo "PIDs saved to .dixp_pids for stopping"
echo ""
echo "Press Ctrl+C to stop all services..."

# Wait for user interrupt
trap 'echo ""; echo "Stopping DIXP System..."; ./stop_linux.sh; exit 0' INT
wait