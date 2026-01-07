# Decision Intelligence & Explainability Platform (DIXP)

## Overview

DIXP is an advanced AI-powered platform built on top of the Decision Rules Evaluation Service (DRES) that provides **explainable, auditable, and context-aware insights** into decision outcomes. Unlike traditional AI systems that make decisions, DIXP focuses exclusively on **explaining WHY decisions occurred** using existing data, rules, and execution traces.

### Key Features

- **🤖 AI-Powered Explanations**: Uses advanced language models to generate clear, human-readable explanations
- **🔍 Retrieval-Augmented Generation (RAG)**: Educator Agent provides accurate information using a curated knowledge base
- **💬 Conversational Context**: Maintains conversation history for context-aware interactions
- **🏗️ MCP Architecture**: Model Context Protocol-based design with specialized agents and servers
- **📊 Evidence-Based Responses**: All explanations cite specific rules, data points, and execution traces
- **🔒 No Hallucination Guarantee**: Responses are grounded in actual system data and knowledge base
- **🎯 Multi-Intent Support**: Handles outcome explanations, rule analysis, data verification, and educational queries

### What Makes DIXP Unique

- **AI Explains, Rules Decide**: The underlying DRES rule engine makes all decisions deterministically
- **Zero Trust in AI**: AI never alters outcomes or makes autonomous decisions
- **Auditable Explanations**: Every explanation can be traced back to specific rules and data
- **Context Awareness**: Conversations maintain history for more relevant, contextual responses
- **Educational Focus**: Dedicated RAG system for learning about the decision-making process

## Documentation

For comprehensive technical documentation, see the [`doc/`](./doc/) folder:

- **[System Overview](./doc/system_overview.md)**: High-level system description, architecture principles, and key components
- **[Component Architecture](./doc/component_architecture.md)**: Detailed breakdown of all system components, data flows, and interfaces
- **[Data Flow Documentation](./doc/data_flow.md)**: Visual representation of data movement and processing pipelines
- **[API Documentation](./doc/api_documentation.md)**: Complete REST API reference with examples and error handling
- **[Deployment Architecture](./doc/deployment_architecture.md)**: Deployment options across different environments (Docker, Kubernetes, Cloud)
- **[Configuration Guide](./doc/configuration_guide.md)**: Comprehensive configuration options and environment setup
- **[Troubleshooting Guide](./doc/troubleshooting_guide.md)**: Common issues, diagnostic tools, and solutions

## Architecture

DIXP uses a Model Context Protocol (MCP) based architecture with specialized agents and servers:

- **MCP Servers**: Provide access to DRES APIs and PostgreSQL database
- **Agents**: Handle specific tasks like intent classification, data planning, etc.
- **Orchestrator**: Coordinates agent execution and tool routing

## Key Principles

DIXP operates on three fundamental principles that ensure trust and reliability:

### 🚫 AI Does NOT Make Decisions
- The underlying DRES rule engine makes all decisions deterministically
- AI only analyzes and explains existing decision outcomes
- No autonomous decision-making capabilities

### 🚫 AI Does NOT Change Outcomes
- System never modifies decision logic or rule execution
- Read-only access to databases and evaluation results
- Preserves the integrity of the original decision process

### ✅ AI ONLY Explains WHY Outcomes Occurred
- Provides evidence-based explanations using actual data
- Citations include specific rules, data points, and execution traces
- All explanations are auditable and verifiable

## Query Types Supported

DIXP intelligently handles different types of natural language queries:

### 📋 Outcome Explanations
*"Why was record 123 rejected?"*
- Analyzes evaluation results and execution traces
- Explains contributing factors and rule applications
- Provides evidence-based reasoning

### 📊 Rule Analysis
*"What rules apply to high-risk applications?"*
- Explains rule criteria and thresholds
- Details evaluation logic and decision factors
- Focuses on rule-based decision making

### 🔍 Data Verification
*"Show me the data for record 123"*
- Retrieves and displays database records
- Presents raw data with key attributes
- No DRES API calls required

