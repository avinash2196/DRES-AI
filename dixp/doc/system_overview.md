# DIXP System Architecture Documentation

## Overview

The Decision Intelligence & Explainability Platform (DIXP) is an AI-powered system designed to provide explainable and auditable insights into decision outcomes from the Decision Rules Evaluation Service (DRES).

## Key Principles

- **AI does NOT make decisions** - Only explains existing outcomes
- **AI does NOT change outcomes** - Read-only access to data
- **Evidence-based explanations** - All insights cite specific rules, data points, and execution traces
- **No hallucination** - RAG-based educator agent only uses retrieved knowledge

## System Components

### 1. MCP Servers (Model Context Protocol)
- **MCP-DRES-Server**: Interfaces with Decision Rules Evaluation Service APIs
- **MCP-Database-Server**: Provides read-only access to PostgreSQL database
- **MCP-Orchestrator**: Coordinates agent execution and tool routing

### 2. AI Agents
1. **Intent Classification Agent**: Analyzes user queries and classifies intent
2. **Data Planning Agent**: Determines what data and agents are needed
3. **Evaluation Retrieval Agent**: Fetches evaluation results from DRES
4. **Database Verification Agent**: Queries database for supporting data
5. **Trace Analysis Agent**: Analyzes execution traces and debug information
6. **Explainability Agent**: Generates final human-readable explanations
7. **Educator Agent (RAG-based)**: Provides educational information without hallucination

### 3. RAG System (Retrieval-Augmented Generation)
- **ChromaDB Vector Store**: Stores educational content embeddings
- **Sentence Transformers**: Generates embeddings for content and queries
- **LangChain**: Handles text splitting and document processing

### 4. API Layer
- **Flask REST API**: Provides HTTP endpoints for natural language queries
- **JSON Response Format**: Structured responses with explanations and metadata

## Architecture Patterns

### Orchestrator Pattern
- Sequential agent execution with conditional branching
- Context passing between agents
- Error handling and fallback mechanisms

### MCP Protocol
- Tool calling architecture for modular service communication
- Standardized interface between agents and external services
- Fault tolerance for missing services

### RAG Pattern
- Knowledge base ingestion and vector storage
- Similarity search for relevant content retrieval
- No-hallucination guarantee through retrieval-only responses

## Data Flow

1. **Query Reception**: Natural language query received via REST API
2. **Intent Classification**: Query analyzed to determine intent type
3. **Data Planning**: Required data sources and agents identified
4. **Parallel Execution**: Multiple agents fetch and process data
5. **Synthesis**: Explainability agent combines results into coherent explanation
6. **Response**: Structured JSON response returned to user

## Security & Compliance

- **Read-only access**: No modifications to underlying data or decisions
- **Audit trails**: All agent interactions logged
- **Data isolation**: Sensitive data handled through secure MCP servers
- **API authentication**: OpenAI API key required for LLM access

## Performance Characteristics

- **Response time**: < 30 seconds for typical queries
- **Scalability**: Horizontal scaling through MCP server distribution
- **Caching**: Vector store caching for RAG retrieval
- **Error handling**: Graceful degradation when services unavailable

## Deployment Architecture

### Development Environment
- Local Flask server on port 5000
- MCP servers on ports 3001-3002
- ChromaDB local persistence

### Production Environment
- Containerized deployment (Docker)
- Load balancer for API scaling
- External vector database (ChromaDB Cloud or similar)
- Monitoring and logging infrastructure

## Integration Points

- **DRES APIs**: RESTful endpoints for evaluation and record retrieval
- **PostgreSQL Database**: Structured data storage
- **OpenAI GPT-4**: LLM backend for agent reasoning
- **ChromaDB**: Vector storage for RAG system

## Future Enhancements

- **Multi-modal explanations**: Support for charts and visualizations
- **Batch processing**: Asynchronous query handling
- **Advanced RAG**: Hybrid retrieval with web search
- **Model fine-tuning**: Domain-specific LLM training
- **Real-time monitoring**: Live decision explanation dashboards