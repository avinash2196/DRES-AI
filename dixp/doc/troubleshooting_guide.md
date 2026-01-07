# DIXP Troubleshooting Guide

## Overview

This guide provides solutions to common issues encountered when deploying, configuring, or running the Decision Intelligence & Explainability Platform (DIXP).

## Quick Diagnosis

### System Health Check

Run the built-in health check endpoint:

```bash
curl http://localhost:5000/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "version": "1.0.0",
  "checks": {
    "database": "ok",
    "llm": "ok",
    "rag": "ok",
    "mcp_servers": "ok"
  }
}
```

### Log Analysis

Check application logs for errors:

```bash
# View recent logs
tail -f logs/app.log

# Search for specific errors
grep "ERROR" logs/app.log

# View logs with timestamps
grep "2024-01-15" logs/app.log
```

## Common Issues and Solutions

### 1. Application Won't Start

#### Issue: Port Already in Use
```
ERROR: [Errno 48] Address already in use
```

**Solutions:**
```bash
# Find process using port 5000
lsof -i :5000

# Kill the process
kill -9 <PID>

# Or use a different port
export PORT=5001
python app.py
```

#### Issue: Missing Dependencies
```
ModuleNotFoundError: No module named 'openai'
```

**Solutions:**
```bash
# Install missing dependencies
pip install -r requirements.txt

# Check Python version compatibility
python --version  # Should be 3.11+

# Create virtual environment if needed
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Issue: Configuration File Missing
```
FileNotFoundError: config/config.json
```

**Solutions:**
```bash
# Copy example configuration
cp config/config.json.example config/config.json

# Edit configuration with your values
nano config/config.json
```

### 2. Database Connection Issues

#### Issue: Connection Refused
```
psycopg2.OperationalError: connection to server at "localhost" (127.0.0.1), port 5432 failed: Connection refused
```

**Solutions:**
```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql

# Start PostgreSQL
sudo systemctl start postgresql

# Check database exists
psql -l

# Create database if missing
createdb dixp
```

#### Issue: Authentication Failed
```
psycopg2.OperationalError: FATAL: password authentication failed for user "dixp"
```

**Solutions:**
```bash
# Update password in PostgreSQL
psql -c "ALTER USER dixp PASSWORD 'new_password';"

# Update configuration file
nano config/config.json
# Update database.password field

# Or set environment variable
export DB_PASSWORD=new_password
```

#### Issue: Database Schema Issues
```
psycopg2.errors.UndefinedTable: relation "queries" does not exist
```

**Solutions:**
```bash
# Run database migrations
python scripts/migrate_db.py

# Or recreate database
dropdb dixp
createdb dixp
python scripts/init_db.py
```

### 3. LLM Service Issues

#### Issue: OpenAI API Key Invalid
```
openai.error.AuthenticationError: Incorrect API key provided
```

**Solutions:**
```bash
# Check API key
echo $OPENAI_API_KEY

# Update API key
export OPENAI_API_KEY=sk-your-new-key

# Or update configuration
nano config/config.json
# Update llm.api_key field
```

#### Issue: Rate Limit Exceeded
```
openai.error.RateLimitError: Rate limit exceeded
```

**Solutions:**
```bash
# Check usage on OpenAI dashboard
# https://platform.openai.com/usage

# Implement retry with backoff
# (Already implemented in the code)

# Reduce request frequency
# Update config.json rate_limit settings

# Upgrade OpenAI plan for higher limits
```

#### Issue: Model Not Available
```
openai.error.InvalidRequestError: The model 'gpt-5' does not exist
```

**Solutions:**
```bash
# Check available models
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"

# Update configuration to use available model
nano config/config.json
# Change llm.model to "gpt-4" or "gpt-3.5-turbo"
```

### 4. RAG System Issues

#### Issue: Vector Store Connection Failed
```
chromadb.errors.ChromaConnectionError: Could not connect to ChromaDB
```

**Solutions:**
```bash
# Check ChromaDB is running
curl http://localhost:8000/api/v1/heartbeat

# Start ChromaDB if using Docker
docker-compose up chromadb

# Check vector store path exists
ls -la rag/chroma_db/

# Reinitialize vector store
rm -rf rag/chroma_db/
python rag/rag_ingestor.py --file record.txt
```

#### Issue: No Search Results from RAG
```
WARNING: No relevant documents found for query
```

**Solutions:**
```bash
# Check knowledge base is ingested
python -c "from rag.retriever import RAGRetriever; r = RAGRetriever(); print(r.count_documents())"

# Re-ingest knowledge base
python rag/rag_ingestor.py --file record.txt --force

# Adjust similarity threshold
nano config/config.json
# Lower rag.similarity_threshold (e.g., 0.5)

# Check embedding model
# Ensure sentence-transformers is installed
pip install sentence-transformers
```

#### Issue: Embedding Model Loading Failed
```
ValueError: Could not load model
```

**Solutions:**
```bash
# Install required packages
pip install sentence-transformers torch

# Check disk space
df -h

# Use CPU if GPU memory insufficient
export CUDA_VISIBLE_DEVICES=""

