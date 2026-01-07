#!/bin/bash

echo "Checking DIXP System Status..."

echo ""
echo "Checking MCP DRES Server (port 3001)..."
if curl -s --max-time 5 http://localhost:3001 > /dev/null 2>&1; then
    echo "✓ Running"
else
    echo "✗ Not running"
fi

echo ""
echo "Checking MCP Database Server (port 3002)..."
if curl -s --max-time 5 http://localhost:3002 > /dev/null 2>&1; then
    echo "✓ Running"
else
    echo "✗ Not running"
fi

echo ""
echo "Checking Main Application (port 5000)..."
if curl -s --max-time 5 http://localhost:5000 > /dev/null 2>&1; then
    echo "✓ Running"
else
    echo "✗ Not running"
fi

echo ""