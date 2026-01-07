# DIXP Deployment Architecture

## Overview

This document describes the deployment architecture for the Decision Intelligence & Explainability Platform (DIXP) across different environments.

## Environment Types

### 1. Development Environment
Local development setup for testing and debugging.

### 2. Staging Environment
Pre-production environment for integration testing.

### 3. Production Environment
Live production environment with high availability.

## Development Deployment

### Local Setup

#### Prerequisites
- Python 3.11+
- PostgreSQL database
- DRES API access
- OpenAI API key

#### Installation Steps
```bash
# Clone repository
git clone <repository-url>
cd dixp

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env with your API keys

# Setup configuration
cp config/config.json.example config/config.json
# Edit config.json with your database and DRES settings

# Ingest RAG knowledge base
python rag/rag_ingestor.py --file record.txt
```

#### Running Services
```bash
# Terminal 1: Start MCP servers (if available)
python mcp_servers/mcp_dres_server.py      # Port 3001
python mcp_servers/mcp_database_server.py  # Port 3002

# Terminal 2: Start main application
python app.py  # Port 5000
```

#### Testing
```bash
# Run comprehensive tests
python test_educator.py
python test_api_format.py
```

## Containerized Deployment

### Docker Setup

#### Dockerfile
```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Run application
CMD ["python", "app.py"]
```

#### Docker Compose (Development)
```yaml
version: '3.8'

services:
  dixp:
    build: .
    ports:
      - "5000:5000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - DEBUG=true
    volumes:
      - ./logs:/app/logs
      - ./rag/chroma_db:/app/rag/chroma_db
    depends_on:
      - postgres
      - chromadb

  postgres:
    image: postgres:15
    environment:
      - POSTGRES_DB=dixp
      - POSTGRES_USER=dixp
      - POSTGRES_PASSWORD=password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  chromadb:
    image: chromadb/chroma:latest
    ports:
      - "8000:8000"
    volumes:
      - chroma_data:/chroma/chroma

volumes:
  postgres_data:
  chroma_data:
```

#### Docker Compose (Production)
```yaml
version: '3.8'

services:
  dixp:
    build: .
    ports:
      - "5000:5000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - DEBUG=false
    volumes:
      - ./logs:/app/logs
      - ./rag/chroma_db:/app/rag/chroma_db
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/ssl/certs
    depends_on:
      - dixp
    restart: unless-stopped
```

### Building and Running

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f dixp

# Stop services
docker-compose down
```

## Kubernetes Deployment

### Namespace
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: dixp
  labels:
    name: dixp
```

### ConfigMap
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: dixp-config
  namespace: dixp
data:
  config.json: |
    {
      "database": {
        "host": "postgres.dixp.svc.cluster.local",
        "port": 5432,
        "database": "dixp",
        "user": "dixp"
      },
      "dres": {
        "base_url": "https://dres-api.example.com",
        "api_key": "dres-api-key"
      }
    }
```

### Secret
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: dixp-secrets
  namespace: dixp
type: Opaque
data:
  openai-api-key: <base64-encoded-key>
  db-password: <base64-encoded-password>
```

### Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: dixp
  namespace: dixp
spec:
  replicas: 3
  selector:
    matchLabels:
      app: dixp
  template:
    metadata:
      labels:
        app: dixp
    spec:
      containers:
      - name: dixp
        image: dixp:latest
        ports:
        - containerPort: 5000
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: dixp-secrets
              key: openai-api-key
        - name: DEBUG
          value: "false"
        volumeMounts:
        - name: config
          mountPath: /app/config
        - name: chroma-storage
          mountPath: /app/rag/chroma_db
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 5
      volumes:
      - name: config
        configMap:
          name: dixp-config
      - name: chroma-storage
        persistentVolumeClaim:
          claimName: chroma-pvc
```

### Service
```yaml
apiVersion: v1
kind: Service
metadata:
  name: dixp
  namespace: dixp
spec:
  selector:
    app: dixp
  ports:
  - port: 80
    targetPort: 5000
  type: ClusterIP
```

### Ingress
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: dixp-ingress
  namespace: dixp
  annotations:
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
spec:
  tls:
  - hosts:
    - dixp.example.com
    secretName: dixp-tls
  rules:
  - host: dixp.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: dixp
            port:
              number: 80
```

### Persistent Volume
```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: chroma-pvc
  namespace: dixp
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
```

## Cloud Deployment Options

### AWS Deployment

