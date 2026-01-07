# DIXP Configuration Guide

## Overview

This guide covers the configuration options for the Decision Intelligence & Explainability Platform (DIXP) across different deployment environments.

## Configuration Files

### Main Configuration File (`config/config.json`)

```json
{
  "system": {
    "name": "DIXP",
    "version": "1.0.0",
    "environment": "development",
    "debug": true,
    "log_level": "INFO"
  },
  "api": {
    "host": "0.0.0.0",
    "port": 5000,
    "cors_origins": ["http://localhost:3000"],
    "rate_limit": {
      "requests_per_minute": 60,
      "burst_limit": 10
    },
    "timeout": {
      "request": 30,
      "llm": 60,
      "database": 10
    }
  },
  "llm": {
    "provider": "openai",
    "model": "gpt-4",
    "temperature": 0.1,
    "max_tokens": 2000,
    "retry_attempts": 3,
    "retry_delay": 1.0
  },
  "rag": {
    "vector_store": "chromadb",
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
    "chunk_size": 1000,
    "chunk_overlap": 200,
    "similarity_threshold": 0.7,
    "max_results": 5
  },
  "database": {
    "type": "postgresql",
    "host": "localhost",
    "port": 5432,
    "database": "dixp",
    "user": "dixp",
    "ssl_mode": "require",
    "connection_pool": {
      "min_connections": 5,
      "max_connections": 20,
      "connection_timeout": 30
    }
  },
  "dres": {
    "base_url": "https://dres-api.example.com",
    "api_version": "v1",
    "timeout": 30,
    "retry_attempts": 3,
    "rate_limit": {
      "requests_per_minute": 30
    }
  },
  "mcp": {
    "servers": {
      "dres": {
        "host": "localhost",
        "port": 3001,
        "timeout": 30
      },
      "database": {
        "host": "localhost",
        "port": 3002,
        "timeout": 30
      }
    },
    "client": {
      "timeout": 30,
      "retry_attempts": 2
    }
  },
  "monitoring": {
    "enabled": true,
    "metrics_port": 9090,
    "health_check_interval": 30,
    "performance_monitoring": {
      "llm_latency_tracking": true,
      "rag_performance_tracking": true,
      "api_response_times": true
    }
  },
  "security": {
    "api_key_required": true,
    "rate_limiting": true,
    "input_validation": true,
    "output_sanitization": true,
    "audit_logging": true
  }
}
```

## Environment Variables

### Required Environment Variables

```bash
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_ORGANIZATION=your_org_id_optional

# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/dixp
DB_HOST=localhost
DB_PORT=5432
DB_NAME=dixp
DB_USER=dixp
DB_PASSWORD=your_db_password

# DRES API Configuration
DRES_API_KEY=your_dres_api_key
DRES_BASE_URL=https://dres-api.example.com
DRES_API_VERSION=v1

# System Configuration
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO
SECRET_KEY=your_secret_key_for_sessions

# Optional: Redis for caching
REDIS_URL=redis://localhost:6379
```

### Environment-Specific Configurations

#### Development Environment
```bash
export ENVIRONMENT=development
export DEBUG=true
export LOG_LEVEL=DEBUG
export OPENAI_API_KEY=sk-dev-...
export DATABASE_URL=postgresql://dixp:dev_password@localhost:5432/dixp_dev
export DRES_API_KEY=dev_key
```

#### Staging Environment
```bash
export ENVIRONMENT=staging
export DEBUG=false
export LOG_LEVEL=INFO
export OPENAI_API_KEY=sk-staging-...
export DATABASE_URL=postgresql://dixp:staging_password@staging-db:5432/dixp_staging
export DRES_API_KEY=staging_key
```

#### Production Environment
```bash
export ENVIRONMENT=production
export DEBUG=false
export LOG_LEVEL=WARNING
export OPENAI_API_KEY=sk-prod-...
export DATABASE_URL=postgresql://dixp:prod_password@prod-db:5432/dixp_prod
export DRES_API_KEY=prod_key
```

## Configuration Validation

### Configuration Schema Validation

The system validates configuration files against a JSON schema to ensure correctness:

```python
import json
import jsonschema

def validate_config(config_path: str) -> bool:
    """Validate configuration file against schema."""
    with open(config_path) as f:
        config = json.load(f)

    with open('config/schema.json') as f:
        schema = json.load(f)

    try:
        jsonschema.validate(config, schema)
        return True
    except jsonschema.ValidationError as e:
        print(f"Configuration validation error: {e}")
        return False
```

