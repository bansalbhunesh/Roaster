# 🚀 Roast Engine - Deployment & Setup Guide

## Table of Contents
1. [Local Development](#local-development)
2. [Docker Setup](#docker-setup)
3. [Production Deployment](#production-deployment)
4. [Database Setup](#database-setup)
5. [Monitoring & Logging](#monitoring--logging)
6. [Troubleshooting](#troubleshooting)

---

## Local Development

### Prerequisites
- Python 3.10+
- PostgreSQL 13+ (optional)
- Redis (optional)
- Node.js 18+ (for frontend)

### Setup Steps

```bash
# 1. Clone repository
git clone https://github.com/bansalbhunesh/Roaster.git
cd Roaster

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup environment
cp .env.example .env
# Edit .env with your credentials

# 5. Initialize database (if using PostgreSQL)
alembic init alembic
alembic upgrade head

# 6. Run development server
python main.py

# 7. In another terminal, run frontend
cd frontend
npm install
npm run dev
```

Access:
- API: http://localhost:8000
- API Docs: http://localhost:8000/api/docs
- Frontend: http://localhost:5173

---

## Docker Setup

### Prerequisites
- Docker 20.10+
- Docker Compose 2.0+

### Quick Start

```bash
# 1. Create .env file
cp .env.example .env
# Edit .env with your API keys

# 2. Start all services
docker-compose up -d

# 3. Check status
docker-compose ps

# 4. Initialize database
docker-compose exec backend alembic upgrade head

# 5. View logs
docker-compose logs -f backend
```

### Access Services
- API: http://localhost:8000
- API Docs: http://localhost:8000/api/docs
- Frontend: http://localhost:5173
- Database: localhost:5432
- Cache: localhost:6379

### Database Backup
```bash
# Backup database
docker-compose exec postgres pg_dump -U roaster roast_engine > backup.sql

# Restore database
docker-compose exec -T postgres psql -U roaster roast_engine < backup.sql
```

### Cleanup
```bash
# Stop services
docker-compose down

# Remove volumes (WARNING: deletes data)
docker-compose down -v

# Remove images
docker-compose down --rmi all
```

---

## Production Deployment

### AWS EC2 Deployment

```bash
# 1. Launch EC2 instance (Ubuntu 22.04)
# - Instance type: t3.medium minimum
# - Storage: 30GB
# - Security group: Allow 80, 443, 22

# 2. SSH into instance
ssh -i your-key.pem ubuntu@your-instance-ip

# 3. Install dependencies
sudo apt update
sudo apt install -y docker.io docker-compose git curl

# 4. Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# 5. Clone repository
git clone https://github.com/bansalbhunesh/Roaster.git
cd Roaster

# 6. Setup environment
cp .env.example .env
# Edit .env with production values

# 7. Start services
docker-compose up -d

# 8. Setup SSL (Let's Encrypt)
sudo apt install -y certbot python3-certbot-nginx
sudo certbot certonly --standalone -d your-domain.com
```

### Kubernetes Deployment

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: roast-engine-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: roast-engine
  template:
    metadata:
      labels:
        app: roast-engine
    spec:
      containers:
      - name: roast-engine
        image: roast-engine:v2.0.0
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: roast-secrets
              key: database-url
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: roast-secrets
              key: openai-api-key
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: roast-engine-service
spec:
  selector:
    app: roast-engine
  ports:
  - port: 80
    targetPort: 8000
  type: LoadBalancer
```

Deploy to Kubernetes:
```bash
kubectl apply -f deployment.yaml
kubectl get pods
kubectl logs -f deployment/roast-engine-backend
```

### GCP Cloud Run

```bash
# 1. Build and push image
gcloud builds submit --tag gcr.io/PROJECT_ID/roast-engine

# 2. Deploy to Cloud Run
gcloud run deploy roast-engine \
  --image gcr.io/PROJECT_ID/roast-engine \
  --platform managed \
  --region us-central1 \
  --set-env-vars DATABASE_URL=$DATABASE_URL,OPENAI_API_KEY=$OPENAI_API_KEY \
  --allow-unauthenticated

# 3. Setup Cloud SQL
gcloud sql instances create roast-db --database-version=POSTGRES_14
gcloud sql databases create roast_engine --instance=roast-db
```

### Heroku Deployment

```bash
# 1. Install Heroku CLI
curl https://cli.heroku.com/install.sh | sh

# 2. Login
heroku login

# 3. Create app
heroku create roast-engine

# 4. Add PostgreSQL
heroku addons:create heroku-postgresql:standard-0

# 5. Add Redis
heroku addons:create heroku-redis:premium-0

# 6. Set environment variables
heroku config:set OPENAI_API_KEY=your-key
heroku config:set ANTHROPIC_API_KEY=your-key
heroku config:set SECRET_KEY=your-secret

# 7. Deploy
git push heroku main

# 8. Check logs
heroku logs -t
```

---

## Database Setup

### PostgreSQL Initial Setup

```sql
-- Create database
CREATE DATABASE roast_engine;

-- Create user
CREATE USER roaster WITH PASSWORD 'secure_password';

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE roast_engine TO roaster;

-- Connect to database
\c roast_engine

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- For full-text search

-- Create indexes
CREATE INDEX idx_roasts_created ON roasts(created_at DESC);
CREATE INDEX idx_roasts_user ON roasts(user_id);
CREATE INDEX idx_roasts_score ON roasts(score DESC);
CREATE INDEX idx_users_email ON users(email);
```

### Run Migrations

```bash
# Initialize alembic (if not done)
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial schema"

# Apply migrations
alembic upgrade head

# View migration history
alembic history

# Downgrade
alembic downgrade -1
```

### Backup & Recovery

```bash
# Automated daily backup (via cron)
0 2 * * * /usr/local/bin/backup_roast_db.sh

# Manual backup
pg_dump -U roaster roast_engine > backup_$(date +%Y%m%d).sql

# Compress backup
gzip backup_$(date +%Y%m%d).sql

# Restore
gunzip backup_20240321.sql.gz
psql -U roaster roast_engine < backup_20240321.sql
```

---

## Monitoring & Logging

### Health Checks

```bash
# Application health
curl http://localhost:8000/health

# Detailed status
curl http://localhost:8000/api/v2/stats/system

# Database connection
psql -U roaster -h localhost -d roast_engine -c "SELECT 1"
```

### Logs

```bash
# View logs
docker-compose logs -f backend

# Filter by level
docker-compose logs backend | grep ERROR

# Follow specific time
docker-compose logs --since 1h backend
```

### Metrics

```bash
# Prometheus metrics
curl http://localhost:9090/metrics

# System resources
docker stats

# Database queries
psql -U roaster -d roast_engine -c "SELECT query, mean_time FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"
```

### Alerts & Monitoring

```bash
# Setup Sentry error tracking
# 1. Create account at https://sentry.io
# 2. Get DSN
# 3. Add to .env: SENTRY_DSN=your-dsn

# Setup monitoring dashboards
# Grafana + Prometheus setup in monitoring/ folder
```

---

## Troubleshooting

### Common Issues

#### Database Connection Failed
```bash
# Check if database is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Verify credentials in .env
grep DATABASE_URL .env

# Test connection
psql -U roaster -h localhost -d roast_engine -c "SELECT 1"
```

#### API Not Responding
```bash
# Check if container is running
docker-compose ps backend

# View logs
docker-compose logs -f backend

# Check port binding
netstat -tulpn | grep 8000

# Restart service
docker-compose restart backend
```

#### Memory Issues
```bash
# Check resource usage
docker stats

# Increase memory limit in docker-compose.yml:
# services:
#   backend:
#     deploy:
#       resources:
#         limits:
#           memory: 2G

# Restart
docker-compose up -d
```

#### Cache Issues
```bash
# Clear Redis cache
docker-compose exec redis redis-cli FLUSHALL

# Check Redis keys
docker-compose exec redis redis-cli KEYS "roast:*"

# Restart Redis
docker-compose restart redis
```

### Performance Optimization

```bash
# Enable query optimization
# In main.py:
app.state.sqlalchemy_echo = False  # Disable SQL logging

# Connection pooling
# In config.py:
db_pool_size = 30  # Increase for production

# Caching strategy
# Add Redis caching for frequently accessed data
# See advanced_agents.py for caching implementation
```

### Security Hardening

```bash
# Update all dependencies
pip install --upgrade -r requirements.txt

# Scan for vulnerabilities
pip install safety
safety check

# Rotate secrets
# 1. Generate new SECRET_KEY
# 2. Update in .env
# 3. Restart services
# 4. Invalidate old tokens

# Setup firewall
sudo ufw enable
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Enable HTTPS/SSL
# Use Let's Encrypt (see AWS EC2 section)
```

---

## Additional Resources

- **API Documentation**: http://localhost:8000/api/docs
- **Database Docs**: https://www.postgresql.org/docs/
- **Docker Docs**: https://docs.docker.com/
- **Kubernetes**: https://kubernetes.io/docs/
- **FastAPI**: https://fastapi.tiangolo.com/

## Support

Need help? 
- Check logs: `docker-compose logs backend`
- Open issue on GitHub
- Email: support@roast-engine.app
- Discord: [Community Server](https://discord.gg/roast-engine)

---

**Last Updated**: March 2024
**Version**: 2.0.0