# Use lighter model
nano config/config.json
# Change to "sentence-transformers/all-MiniLM-L6-v2"
```

### 5. MCP Server Issues

#### Issue: MCP Server Not Responding
```
MCPError: Server timeout
```

**Solutions:**
```bash
# Check MCP server is running
ps aux | grep mcp

# Start MCP servers
python mcp_servers/mcp_dres_server.py &
python mcp_servers/mcp_database_server.py &

# Check server logs
tail -f logs/mcp_dres.log
tail -f logs/mcp_database.log

# Test MCP connection
curl http://localhost:3001/health
```

#### Issue: MCP Tool Not Found
```
MCPError: Tool 'dres_query' not found
```

**Solutions:**
```bash
# Check MCP server registration
curl http://localhost:3001/tools

# Restart MCP servers
pkill -f mcp_server
python mcp_servers/mcp_dres_server.py &
python mcp_servers/mcp_database_server.py &

# Update MCP client configuration
nano config/config.json
# Verify mcp.servers configuration
```

### 6. API Issues

#### Issue: 500 Internal Server Error
```
{"error": "Internal server error", "code": 500}
```

**Solutions:**
```bash
# Check application logs
tail -f logs/app.log

# Enable debug mode
export DEBUG=true
export LOG_LEVEL=DEBUG

# Restart application
pkill -f app.py
python app.py

# Check system resources
top  # CPU/memory usage
df -h  # Disk space
```

#### Issue: 429 Too Many Requests
```
{"error": "Rate limit exceeded", "code": 429}
```

**Solutions:**
```bash
# Check rate limit configuration
cat config/config.json | grep -A 5 rate_limit

# Increase limits for development
nano config/config.json
# Update api.rate_limit values

# Implement request queuing
# (Consider using Redis for distributed rate limiting)
```

#### Issue: CORS Errors
```
Access to XMLHttpRequest at 'http://localhost:5000' from origin 'http://localhost:3000' has been blocked by CORS policy
```

**Solutions:**
```bash
# Update CORS configuration
nano config/config.json
# Add to api.cors_origins: "http://localhost:3000"

# Or disable CORS for development
export CORS_ORIGINS="*"
```

### 7. Performance Issues

#### Issue: Slow Response Times
```
Response time > 5 seconds
```

**Solutions:**
```bash
# Enable caching
nano config/config.json
# Set cache.enabled: true

# Check database performance
# Add indexes if needed
psql dixp -c "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_queries_timestamp ON queries(created_at);"

# Monitor LLM response times
# Consider using faster models
nano config/config.json
# Change to "gpt-3.5-turbo" for faster responses

# Check system resources
top  # Look for CPU/memory bottlenecks
```

#### Issue: Memory Usage High
```
Memory usage > 80%
```

**Solutions:**
```bash
# Reduce batch sizes
nano config/config.json
# Lower rag.max_results

# Enable garbage collection tuning
export PYTHONGC=1

# Monitor memory usage
python -c "import psutil; print(f'Memory: {psutil.virtual_memory().percent}%')"

# Restart application if needed
sudo systemctl restart dixp
```

#### Issue: High CPU Usage
```
CPU usage > 90%
```

**Solutions:**
```bash
# Profile application
python -m cProfile -s time app.py

# Optimize embedding computations
# Use CPU if GPU overloaded
export CUDA_VISIBLE_DEVICES=""

# Check for infinite loops
# Review recent code changes
git log --oneline -10
```

### 8. Container Issues

#### Issue: Docker Build Fails
```
ERROR: Service 'dixp' failed to build
```

**Solutions:**
```bash
# Check Docker disk space
docker system df

# Clean Docker cache
docker system prune -a

# Build with no cache
docker-compose build --no-cache

# Check build logs
docker-compose build --progress=plain
```

#### Issue: Container Won't Start
```
ERROR: Container failed to start
```

**Solutions:**
```bash
# Check container logs
docker-compose logs dixp

# Run container interactively
docker run -it dixp:latest /bin/bash

# Check environment variables
docker-compose exec dixp env

# Validate configuration inside container
docker-compose exec dixp python scripts/validate_config.py
```

### 9. Networking Issues

#### Issue: External API Connection Failed
```
requests.exceptions.ConnectionError: Failed to establish a new connection
```

**Solutions:**
```bash
# Check network connectivity
ping api.openai.com

# Check proxy settings
env | grep -i proxy

# Update DNS settings
cat /etc/resolv.conf

# Check firewall rules
sudo ufw status
```

#### Issue: SSL Certificate Issues
```
ssl.SSLError: [SSL: CERTIFICATE_VERIFY_FAILED]
```

**Solutions:**
```bash
# Update CA certificates
sudo apt-get update && sudo apt-get install ca-certificates

# Disable SSL verification (not recommended for production)
export REQUESTS_CA_BUNDLE=""

# Check certificate expiry
openssl s_client -connect api.openai.com:443 -servername api.openai.com | openssl x509 -noout -dates
```

### 10. Monitoring and Alerting

#### Issue: Metrics Not Collecting
```
No metrics available at /metrics
```

**Solutions:**
```bash
# Check monitoring configuration
cat config/config.json | grep -A 10 monitoring