### Configuration Schema (`config/schema.json`)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["system", "api", "llm", "rag", "database", "dres"],
  "properties": {
    "system": {
      "type": "object",
      "required": ["name", "version", "environment"],
      "properties": {
        "name": {"type": "string"},
        "version": {"type": "string"},
        "environment": {"enum": ["development", "staging", "production"]},
        "debug": {"type": "boolean"},
        "log_level": {"enum": ["DEBUG", "INFO", "WARNING", "ERROR"]}
      }
    },
    "api": {
      "type": "object",
      "required": ["host", "port"],
      "properties": {
        "host": {"type": "string"},
        "port": {"type": "integer", "minimum": 1, "maximum": 65535},
        "cors_origins": {
          "type": "array",
          "items": {"type": "string", "format": "uri"}
        },
        "rate_limit": {
          "type": "object",
          "properties": {
            "requests_per_minute": {"type": "integer", "minimum": 1},
            "burst_limit": {"type": "integer", "minimum": 1}
          }
        },
        "timeout": {
          "type": "object",
          "properties": {
            "request": {"type": "integer", "minimum": 1},
            "llm": {"type": "integer", "minimum": 1},
            "database": {"type": "integer", "minimum": 1}
          }
        }
      }
    },
    "llm": {
      "type": "object",
      "required": ["provider", "model"],
      "properties": {
        "provider": {"enum": ["openai", "anthropic", "local"]},
        "model": {"type": "string"},
        "temperature": {"type": "number", "minimum": 0, "maximum": 2},
        "max_tokens": {"type": "integer", "minimum": 1},
        "retry_attempts": {"type": "integer", "minimum": 0},
        "retry_delay": {"type": "number", "minimum": 0}
      }
    },
    "rag": {
      "type": "object",
      "required": ["vector_store", "embedding_model"],
      "properties": {
        "vector_store": {"enum": ["chromadb", "pinecone", "weaviate"]},
        "embedding_model": {"type": "string"},
        "chunk_size": {"type": "integer", "minimum": 100},
        "chunk_overlap": {"type": "integer", "minimum": 0},
        "similarity_threshold": {"type": "number", "minimum": 0, "maximum": 1},
        "max_results": {"type": "integer", "minimum": 1}
      }
    },
    "database": {
      "type": "object",
      "required": ["type", "host", "port", "database", "user"],
      "properties": {
        "type": {"enum": ["postgresql", "mysql", "sqlite"]},
        "host": {"type": "string"},
        "port": {"type": "integer", "minimum": 1, "maximum": 65535},
        "database": {"type": "string"},
        "user": {"type": "string"},
        "ssl_mode": {"enum": ["disable", "require", "verify-ca", "verify-full"]},
        "connection_pool": {
          "type": "object",
          "properties": {
            "min_connections": {"type": "integer", "minimum": 1},
            "max_connections": {"type": "integer", "minimum": 1},
            "connection_timeout": {"type": "integer", "minimum": 1}
          }
        }
      }
    },
    "dres": {
      "type": "object",
      "required": ["base_url"],
      "properties": {
        "base_url": {"type": "string", "format": "uri"},
        "api_version": {"type": "string"},
        "timeout": {"type": "integer", "minimum": 1},
        "retry_attempts": {"type": "integer", "minimum": 0},
        "rate_limit": {
          "type": "object",
          "properties": {
            "requests_per_minute": {"type": "integer", "minimum": 1}
          }
        }
      }
    }
  }
}
```

## Runtime Configuration Management

### Configuration Loading Priority

1. **Default values** (hardcoded in code)
2. **Configuration file** (`config/config.json`)
3. **Environment variables** (override file values)
4. **Runtime overrides** (for testing/debugging)

### Dynamic Configuration Updates

The system supports dynamic configuration updates without restart for certain parameters:

```python
from config import ConfigManager

# Update configuration at runtime
config_manager = ConfigManager()
config_manager.update_config({
    "llm": {
        "temperature": 0.2,
        "max_tokens": 1500
    },
    "rag": {
        "max_results": 3
    }
})
```

## Security Configuration

### API Key Management

```python
# Secure API key storage
import os
from cryptography.fernet import Fernet

