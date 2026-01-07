# DIXP API Documentation

## Overview

The DIXP API provides RESTful endpoints for natural language queries about decision outcomes. The API accepts natural language questions and returns structured explanations with evidence.

## Base URL
```
http://localhost:5000
```

## Authentication
Currently no authentication required for development. Production deployments should implement API key authentication.

## Endpoints

### POST /query

Process a natural language query about decision outcomes.

#### Request

**Headers:**
```
Content-Type: application/json
```

**Body:**
```json
{
  "query": "string (required) - Natural language question about decision outcomes"
}
```

**Example Request:**
```json
{
  "query": "Why was application 12345 rejected?"
}
```

#### Response

**Success Response (200):**
```json
{
  "explanation": "string - Human-readable explanation of the decision",
  "confidence": "string - Confidence level (high|medium|low)",
  "sources": ["array of strings - Data sources used"],
  "metadata": {
    "record_id": "string (optional) - Record ID if mentioned in query",
    "processing_time": "number - Processing time in seconds",
    "intent": "string - Classified intent of the query"
  }
}
```

**Educational Query Response (200):**
```json
{
  "educational_content": "string - Educational information from knowledge base",
  "sources": ["array of strings - Source documents"],
  "confidence": "string - Confidence level (high|medium|low)"
}
```

**Error Response (400/500):**
```json
{
  "error": "string - Error description"
}
```

#### Response Codes

- **200**: Success
- **400**: Bad Request (missing query, invalid format)
- **500**: Internal Server Error

## Query Types

### Outcome Explanation Queries
Questions about why specific decisions were made.

**Examples:**
- "Why was record 12345 approved?"
- "Explain the rejection of application ABC123"
- "What factors led to this decision?"

### Rejection Reason Queries
Specific questions about rejection reasons.

**Examples:**
- "Why was my application rejected?"
- "What are the common rejection reasons?"

### Rule Contribution Queries
Questions about how specific rules affected outcomes.

**Examples:**
- "How did the credit score rule affect this decision?"
- "Which rules were most important?"

### Data Verification Queries
Questions requiring database verification.

**Examples:**
- "Is the income data correct for this record?"
- "Verify the employment status"

### Historical Comparison Queries
Questions comparing outcomes over time.

**Examples:**
- "How have approval rates changed?"
- "Compare this decision to similar past cases"

### Educational Queries
Questions about the system itself.

**Examples:**
- "What is DIXP?"
- "How does the system work?"
- "Tell me about the architecture"

## Rate Limiting

- **Development**: No rate limiting
- **Production**: Implement appropriate rate limiting based on usage patterns

## Timeouts

- **Default timeout**: 30 seconds
- **Educational queries**: May take longer due to RAG processing

## Error Handling

### Common Errors

**Missing Query:**
```json
{
  "error": "Query is required"
}
```

**MCP Service Unavailable:**
```json
{
  "error": "Required services are currently unavailable"
}
```

**Invalid Query Format:**
```json
{
  "error": "Query must be a non-empty string"
}
```

**Processing Timeout:**
```json
{
  "error": "Query processing timed out"
}
```

## Examples

### Example 1: Outcome Explanation
**Request:**
```bash
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Why was application 12345 rejected?"}'
```

**Response:**
```json
{
  "explanation": "Application 12345 was rejected because the debt-to-income ratio exceeded the threshold of 43%. The applicant's DTI was calculated at 47.2% based on monthly debt payments of $2,340 and gross monthly income of $4,950. According to rule R-007, applications with DTI above 43% are automatically rejected.",
  "confidence": "high",
  "sources": ["dres_api", "database"],
  "metadata": {
    "record_id": "12345",
    "processing_time": 3.2,
    "intent": "outcome_explanation"
  }
}
```

### Example 2: Educational Query
**Request:**
```bash
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is DIXP?"}'
```

**Response:**
```json
{
  "educational_content": "The Decision Intelligence & Explainability Platform (DIXP) is an AI-powered system designed to provide explainable and auditable insights into decision outcomes. It does not make decisions or change outcomes, but rather explains why outcomes occurred using existing data. The explanations are evidence-based and cite specific rules, data points, and execution traces.",
  "sources": ["record.txt"],
  "confidence": "high"
}
```

### Example 3: Unknown Information
**Request:**
```bash
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the weather like today?"}'
```

**Response:**
```json
{
  "educational_content": "we don't have access to this data",
  "sources": [],
  "confidence": "low"
}
```

## API Testing

### Using cURL
```bash
# Basic query
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Why was record 12345 rejected?"}'

# Educational query
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "How does the system work?"}'
```

### Using Python
```python
import requests

response = requests.post('http://localhost:5000/query',
                        json={'query': 'Why was application 12345 rejected?'})
print(response.json())
```

### Using JavaScript/Node.js
```javascript
const response = await fetch('http://localhost:5000/query', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    query: 'Why was application 12345 rejected?'
  })
});

const result = await response.json();
console.log(result);
```

## Monitoring & Debugging

### Health Check
Currently no dedicated health check endpoint. Monitor the `/query` endpoint for availability.

### Logging
All API requests and responses are logged with timestamps. Check application logs for debugging information.

### Performance Monitoring
- Response times are included in metadata
- Monitor for timeouts and error rates
- Track query patterns and common intents

## Versioning

Current API version: v1
No versioning implemented yet. Future versions will use URL versioning (e.g., `/v2/query`).

## Future Enhancements

- **Batch Processing**: Submit multiple queries in a single request
- **Streaming Responses**: Real-time response streaming for long queries
- **Query History**: Retrieve past queries and responses
- **Feedback Loop**: Allow users to rate explanation quality
- **Advanced Filtering**: Filter responses by confidence, sources, etc.