### 🎓 Educational Queries
*"What is DIXP?"* or *"How does the system work?"*
- Uses RAG retrieval for accurate information
- Provides system documentation and explanations
- No hallucination - grounded in knowledge base

### 📈 Comparative Analysis
*"How do approval rates compare between risk categories?"*
- Analyzes patterns across multiple records
- Provides statistical insights and trends
- Supports business intelligence queries

## Conversational AI Features

DIXP maintains conversation history for context-aware interactions:

### 💬 Context Preservation
- Remembers previous queries within a conversation
- Provides more relevant follow-up responses
- Maintains conversation flow and coherence

### 🗄️ Persistent Storage
- Conversations stored in PostgreSQL database
- Automatic fallback to in-memory storage
- Conversation history accessible via API

### 🎯 Smart Context Usage
- Agents consider recent conversation history
- More accurate intent classification
- Contextual explanations and responses

### 🔄 Conversation Management
- Automatic conversation ID generation
- RESTful API for conversation retrieval
- Configurable history retention (default: 7 days)

### MCP Servers
- MCP-DRES-SERVER: Calls DRES APIs
- MCP-DATABASE-SERVER: Read-only database access
- MCP-ORCHESTRATOR: Coordinates agents

### Agents
1. Intent Classification Agent
2. Data Planning Agent
3. Evaluation Retrieval Agent
4. Database Verification Agent
5. Trace Analysis Agent
6. Explainability Agent
7. Educator Agent (RAG-based)

## Installation

1. Install dependencies: `pip install -r requirements.txt`
2. Create a `.env` file in the project root and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your-openai-api-key-here
   ```
3. Configure DRES and database in `config/config.json`

## RAG Setup (Educator Agent)

DIXP includes a sophisticated **Retrieval-Augmented Generation (RAG) system** that powers the Educator Agent. This system provides accurate, factual information about the DIXP platform without hallucination by retrieving relevant content from a curated knowledge base.

### How RAG Works

1. **Knowledge Base**: Educational content is stored in `record.txt` containing comprehensive information about:
   - System architecture and components
   - Decision rules and evaluation criteria
   - Processing flows and API endpoints
   - Security considerations and performance characteristics

2. **Vector Embeddings**: Content is converted to vector embeddings using Sentence Transformers (`all-MiniLM-L6-v2`)

3. **Vector Database**: Embeddings are stored in ChromaDB for efficient similarity search

4. **Retrieval Process**: When educational queries are received, the system:
   - Generates query embeddings
   - Finds most similar content in the vector database
   - Retrieves top-k relevant chunks (default: 5)
   - Provides retrieved content to the LLM for response generation

5. **Response Generation**: The LLM generates responses using ONLY the retrieved content, ensuring factual accuracy

### Key RAG Features

- **No Hallucination**: Responses are grounded in actual knowledge base content
- **Source Citations**: Responses include references to source materials
- **Confidence Scoring**: Each response includes a confidence level
- **Context Awareness**: Considers conversation history for more relevant responses
- **Fallback Handling**: Gracefully handles queries outside the knowledge base

### Setup Instructions

1. **Ingest Knowledge Base:**
   ```bash
   # Linux/Mac
   ./ingest_rag.sh

   # Windows
   python rag\rag_ingestor.py --file record.txt
   ```

2. **Test RAG Retrieval:**
   ```bash
   python rag\rag_retriever.py --query "What is DIXP?"
   ```

3. **Verify Setup:**
   ```bash
   python test_educator.py
   ```

### RAG Configuration

The RAG system can be configured in `config/config.json`:

```json
{
  "rag": {
    "vector_store": "chromadb",
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
    "chunk_size": 1000,
    "chunk_overlap": 200,
    "similarity_threshold": 0.7,
    "max_results": 5
  }
}
```

### Educational Query Examples

The Educator Agent handles queries like:
- "What is DIXP?"
- "How does the system work?"
- "What are the decision rules?"
- "Explain the risk classification system"
- "How do I integrate with DIXP?"

For queries outside the knowledge base, it responds: *"we don't have access to this data"* with low confidence.

### Knowledge Base Content

The RAG system uses `record.txt` as its knowledge base, containing comprehensive information about:

- **System Architecture**: MCP servers, agents, and processing flows
- **Decision Rules**: Complete rule definitions and evaluation criteria
- **API Documentation**: Endpoint specifications and response formats
- **Security & Performance**: Best practices and system characteristics
- **Integration Guide**: Options for connecting with external systems

The knowledge base is designed to provide accurate, factual information about DIXP without requiring external API calls.

## Quick Start

Get DIXP up and running in minutes:

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up environment variables
echo "OPENAI_API_KEY=your-openai-api-key-here" > .env

# 3. Ingest RAG knowledge base
python rag/rag_ingestor.py --file record.txt

# 4. Start the system
python app.py

# 5. Test with a query
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is DIXP?"}'
```