class SecureConfig:
    def __init__(self):
        self.key = os.getenv('CONFIG_ENCRYPTION_KEY')
        self.cipher = Fernet(self.key)

    def encrypt_api_key(self, api_key: str) -> str:
        return self.cipher.encrypt(api_key.encode()).decode()

    def decrypt_api_key(self, encrypted_key: str) -> str:
        return self.cipher.decrypt(encrypted_key.encode()).decode()
```

### Input Validation Configuration

```json
{
  "validation": {
    "query": {
      "max_length": 1000,
      "allowed_chars": "a-zA-Z0-9 .,!?-",
      "block_patterns": ["<script>", "javascript:", "data:"]
    },
    "response": {
      "sanitize_html": true,
      "max_length": 5000,
      "allowed_tags": ["p", "br", "strong", "em"]
    }
  }
}
```

## Performance Tuning

### Connection Pool Configuration

```json
{
  "database": {
    "connection_pool": {
      "min_connections": 5,
      "max_connections": 20,
      "connection_timeout": 30,
      "idle_timeout": 300,
      "max_lifetime": 3600
    }
  },
  "llm": {
    "connection_pool": {
      "max_concurrent_requests": 10,
      "request_timeout": 60
    }
  }
}
```

### Caching Configuration

```json
{
  "cache": {
    "enabled": true,
    "backend": "redis",
    "ttl": {
      "embeddings": 3600,
      "api_responses": 300,
      "llm_responses": 1800
    },
    "redis": {
      "host": "localhost",
      "port": 6379,
      "db": 0,
      "password": null
    }
  }
}
```

## Monitoring Configuration

### Metrics Configuration

```json
{
  "monitoring": {
    "metrics": {
      "enabled": true,
      "port": 9090,
      "path": "/metrics",
      "collectors": {
        "request_count": true,
        "request_latency": true,
        "error_count": true,
        "llm_usage": true,
        "rag_performance": true,
        "database_connections": true
      }
    },
    "logging": {
      "level": "INFO",
      "format": "json",
      "handlers": ["console", "file"],
      "file": {
        "path": "/var/log/dixp/app.log",
        "max_size": "100MB",
        "backup_count": 5
      }
    }
  }
}
```

### Health Check Configuration

```json
{
  "health_checks": {
    "enabled": true,
    "interval": 30,
    "checks": {
      "database": {
        "query": "SELECT 1",
        "timeout": 5
      },
      "llm": {
        "test_prompt": "Hello",
        "timeout": 10
      },
      "rag": {
        "test_query": "test query",
        "timeout": 15
      },
      "external_apis": {
        "dres": {
          "endpoint": "/health",
          "timeout": 5
        }
      }
    }
  }
}
```

## Environment-Specific Overrides

### Development Overrides

```json
{
  "debug": true,
  "log_level": "DEBUG",
  "monitoring": {
    "metrics": {
      "enabled": false
    }
  },
  "security": {
    "api_key_required": false
  }
}
```

### Production Overrides

```json
{
  "debug": false,
  "log_level": "WARNING",
  "api": {
    "rate_limit": {
      "requests_per_minute": 1000,
      "burst_limit": 100
    }
  },
  "monitoring": {
    "metrics": {
      "enabled": true
    }
  },
  "cache": {
    "enabled": true
  }
}
```

## Configuration Testing

### Configuration Validation Script

```python
#!/usr/bin/env python3
"""Configuration validation script."""

import sys
import json
from pathlib import Path
from config.schema import validate_config

def main():
    config_path = Path("config/config.json")

    if not config_path.exists():
        print(f"Configuration file not found: {config_path}")
        sys.exit(1)

    if validate_config(str(config_path)):
        print("✓ Configuration is valid")
        sys.exit(0)
    else:
        print("✗ Configuration is invalid")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

### Configuration Testing Commands

```bash
# Validate configuration
python scripts/validate_config.py

# Test configuration loading
python -c "from config import load_config; print('Config loaded successfully')"

# Test database connection
python -c "from database import test_connection; test_connection()"

# Test LLM connection
python -c "from llm import test_connection; test_connection()"

# Test RAG system
python -c "from rag import test_system; test_system()"
```

This configuration guide provides comprehensive coverage of all configuration options and best practices for the DIXP system.