# DIXP System Test Examples - cURL Commands
# Make sure the system is running: .\start_windows.bat debug

echo "=== MCP DRES Server Tests (Port 3001) ==="

# Test evaluate_record
echo -e "\n1. Evaluate Record 123:"
curl -X POST http://localhost:3001/call_tool \
  -H "Content-Type: application/json" \
  -d '{"tool": "evaluate_record", "args": {"record_id": "123"}}' | jq .

# Test get_record
echo -e "\n2. Get Record 123:"
curl -X POST http://localhost:3001/call_tool \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_record", "args": {"record_id": "123"}}' | jq .

# Test get_rules
echo -e "\n3. Get All Rules:"
curl -X POST http://localhost:3001/call_tool \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_rules", "args": {}}' | jq .

echo -e "\n=== MCP Database Server Tests (Port 3002) ==="

# Test query_db - input records
echo -e "\n4. Query Input Records:"
curl -X POST http://localhost:3002/call_tool \
  -H "Content-Type: application/json" \
  -d '{"tool": "query_db", "args": {"sql": "SELECT * FROM input_records WHERE id = 123", "params": []}}' | jq .

# Test query_db - rules
echo -e "\n5. Query Rules:"
curl -X POST http://localhost:3002/call_tool \
  -H "Content-Type: application/json" \
  -d '{"tool": "query_db", "args": {"sql": "SELECT * FROM rules WHERE priority = 1", "params": []}}' | jq .

# Test blocked query
echo -e "\n6. Test Blocked Query (should fail):"
curl -X POST http://localhost:3002/call_tool \
  -H "Content-Type: application/json" \
  -d '{"tool": "query_db", "args": {"sql": "DELETE FROM input_records WHERE id = 123", "params": []}}'

echo -e "\n=== Main DIXP API Tests (Port 5000) ==="

# Test various queries
queries=(
  "Why was record 123 rejected?"
  "What rules apply to high-risk applications?"
  "Show me the evaluation for record 456"
  "Explain the decision factors"
  "What caused the rejection?"
)

for i in "${!queries[@]}"; do
  echo -e "\n$((i+7)). Query: '${queries[i]}'"
  curl -X POST http://localhost:5000/query \
    -H "Content-Type: application/json" \
    -d "{\"query\": \"${queries[i]}\"}" | jq .
done

echo -e "\n=== Test Complete ==="