## Running the System

### Windows
- Start all services: `start_windows.bat`
- Start in debug mode: `start_windows.bat debug`
- Stop all services: `stop_windows.bat`
- Check status: `status_windows.bat`

### Linux/Mac
- Make scripts executable: `chmod +x start_linux.sh stop_linux.sh status_linux.sh`
- Start all services: `./start_linux.sh`
- Start in debug mode: `./start_linux.sh debug`
- Stop all services: `./stop_linux.sh`
- Check status: `./status_linux.sh`

### Manual Startup
4. Start MCP servers:
   - `python mcp_servers/mcp_dres_server.py` (runs on port 3001)
   - `python mcp_servers/mcp_database_server.py` (runs on port 3002)
5. Start the main application: `python app.py` (runs on port 5000)

## Testing

### Comprehensive Test Suite

Run the full test suite to validate all components:

```bash
python test_examples.py
```

This will test:
- MCP DRES Server (evaluate_record, get_record, get_rules)
- MCP Database Server (query_db with SELECT restrictions)
- Main DIXP API (various natural language queries)

### Individual Component Tests

- `python test_servers.py` - Test MCP servers independently
- `python test_agents.py` - Test agent functionality
- `python test_api_format.py` - Test API response formatting
- `python test_educator.py` - Test RAG-based Educator Agent
- `python test_conversation.py` - Test conversational history functionality
- `python debug_test.py` - Standalone orchestrator debug test

### Educator Agent Testing

The Educator Agent uses RAG (Retrieval-Augmented Generation) to provide accurate educational information without hallucination:

```bash
python test_educator.py
```

This tests:
- Educational queries return information from the knowledge base
- Unknown queries return "we don't have access to this data"
- No hallucination - only uses retrieved content
- Proper JSON response formatting with sources and confidence

Example queries tested:
- "What is DIXP?" → Returns detailed system description
- "What is a non-existent feature?" → Returns "we don't have access to this data"

### Command Line Testing

For manual testing with cURL:

**Windows:**
```batch
test_curl.bat
```

**Linux/Mac:**
```bash
./test_curl.sh
```

### Debug Mode Testing

To validate debug logging across all components:

```batch
# Windows
start_windows.bat debug

# Linux/Mac
./start_linux.sh debug
```

Then run tests to see detailed execution traces.

### Database-Only Query Test

Test queries that only require database access without DRES API calls:

```python
import requests

# Query that only needs database access
response = requests.post('http://localhost:5000/query', 
                        json={'query': 'Show me the data for record 123'})

data = response.json()
print(f"Decision Outcome: {data['decision_outcome']}")  # DATA_SUMMARY
print(f"Records Found: {len(data['key_contributing_factors'])}")
```

**Expected Behavior:**
- Intent Classification: `data_verification`
- API Calls: None (database only)
- Agents Run: `intent_classification`, `data_planning`, `database_verification`, `explainability`
- Agents Skipped: `evaluation_retrieval`, `trace_analysis`

**Response:**
```json
{
  "decision_outcome": "DATA_SUMMARY",
  "summary": "The system evaluation shows a summary of the retrieved data...",
  "key_contributing_factors": [
    "Credit score: 650",
    "Income: 75000",
    "Debt ratio: 0.45"
  ],
  "supporting_evidence": ["Record ID: 123"],
  "technical_notes": ["Data retrieved from input_records table"]
}
```

This demonstrates the orchestrator's intelligent agent selection based on query intent.