# Enable metrics
nano config/config.json
# Set monitoring.enabled: true

# Check metrics endpoint
curl http://localhost:9090/metrics

# Restart application
pkill -f app.py
python app.py
```

#### Issue: Logs Not Rotating
```
Log file size > 1GB
```

**Solutions:**
```bash
# Check log rotation configuration
cat config/config.json | grep -A 5 logging

# Implement log rotation
# Add to logging configuration:
# "rotation": {
#   "max_size": "100MB",
#   "backup_count": 5
# }

# Manual log rotation
mv logs/app.log logs/app.log.1
touch logs/app.log
sudo systemctl reload rsyslog  # if using system logging
```

## Diagnostic Tools

### System Information Script

```python
#!/usr/bin/env python3
"""System diagnostic script."""

import sys
import platform
import psutil
import subprocess

def run_command(cmd):
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"

def main():
    print("=== DIXP System Diagnostics ===")
    print(f"Python Version: {sys.version}")
    print(f"Platform: {platform.platform()}")

    print(f"\nCPU Usage: {psutil.cpu_percent()}%")
    print(f"Memory Usage: {psutil.virtual_memory().percent}%")
    print(f"Disk Usage: {psutil.disk_usage('/').percent}%")

    print("
Database Connection:"    print(run_command("pg_isready -h localhost -p 5432"))

    print("
LLM API Test:"    print(run_command("curl -s -o /dev/null -w '%{http_code}' https://api.openai.com/v1/models -H 'Authorization: Bearer $OPENAI_API_KEY'"))

    print("
ChromaDB Status:"    print(run_command("curl -s http://localhost:8000/api/v1/heartbeat"))

    print("
Application Health:"    print(run_command("curl -s http://localhost:5000/health"))

if __name__ == "__main__":
    main()
```

### Automated Troubleshooting Script

```bash
#!/bin/bash
# automated_troubleshoot.sh

echo "=== DIXP Automated Troubleshooting ==="

# Check system resources
echo "Checking system resources..."
if [ $(psutil.virtual_memory().percent) -gt 90 ]; then
    echo "WARNING: High memory usage"
fi

# Check services
echo "Checking services..."
if ! pg_isready -h localhost -p 5432 >/dev/null 2>&1; then
    echo "ERROR: PostgreSQL not accessible"
fi

if ! curl -s http://localhost:8000/api/v1/heartbeat >/dev/null; then
    echo "ERROR: ChromaDB not accessible"
fi

if ! curl -s http://localhost:5000/health >/dev/null; then
    echo "ERROR: Application not healthy"
fi

# Check logs for errors
echo "Checking logs for errors..."
if [ -f logs/app.log ]; then
    ERROR_COUNT=$(grep -c "ERROR" logs/app.log)
    if [ $ERROR_COUNT -gt 0 ]; then
        echo "WARNING: Found $ERROR_COUNT errors in logs"
        tail -20 logs/app.log
    fi
fi

echo "Troubleshooting complete."
```

## Emergency Procedures

### Application Crash Recovery

1. **Immediate Actions:**
   ```bash
   # Check crash logs
   tail -50 logs/app.log

   # Restart application
   sudo systemctl restart dixp

   # Or manually
   pkill -f app.py
   python app.py &
   ```

2. **Investigate Root Cause:**
   ```bash
   # Check system resources at crash time
   dmesg | tail -20

   # Review code changes
   git log --oneline -5

   # Check for memory leaks
   python -c "import tracemalloc; tracemalloc.start(); # run problematic code"
   ```

### Data Recovery

1. **Database Recovery:**
   ```bash
   # Restore from backup
   pg_restore -d dixp backup_file.sql

   # Check data integrity
   psql dixp -c "SELECT count(*) FROM queries;"
   ```

2. **Vector Store Recovery:**
   ```bash
   # Restore ChromaDB backup
   tar -xzf chroma_backup.tar.gz -C rag/

   # Reinitialize if corrupted
   rm -rf rag/chroma_db/
   python rag/rag_ingestor.py --file record.txt
   ```

### Full System Reset

```bash
# Stop all services
docker-compose down

# Clean up
docker system prune -a
rm -rf logs/*
rm -rf rag/chroma_db/

# Reset database
dropdb dixp
createdb dixp

# Reinitialize
python scripts/init_db.py
python rag/rag_ingestor.py --file record.txt

# Restart services
docker-compose up -d
```

## Support Information

### Getting Help

1. **Check Documentation:**
   - [System Overview](system_overview.md)
   - [API Documentation](api_documentation.md)
   - [Configuration Guide](configuration_guide.md)

2. **Community Support:**
   - GitHub Issues: Report bugs and request features
   - Documentation: Check for updates and known issues

3. **Professional Support:**
   - Contact system administrators
   - Review monitoring dashboards
   - Check service level agreements

### Escalation Procedures

1. **Level 1:** Application errors, performance issues
2. **Level 2:** Database connectivity, external API failures
3. **Level 3:** System crashes, data corruption, security incidents

Remember to always backup configurations and data before making changes, and test fixes in a staging environment before applying to production.