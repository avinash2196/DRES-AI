# DIXP Component Architecture

## Agent Architecture

### Base Agent Class
```python
class BaseAgent:
    def __init__(self, system_prompt: str, debug: bool = False)
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]
    def _call_llm(self, messages: List[Dict]) -> str
```

All agents inherit from BaseAgent and implement the `process()` method.

### Agent Communication
- **Context Dictionary**: Shared data structure passed between agents
- **Error Handling**: Agents can set `context["error"]` to halt processing
- **Metadata**: Agents add their results to context with descriptive keys

## MCP Server Architecture

### MCP-DRES-Server
**Port**: 3001
**Purpose**: Interface with Decision Rules Evaluation Service

**Tools**:
- `evaluate_record(record_id, payload)`: Evaluate decision rules
- `get_record(record_id)`: Retrieve record details
- `get_rules()`: Get available decision rules

### MCP-Database-Server
**Port**: 3002
**Purpose**: Read-only database access

**Tools**:
- `query_db(sql_query, params)`: Execute SELECT queries only
- Security: Automatic rejection of INSERT/UPDATE/DELETE statements

### MCP-Orchestrator
**Purpose**: Coordinates agent execution
**Integration**: Direct import in orchestrator.py

## RAG System Architecture

### Ingestion Pipeline
```
record.txt → LangChain TextSplitter → SentenceTransformer → ChromaDB
```

### Retrieval Pipeline
```
Query → SentenceTransformer → ChromaDB Similarity Search → Context Filtering → Response Generation
```

### Vector Store Schema
```python
collection_name: "dixp_educational_records"
metadata: {"source": "record.txt"}
content: Chunked text segments (1000 chars, 200 overlap)
```

## API Architecture

### REST Endpoints

#### POST /query
**Request**:
```json
{
  "query": "Explain why record 12345 was rejected"
}
```

**Response**:
```json
{
  "explanation": "Record 12345 was rejected because...",
  "confidence": "high",
  "sources": ["dres_api", "database"],
  "metadata": {
    "record_id": "12345",
    "processing_time": 2.3
  }
}
```

**Error Response**:
```json
{
  "error": "Failed to process query: <details>"
}
```

### Educational Query Response
```json
{
  "educational_content": "DIXP is an AI-powered system...",
  "sources": ["record.txt"],
  "confidence": "high"
}
```

## Data Flow Architecture

### Sequential Processing Flow
```
User Query
    ↓
Intent Classification → Data Planning
    ↓
Parallel Execution:
├── Evaluation Retrieval
├── Database Verification
└── Trace Analysis (conditional)
    ↓
Explainability Synthesis
    ↓
Final Response
```

### Educational Query Flow
```
Educational Query
    ↓
Intent Classification (→ educational)
    ↓
Educator Agent (RAG)
    ↓
Knowledge Base Response
```

## Error Handling Architecture

### Agent-Level Errors
- Agents can fail gracefully without stopping the pipeline
- Error context propagated to final response
- Logging of all errors with timestamps

### Service-Level Errors
- MCP server unavailability handled gracefully
- Fallback to reduced functionality mode
- User notification of degraded service

### API-Level Errors
- HTTP status codes: 200 (success), 400 (bad request), 500 (server error)
- Structured error messages
- Request logging for debugging

## Logging Architecture

### Log Levels
- **DEBUG**: Detailed agent processing information
- **INFO**: Major processing milestones
- **WARNING**: Service degradation or recoverable errors
- **ERROR**: Processing failures requiring attention

### Log Structure
```
timestamp - component - level - message
2026-01-07 14:30:15 - IntentClassificationAgent - INFO - Classified intent: outcome_explanation
```

### Log Files
- `logs/dixp.log`: Main application logs
- `logs/agent_debug.log`: Detailed agent processing logs
- Console output for development

## Configuration Architecture

### Environment Variables
```bash
OPENAI_API_KEY=your-key-here
DEBUG=false
```

### Configuration Files
- `config/config.json`: DRES and database connection settings
- `.env`: Environment-specific variables

### Runtime Configuration
- Debug mode enables detailed logging
- MCP client optional initialization
- Vector store path configuration

## Security Architecture

### Data Protection
- **No data modification**: All operations are read-only
- **Query sanitization**: SQL injection prevention in database queries
- **API key protection**: OpenAI key stored securely

### Access Control
- **API authentication**: Required for production deployment
- **Rate limiting**: Prevent abuse of endpoints
- **Audit logging**: All queries and responses logged

### Compliance
- **GDPR compliance**: Data minimization and purpose limitation
- **Audit trails**: Complete record of all AI interactions
- **Explainability**: All AI decisions are traceable and explainable

## Performance Architecture

### Caching Strategy
- **Vector store caching**: ChromaDB in-memory caching
- **API response caching**: Short-term caching for repeated queries
- **Embedding caching**: Avoid re-computing embeddings

### Optimization Techniques
- **Parallel processing**: Multiple agents run concurrently when possible
- **Lazy loading**: MCP clients initialized only when needed
- **Batch processing**: Future enhancement for multiple queries

### Monitoring Metrics
- **Response time**: End-to-end query processing time
- **Agent performance**: Individual agent execution times
- **Error rates**: Percentage of failed queries
- **Resource usage**: Memory and CPU utilization

## Testing Architecture

### Unit Tests
- Individual agent functionality
- MCP server tool calling
- RAG retrieval accuracy

### Integration Tests
- End-to-end query processing
- Multi-agent coordination
- API response formatting

### Performance Tests
- Load testing with concurrent queries
- Memory usage analysis
- Response time benchmarking

## Deployment Architecture

### Containerization
```dockerfile
FROM python:3.11-slim
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

### Orchestration
- **Docker Compose**: Local development environment
- **Kubernetes**: Production container orchestration
- **Load balancing**: Multiple API instances

### Infrastructure
- **Database**: PostgreSQL for structured data
- **Vector Store**: ChromaDB for embeddings (local or cloud)
- **LLM**: OpenAI API for agent reasoning
- **Monitoring**: Prometheus + Grafana for observability