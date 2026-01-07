@echo off
echo Checking DIXP System Status...

echo.
echo Checking MCP DRES Server (port 3001)...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:3001' -Method GET -TimeoutSec 5; if ($response.StatusCode -eq 200) { Write-Host '✓ Running' -ForegroundColor Green } else { Write-Host '✗ Not responding' -ForegroundColor Red } } catch { Write-Host '✗ Not running' -ForegroundColor Red }"

echo.
echo Checking MCP Database Server (port 3002)...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:3002' -Method GET -TimeoutSec 5; if ($response.StatusCode -eq 200) { Write-Host '✓ Running' -ForegroundColor Green } else { Write-Host '✗ Not responding' -ForegroundColor Red } } catch { Write-Host '✗ Not running' -ForegroundColor Red }"

echo.
echo Checking Main Application (port 5000)...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:5000' -Method GET -TimeoutSec 5; if ($response.StatusCode -eq 200) { Write-Host '✓ Running' -ForegroundColor Green } else { Write-Host '✗ Not responding' -ForegroundColor Red } } catch { Write-Host '✗ Not running' -ForegroundColor Red }"

echo.
pause