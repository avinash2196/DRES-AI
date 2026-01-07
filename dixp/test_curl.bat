@echo off
REM DIXP System Test Examples - Windows Batch Commands
REM Make sure the system is running: .\start_windows.bat debug

echo === MCP DRES Server Tests (Port 3001) ===

REM Test evaluate_record
echo.
echo 1. Evaluate Record 123:
curl -X POST http://localhost:3001/call_tool -H "Content-Type: application/json" -d "{\"tool\": \"evaluate_record\", \"args\": {\"record_id\": \"123\"}}" | jq .

REM Test get_record
echo.
echo 2. Get Record 123:
curl -X POST http://localhost:3001/call_tool -H "Content-Type: application/json" -d "{\"tool\": \"get_record\", \"args\": {\"record_id\": \"123\"}}" | jq .

REM Test get_rules
echo.
echo 3. Get All Rules:
curl -X POST http://localhost:3001/call_tool -H "Content-Type: application/json" -d "{\"tool\": \"get_rules\", \"args\": {}}" | jq .

echo.
echo === MCP Database Server Tests (Port 3002) ===

REM Test query_db - input records
echo.
echo 4. Query Input Records:
curl -X POST http://localhost:3002/call_tool -H "Content-Type: application/json" -d "{\"tool\": \"query_db\", \"args\": {\"sql\": \"SELECT * FROM input_records WHERE id = 123\", \"params\": []}}" | jq .

REM Test query_db - rules
echo.
echo 5. Query Rules:
curl -X POST http://localhost:3002/call_tool -H "Content-Type: application/json" -d "{\"tool\": \"query_db\", \"args\": {\"sql\": \"SELECT * FROM rules WHERE priority = 1\", \"params\": []}}" | jq .

REM Test blocked query
echo.
echo 6. Test Blocked Query (should fail):
curl -X POST http://localhost:3002/call_tool -H "Content-Type: application/json" -d "{\"tool\": \"query_db\", \"args\": {\"sql\": \"DELETE FROM input_records WHERE id = 123\", \"params\": []}}"

echo.
echo === Main DIXP API Tests (Port 5000) ===

REM Test various queries
set queries[0]="Why was record 123 rejected?"
set queries[1]="What rules apply to high-risk applications?"
set queries[2]="Show me the evaluation for record 456"
set queries[3]="Explain the decision factors"
set queries[4]="What caused the rejection?"

set counter=7
for /L %%i in (0,1,4) do (
    echo.
    echo !counter!. Query: '!queries[%%i]!'
    curl -X POST http://localhost:5000/query -H "Content-Type: application/json" -d "{\"query\": \"!queries[%%i]!\"}" | jq .
    set /a counter+=1
)

echo.
echo === Test Complete ===
pause