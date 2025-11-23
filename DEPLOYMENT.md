# Zero-Day Dojo - Deployment Guide

## Local Development (Recommended for MVP)

### Prerequisites
- Docker Desktop with 4GB+ RAM
- Docker Compose
- Gemini API key

### Setup
```bash
# 1. Configure
cp .env.example .env
# Edit .env and add GEMINI_API_KEY

# 2. Verify setup
./verify_setup.sh

# 3. Build and start
make start

# 4. Access
open http://localhost:8501
```

## Production Deployment

### Option 1: Docker Compose (Single Server)

**Requirements:**
- Ubuntu 22.04+ or similar
- Docker & Docker Compose
- 8GB+ RAM
- 20GB+ disk

**Setup:**
```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Clone repo
git clone <repo-url>
cd zero-day-dojo

# Configure
cp .env.example .env
nano .env  # Add production values

# Set production MongoDB password
echo "MONGO_URL=mongodb://admin:secure_password@mongodb:27017" >> .env

# Build
docker build -f docker/Dockerfile.target -t dojo-target .
docker-compose build

# Start with restart policy
docker-compose up -d --restart=always

# Setup nginx reverse proxy (optional)
# See nginx config below
```

**Security Hardening:**
```bash
# 1. Enable MongoDB authentication
# Edit docker-compose.yml:
mongodb:
  environment:
    - MONGO_INITDB_ROOT_USERNAME=admin
    - MONGO_INITDB_ROOT_PASSWORD=secure_password

# 2. Use secrets for API keys
# Create docker secret:
echo "your_gemini_key" | docker secret create gemini_api_key -

# 3. Limit container resources
# Edit docker-compose.yml:
orchestrator:
  deploy:
    resources:
      limits:
        cpus: '2'
        memory: 2G

# 4. Enable firewall
ufw allow 22
ufw allow 80
ufw allow 443
ufw enable
```

### Option 2: Kubernetes (Scalable)

**Requirements:**
- Kubernetes cluster (GKE, EKS, AKS, or self-hosted)
- kubectl configured
- Helm (optional)

**Kubernetes Manifests:**

`k8s/namespace.yaml`:
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: zero-day-dojo
```

`k8s/mongodb.yaml`:
```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: mongodb
  namespace: zero-day-dojo
spec:
  serviceName: mongodb
  replicas: 1
  selector:
    matchLabels:
      app: mongodb
  template:
    metadata:
      labels:
        app: mongodb
    spec:
      containers:
      - name: mongodb
        image: mongo:7.0
        ports:
        - containerPort: 27017
        volumeMounts:
        - name: data
          mountPath: /data/db
  volumeClaimTemplates:
  - metadata:
      name: data
    spec:
      accessModes: ["ReadWriteOnce"]
      resources:
        requests:
          storage: 10Gi
---
apiVersion: v1
kind: Service
metadata:
  name: mongodb
  namespace: zero-day-dojo
spec:
  ports:
  - port: 27017
  selector:
    app: mongodb
```

`k8s/orchestrator.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orchestrator
  namespace: zero-day-dojo
spec:
  replicas: 2
  selector:
    matchLabels:
      app: orchestrator
  template:
    metadata:
      labels:
        app: orchestrator
    spec:
      containers:
      - name: orchestrator
        image: your-registry/dojo-orchestrator:latest
        ports:
        - containerPort: 8000
        env:
        - name: MONGO_URL
          value: mongodb://mongodb:27017
        - name: GEMINI_API_KEY
          valueFrom:
            secretKeyRef:
              name: gemini-secret
              key: api-key
        resources:
          limits:
            cpu: "1"
            memory: "1Gi"
          requests:
            cpu: "500m"
            memory: "512Mi"
---
apiVersion: v1
kind: Service
metadata:
  name: orchestrator
  namespace: zero-day-dojo
spec:
  type: ClusterIP
  ports:
  - port: 8000
  selector:
    app: orchestrator
```

**Deploy:**
```bash
# Create namespace
kubectl apply -f k8s/namespace.yaml

# Create secrets
kubectl create secret generic gemini-secret \
  --from-literal=api-key=your_key \
  -n zero-day-dojo

# Deploy services
kubectl apply -f k8s/mongodb.yaml
kubectl apply -f k8s/mcp-service.yaml
kubectl apply -f k8s/orchestrator.yaml
kubectl apply -f k8s/ui.yaml

# Expose UI
kubectl apply -f k8s/ingress.yaml
```

### Option 3: Cloud Platforms

#### AWS Deployment

**Using ECS:**
```bash
# 1. Build and push images
aws ecr create-repository --repository-name dojo-orchestrator
docker build -f docker/Dockerfile.orchestrator -t dojo-orchestrator .
docker tag dojo-orchestrator:latest <account>.dkr.ecr.<region>.amazonaws.com/dojo-orchestrator:latest
docker push <account>.dkr.ecr.<region>.amazonaws.com/dojo-orchestrator:latest

# 2. Create ECS cluster
aws ecs create-cluster --cluster-name zero-day-dojo

# 3. Create task definitions
aws ecs register-task-definition --cli-input-json file://ecs-task-def.json

# 4. Create services
aws ecs create-service --cluster zero-day-dojo --service-name orchestrator --task-definition orchestrator --desired-count 2
```

**Using EKS:**
```bash
# 1. Create EKS cluster
eksctl create cluster --name zero-day-dojo --region us-west-2 --nodes 3