#### ECS Fargate
```hcl
resource "aws_ecs_task_definition" "dixp" {
  family                   = "dixp"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = 256
  memory                   = 512

  container_definitions = jsonencode([{
    name  = "dixp"
    image = "dixp:latest"
    portMappings = [{
      containerPort = 5000
      hostPort      = 5000
    }]
    environment = [
      { name = "OPENAI_API_KEY", value = var.openai_api_key },
      { name = "DEBUG", value = "false" }
    ]
    logConfiguration = {
      logDriver = "awslogs"
      options = {
        awslogs-group         = "/ecs/dixp"
        awslogs-region        = var.region
        awslogs-stream-prefix = "ecs"
      }
    }
  }])
}
```

#### Application Load Balancer
```hcl
resource "aws_lb" "dixp" {
  name               = "dixp-lb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.lb_sg.id]
  subnets            = aws_subnet.public.*.id
}

resource "aws_lb_listener" "dixp" {
  load_balancer_arn = aws_lb.dixp.arn
  port              = "443"
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-2016-08"
  certificate_arn   = aws_acm_certificate.dixp.arn

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.dixp.arn
  }
}
```

### Azure Deployment

#### Azure Container Apps
```hcl
resource "azurerm_container_app" "dixp" {
  name                         = "dixp"
  container_app_environment_id = azurerm_container_app_environment.example.id
  resource_group_name          = azurerm_resource_group.example.name
  revision_mode                = "Single"

  template {
    container {
      name   = "dixp"
      image  = "dixp:latest"
      cpu    = 0.25
      memory = "0.5Gi"

      env {
        name  = "OPENAI_API_KEY"
        secret_name = "openai-api-key"
      }
    }
  }

  secret {
    name  = "openai-api-key"
    value = var.openai_api_key
  }
}
```

### GCP Deployment

#### Cloud Run
```hcl
resource "google_cloud_run_service" "dixp" {
  name     = "dixp"
  location = "us-central1"

  template {
    spec {
      containers {
        image = "gcr.io/project-id/dixp:latest"

        env {
          name  = "OPENAI_API_KEY"
          value = var.openai_api_key
        }

        resources {
          limits = {
            cpu    = "1000m"
            memory = "512Mi"
          }
        }
      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }
}
```

## Monitoring & Observability

### Application Monitoring
```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: dixp
  namespace: dixp
spec:
  selector:
    matchLabels:
      app: dixp
  endpoints:
  - port: web
    path: /metrics
```

### Logging
```yaml
apiVersion: logging.banzaicloud.io/v1beta1
kind: ClusterOutput
metadata:
  name: dixp-logs
  namespace: dixp
spec:
  elasticsearch:
    host: elasticsearch.dixp.svc.cluster.local
    port: 9200
    index_name: dixp-logs
```

### Alerting
```yaml
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: dixp-alerts
  namespace: dixp
spec:
  groups:
  - name: dixp
    rules:
    - alert: DIXPHighErrorRate
      expr: rate(http_requests_total{job="dixp", status=~"5.."}[5m]) > 0.1
      for: 5m
      labels:
        severity: warning
      annotations:
        summary: "High error rate on DIXP API"
```

## Backup & Recovery

### Database Backup
```bash
# Daily backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump -h localhost -U dixp dixp > backup_$DATE.sql
aws s3 cp backup_$DATE.sql s3://dixp-backups/
```

### Vector Store Backup
```bash
# ChromaDB backup
tar -czf chroma_backup_$DATE.tar.gz rag/chroma_db/
aws s3 cp chroma_backup_$DATE.tar.gz s3://dixp-backups/
```

### Disaster Recovery
1. Restore database from latest backup
2. Restore vector store from backup
3. Rebuild container images if needed
4. Update configuration with new endpoints
5. Test system functionality

## Security Considerations

### Network Security
- Use internal networking for service communication
- Implement network policies in Kubernetes
- Use security groups in cloud environments

### Secret Management
- Use Kubernetes secrets or cloud secret managers
- Rotate API keys regularly
- Implement least privilege access

### Compliance
- GDPR compliance for data processing
- SOC 2 compliance for security
- Regular security audits and penetration testing

## Performance Optimization

### Caching Strategy
- Implement Redis for API response caching
- Use CDN for static assets (if any)
- Cache vector embeddings where possible

### Scaling
- Horizontal pod autoscaling based on CPU/memory
- Database connection pooling
- Load balancer configuration

### Cost Optimization
- Use spot instances for non-critical workloads
- Implement auto-scaling based on demand
- Monitor resource usage and optimize allocations