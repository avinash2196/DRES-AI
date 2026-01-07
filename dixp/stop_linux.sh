#!/bin/bash

echo "Stopping DIXP System..."

if [ ! -f .dixp_pids ]; then
    echo "No .dixp_pids file found. Services may not be running."
    exit 1
fi

# Read PIDs and kill processes
while IFS= read -r pid; do
    if kill -0 "$pid" 2>/dev/null; then
        echo "Stopping process $pid..."
        kill "$pid"
    else
        echo "Process $pid not running"
    fi
done < .dixp_pids

# Clean up
rm -f .dixp_pids

echo "All DIXP services stopped."