# 2. Deploy using kubectl (see Kubernetes section above)
```

#### GCP Deployment

**Using Cloud Run:**
```bash
# 1. Build and push
gcloud builds submit --tag gcr.io/PROJECT_ID/dojo-orchestrator

# 2. Deploy
gcloud run deploy orchestrator \
  --image gcr.io/PROJECT_ID/dojo-orchestrator \
  --platform managed \
  --region us-central1 \
  --set-env-vars MONGO_URL=mongodb://...,GEMINI_API_KEY=...
```

**Using GKE:**
```bash
# 1. Create GKE cluster
gcloud container clusters create zero-day-dojo --num-nodes=3

# 2. Deploy using kubectl
```

#### Azure Deployment

**Using Container Instances:**
```bash
# 1. Create resource group
az group create --name zero-day-dojo --location eastus

# 2. Deploy containers
az container create \
  --resource-group zero-day-dojo \
  --name orchestrator \
  --image your-registry/dojo-orchestrator:latest \
  --environment-variables MONGO_URL=... GEMINI_API_KEY=...
```

## Nginx Reverse Proxy

`/etc/nginx/sites-available/zero-day-dojo`:
```nginx
server {
    listen 80;
    server_name dojo.yourdomain.com;

    # UI
    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }

    # API
    location /api/ {
        proxy_pass http://localhost:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Enable:
```bash
ln -s /etc/nginx/sites-available/zero-day-dojo /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx

# Add SSL with Let's Encrypt
certbot --nginx -d dojo.yourdomain.com
```

## Monitoring

### Prometheus + Grafana

`docker-compose.monitoring.yml`:
```yaml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
    ports:
      - "9090:9090"

  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
```

### Logging

**Using ELK Stack:**
```bash
docker run -d --name elasticsearch -p 9200:9200 -e "discovery.type=single-node" elasticsearch:8.11.0
docker run -d --name kibana -p 5601:5601 --link elasticsearch:elasticsearch kibana:8.11.0
docker run -d --name logstash -p 5000:5000 --link elasticsearch:elasticsearch logstash:8.11.0
```

**Configure Docker logging:**
```yaml
# docker-compose.yml
services:
  orchestrator:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

## Backup & Recovery

### MongoDB Backup

```bash
# Backup
docker exec dojo-mongodb mongodump --out /backup
docker cp dojo-mongodb:/backup ./mongodb-backup-$(date +%Y%m%d)

# Restore
docker cp ./mongodb-backup-20231201 dojo-mongodb:/backup
docker exec dojo-mongodb mongorestore /backup
```

### Automated Backups

```bash
# Add to crontab
0 2 * * * /path/to/backup-script.sh
```

`backup-script.sh`:
```bash
#!/bin/bash
BACKUP_DIR="/backups/mongodb"
DATE=$(date +%Y%m%d_%H%M%S)

docker exec dojo-mongodb mongodump --out /backup/$DATE
docker cp dojo-mongodb:/backup/$DATE $BACKUP_DIR/

# Keep only last 7 days
find $BACKUP_DIR -type d -mtime +7 -exec rm -rf {} \;
```

## Scaling

### Horizontal Scaling

**Orchestrator:**
```yaml
# docker-compose.yml
orchestrator:
  deploy:
    replicas: 3
  # Add load balancer
```

**MCP Service:**
```yaml
mcp_service:
  deploy:
    replicas: 2
```

### Vertical Scaling

```yaml
services:
  orchestrator:
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 8G
```

## Security Checklist

- [ ] Change default MongoDB password
- [ ] Use secrets for API keys
- [ ] Enable HTTPS with valid certificates
- [ ] Set up firewall rules
- [ ] Limit container resources
- [ ] Enable Docker security scanning
- [ ] Set up log monitoring
- [ ] Regular security updates
- [ ] Backup encryption
- [ ] Network isolation

## Troubleshooting

### High Memory Usage
```bash
# Check container stats
docker stats

# Limit memory
docker-compose up -d --scale orchestrator=1 --memory=2g
```

### MongoDB Connection Issues
```bash
# Check MongoDB logs
docker-compose logs mongodb

# Restart MongoDB
docker-compose restart mongodb
```

### Container Cleanup
```bash
# Remove old battle containers
docker ps -a | grep dojo-container | awk '{print $1}' | xargs docker rm -f

# Prune unused images
docker image prune -a
```

## Performance Tuning

### MongoDB Optimization
```javascript
// Create indexes
db.battle_rounds.createIndex({ battle_id: 1, round: 1 })
db.rl_policies.createIndex({ _id: 1 })
```

### Docker Optimization
```bash
# Use BuildKit
export DOCKER_BUILDKIT=1

# Multi-stage builds (already in Dockerfiles)

# Use .dockerignore
echo "*.pyc\n__pycache__\n.git" > .dockerignore
```

## Cost Optimization

### Cloud Costs
- Use spot instances for non-critical workloads
- Set up auto-scaling based on load
- Use reserved instances for predictable workloads
- Monitor Gemini API usage

### Resource Optimization
- Limit battle concurrency
- Set container resource limits
- Use efficient Docker images (alpine)
- Cache Docker layers

## Support

For deployment issues:
1. Check logs: `docker-compose logs -f`
2. Verify setup: `./verify_setup.sh`
3. Review documentation
4. Open GitHub issue
