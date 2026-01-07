@echo off
echo Stopping DIXP System...

REM Kill processes by port
for /f "tokens=5" %%a in ('netstat -aon ^| find ":3001" ^| find "LISTENING"') do (
    echo Stopping MCP DRES Server (PID: %%a)...
    taskkill /PID %%a /F >nul 2>&1
)

for /f "tokens=5" %%a in ('netstat -aon ^| find ":3002" ^| find "LISTENING"') do (
    echo Stopping MCP Database Server (PID: %%a)...
    taskkill /PID %%a /F >nul 2>&1
)

for /f "tokens=5" %%a in ('netstat -aon ^| find ":5000" ^| find "LISTENING"') do (
    echo Stopping Main Application (PID: %%a)...
    taskkill /PID %%a /F >nul 2>&1
)

echo All DIXP services stopped.
pause