## API Usage

### Query Endpoint

**POST** `/query`

Submit a natural language query about decision outcomes. The system now supports conversational history for context-aware responses.

**Request:**
```json
{
  "query": "Why was record 123 rejected?",
  "conversation_id": "optional-existing-conversation-id"
}
```

**Response:**
```json
{
  "decision_outcome": "REJECTED",
  "summary": "The system evaluation shows a REJECTED decision due to HIGH_RISK classification",
  "key_contributing_factors": [
    "Credit score 650 < minimum 700",
    "Debt-to-income ratio 45% > maximum 40%"
  ],
  "supporting_evidence": [
    "Rule ID: RULE-001",
    "Rule ID: RULE-002"
  ],
  "technical_notes": [
    "Evaluation timestamp: 2024-01-06T23:30:00Z",
    "Rule version: v2.1",
    "Record ID: 123"
  ],
  "conversation_id": "generated-or-provided-conversation-id"
}
```

### Conversational History

The system maintains conversation history to provide context-aware responses. Each conversation is identified by a unique `conversation_id`.

**Features:**
- **Context Awareness**: Agents consider previous messages when processing queries
- **Persistent Conversations**: Conversation history is stored and can be retrieved
- **Automatic Context**: Recent conversation history is automatically included in agent prompts
- **Fallback Storage**: Uses in-memory storage if database is unavailable

**Conversation Management Endpoints:**

**GET** `/conversations` - List recent conversations
```json
{
  "conversations": [
    {
      "id": "conv-123",
      "title": "Record 123 Analysis",
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:05:00Z"
    }
  ]
}
```

**GET** `/conversations/{conversation_id}` - Get conversation history
```json
{
  "conversation_id": "conv-123",
  "history": [
    {
      "type": "user",
      "content": "Why was record 123 rejected?",
      "timestamp": "2024-01-15T10:00:00Z"
    },
    {
      "type": "assistant",
      "content": "{\"decision_outcome\": \"REJECTED\", ...}",
      "timestamp": "2024-01-15T10:00:01Z"
    }
  ]
}
```

### Client Examples

**Python Client with Conversation History:**
```python
import requests

class DIXPClient:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.conversation_id = None

    def query(self, question):
        data = {"query": question}
        if self.conversation_id:
            data["conversation_id"] = self.conversation_id

        response = requests.post(f"{self.base_url}/query", json=data)
        result = response.json()

        # Store conversation ID for future queries
        self.conversation_id = result.get("conversation_id")

        return result

    def get_conversation_history(self):
        if not self.conversation_id:
            return []
        response = requests.get(f"{self.base_url}/conversations/{self.conversation_id}")
        return response.json().get("history", [])

# Usage
client = DIXPClient()

# First query
result1 = client.query("Why was record 123 rejected?")
print(f"Outcome: {result1['decision_outcome']}")

# Follow-up query (context-aware)
result2 = client.query("What rules were applied?")
print(f"Rules explanation: {result2['summary']}")

# Get full conversation history
history = client.get_conversation_history()
print(f"Conversation has {len(history)} messages")
```

**Client Formatting Example:**
```python
import requests

response = requests.post('http://localhost:5000/query', 
                        json={'query': 'Why was record 123 rejected?'})
data = response.json()

# Format for display
formatted = f"""Decision Outcome: {data['decision_outcome']}

Summary: {data['summary']}

Key Factors:
"""
for factor in data['key_contributing_factors']:
    formatted += f"- {factor}\n"

print(formatted)
```

### Direct Database Agent Usage

For cases where you want to bypass the MCP server and call the database agent directly:

```python
from agents.database_verification_agent import DatabaseVerificationAgent
from tools.mcp_client import MCPDatabaseClient, MCPClient

# Create database client (bypasses MCP HTTP server)
db_client = MCPDatabaseClient(MCPClient("http://localhost:3002"))

# Create and use database verification agent directly
db_agent = DatabaseVerificationAgent(db_client)

# Prepare context (normally done by orchestrator)
context = {
    "data_plan": {
        "db_queries": [
            "SELECT * FROM input_records WHERE id = %s",
            "SELECT * FROM rules"
        ]
    },
    "intent_classification": {
        "record_id": "123"
    }
}

# Execute database verification directly
result_context = db_agent.process(context)
verification_data = result_context["verification_data"]

print("Input Record:", verification_data.get("input_record"))
print("Rules:", verification_data.get("rules"))
```

