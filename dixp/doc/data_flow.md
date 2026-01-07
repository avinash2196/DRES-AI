# DIXP Data Flow Architecture

## High-Level Data Flow

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   User Query    │───▶│   REST API       │───▶│  Orchestrator   │
│                 │    │   (Flask)        │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                        │
                                                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Intent          │───▶│ Data Planning    │───▶│ Parallel        │
│ Classification  │    │ Agent            │    │ Execution       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                        │
                                                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Evaluation      │    │ Database         │    │ Trace Analysis  │
│ Retrieval       │    │ Verification     │    │ (conditional)   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                        │
                                                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Explainability  │───▶│ Final Response   │───▶│   User          │
│ Agent           │    │                  │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## Educational Query Data Flow

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Educational     │───▶│ Intent           │───▶│  Orchestrator   │
│ Query           │    │ Classification    │    │  (detects      │
│                 │    │ (→ educational)  │    │   educational)  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                        │
                                                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Educator      │───▶│   RAG System     │───▶│   Response      │
│   Agent         │    │                  │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
       │                        │                        │
       ▼                        ▼                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Query           │───▶│ Similarity       │───▶│ Structured      │
│ Embedding       │    │ Search           │    │ JSON Response   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## Detailed Component Data Flow

### 1. Query Reception & Initial Processing

```
HTTP POST /query
    ↓
Flask Route Handler
    ↓
Orchestrator.process_query()
    ↓
Context = {"user_query": query}
```

### 2. Intent Classification Flow

```
Context
    ↓
IntentClassificationAgent.process()
    ↓
OpenAI GPT-4 Call
    ↓
JSON Response: {"intent": "...", "record_id": "...", "confidence": "..."}
    ↓
Context["intent_classification"] = result
```

### 3. Data Planning Flow

```
Context (with intent)
    ↓
DataPlanningAgent.process()
    ↓
Rule-based planning logic
    ↓
Context["data_plan"] = {
    "api_calls": ["evaluate_record"],
    "needs_debug_notes": false
}
```

### 4. Parallel Agent Execution

#### Evaluation Retrieval Agent
```
Context
    ↓
MCP-DRES-Client.evaluate_record()
    ↓
DRES API Call (HTTP)
    ↓
Context["evaluation_result"] = {...}
```

#### Database Verification Agent
```
Context
    ↓
MCP-Database-Client.query_db()
    ↓
PostgreSQL Query (SELECT only)
    ↓
Context["database_result"] = {...}
```

#### Trace Analysis Agent (Conditional)
```
Context (if needs_debug_notes)
    ↓
Analysis of evaluation_result
    ↓
Context["trace_analysis"] = {...}
```

### 5. Explainability Synthesis

```
Context (with all agent results)
    ↓
ExplainabilityAgent.process()
    ↓
OpenAI GPT-4 Call (with all context)
    ↓
Natural language explanation generation
    ↓
Context["final_explanation"] = "explanation text"
```

### 6. Response Formatting

```
Context["final_explanation"]
    ↓
JSON Response Construction
    ↓
HTTP 200 Response
```

## RAG System Data Flow

### Knowledge Base Ingestion

```
record.txt
    ↓
LangChain RecursiveCharacterTextSplitter
    chunk_size=1000, chunk_overlap=200
    ↓
Document Objects
    ↓
SentenceTransformer Embeddings
    model: "all-MiniLM-L6-v2"
    ↓
ChromaDB.add_documents()
    collection: "dixp_educational_records"
```

### Query Processing

```
User Query
    ↓
SentenceTransformer.encode()
    ↓
ChromaDB.similarity_search()
    k=3 (top similar chunks)
    ↓
Retrieved Documents
    ↓
Context Assembly
    ↓
OpenAI GPT-4 Call (with retrieved context)
    ↓
Response Generation
```

## Error Handling Data Flow

```
Any Agent Error
    ↓
Context["error"] = "error message"
    ↓
Orchestrator detects error
    ↓
Skip remaining agents
    ↓
Return error response
```

## Data Transformation Pipeline

### Input Data Types
- **User Query**: String (natural language)
- **Record ID**: String/Integer (optional)
- **API Responses**: JSON objects
- **Database Results**: Arrays of records

### Intermediate Data Types
- **Context Dictionary**: Python dict with nested structures
- **Agent Results**: Structured JSON objects
- **Embeddings**: NumPy arrays (384 dimensions)
- **Vector Search Results**: List of Document objects

### Output Data Types
- **API Response**: JSON with explanation and metadata
- **Educational Response**: JSON with content, sources, confidence
- **Error Response**: JSON with error message

## Data Validation & Sanitization

### Input Validation
```
User Query → Length check (< 1000 chars)
         → Content filter (no malicious content)
         → Required fields check
```

### SQL Sanitization
```
User-influenced queries → Parameterized queries only
                       → SELECT-only enforcement
                       → Table name whitelisting
```

### API Response Validation
```
Agent outputs → JSON schema validation
             → Content appropriateness check
             → Source attribution verification
```

## Caching & Performance Data Flow

### Vector Store Caching
```
Query Embedding → Cache Check
               → Cache Hit: Return cached results
               → Cache Miss: Compute similarity search
                            → Store in cache
```

### API Response Caching
```
Query Hash → Cache Check (short TTL)
           → Cache Hit: Return cached response
           → Cache Miss: Full processing pipeline
```

## Monitoring Data Flow

### Metrics Collection
```
Request Start → Timer start
             → Agent execution times
             → Response generation time
             → Total processing time
             → Metrics export to monitoring system
```

### Logging Data Flow
```
All Events → Structured logging
           → Log levels (DEBUG, INFO, WARNING, ERROR)
           → Log aggregation
           → Log storage and analysis
```

## Security Data Flow

### Authentication Flow
```
API Request → API Key validation
           → Rate limiting check
           → Request logging
           → Processing allowed
```

### Data Protection Flow
```
Sensitive Data → Encryption at rest
              → Access logging
              → Data minimization
              → Purpose limitation
```

## Configuration Data Flow

### Startup Configuration
```
Environment Variables → Config loading
                     → Validation
                     → Service initialization
                     → Health checks
```

### Runtime Configuration
```
Config changes → Hot reload (where possible)
             → Service restart (when required)
             → Configuration validation
             → Update propagation
```