**Expected Output:**
```
Input Record: [{'id': '123', 'credit_score': 650, 'income': 75000, 'debt_ratio': 0.45, 'employment_status': 'employed'}]
Rules: [{'id': 'RULE-001', 'name': 'Credit Score Check', 'priority': 1}, {'id': 'RULE-002', 'name': 'Debt-to-Income Ratio', 'priority': 2}, {'id': 'RULE-003', 'name': 'Employment Verification', 'priority': 3}]
```

This approach allows direct agent interaction without the MCP protocol overhead, useful for:
- Internal system calls
- Testing individual components
- Custom integration scenarios

## Debug Mode

To see detailed traces of agent execution and LLM calls, run the system in debug mode:

### Windows
```batch
start_windows.bat debug
```

### Linux/Mac
```bash
./start_linux.sh debug
```

In debug mode, you'll see:
- Agent execution flow
- LLM prompts and responses
- API calls and database queries
- Detailed error messages
- Execution timing

Debug logs will appear in the command prompt windows for each service.

## Usage

Send POST requests to `http://localhost:5000/query` with JSON body:
```json
{"query": "Why was record 123 rejected?"}
```

## Current Status

✅ **Completed Features:**
- Full MCP architecture with DRES and database servers
- 7 specialized AI agents with LLM integration (including RAG-based Educator Agent)
- ChromaDB vector database for RAG retrieval
- Sequential orchestrator for agent coordination
- Structured JSON API responses
- Comprehensive debug logging across all components
- Cross-platform startup scripts (Windows/Linux)
- Mock data for testing and development
- Complete test suite with examples
- **Conversational History**: Context-aware conversations with persistent storage
- **Database Integration**: PostgreSQL support for conversation storage
- **Fallback Storage**: In-memory conversation storage when database unavailable

⚠️ **Known Limitations:**
- Uses mock data instead of real DRES/database connections
- Some queries may return "Insufficient execution trace" for complex scenarios
- No authentication or security measures implemented
- Single-threaded execution (not optimized for high throughput)

### Query Types Supported

The system now intelligently handles different types of queries:

- **Outcome Explanations**: "Why was record 123 rejected?" - Analyzes evaluation data and traces
- **Rule Contributions**: "What rules apply to high-risk applications?" - Explains rule criteria and thresholds
- **Data Verification**: "Show me the data for record 123" - Retrieves and displays database records only
- **Educational Queries**: "What is DIXP?" or "How does the system work?" - Uses RAG retrieval for accurate information
- **General Explanations**: "Explain the decision factors" - Provides comprehensive rule explanations

### Smart Agent Orchestration

The orchestrator dynamically determines which agents to run based on query intent:
- Rule-focused queries skip evaluation retrieval and trace analysis
- Outcome-focused queries include full evaluation pipeline
- Educational queries use only the Educator Agent with RAG retrieval
- Data verification queries only access database (no DRES API calls)
- All queries include data verification and explainability generation

## Next Two Tasks

1. **Authentication & Security**: Implement API key authentication for MCP servers, OAuth integration with DRES, input validation, and rate limiting to prevent abuse.

2. **Error Handling & Validation**: Add comprehensive error handling with retries, input sanitization, schema validation for all API calls, and graceful degradation when services are unavailable.

- **MCP Integration**: Actual MCP protocol implementation (currently simulated)
- **Authentication**: API keys, OAuth for DRES and DB access
- **Error Handling**: Robust error handling and retries
- **Logging**: Comprehensive logging and monitoring
- **Testing**: Unit tests, integration tests
- **Security**: Input validation, rate limiting
- **Scalability**: Async processing, caching
- **Deployment**: Docker, Kubernetes configs
- **UI**: Web interface for queries
- **Audit Trail**: Persistent logging of all decisions and explanations