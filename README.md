# 🔥 Roast Engine v2 - Enterprise Edition

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-purple.svg)](https://crewai.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

The world's most brutally honest feedback system. Built as a production-grade multi-agent AI orchestration platform - not a ChatGPT wrapper.

## 🎯 What's New in v2 (Enterprise Edition)

### 🚀 Enterprise Features
- ✅ **Advanced Multi-Agent System** - 7 specialized agents (Analyzer, Meme Roaster, Investor, Dev, Desi, Judge, Composer)
- ✅ **Production Database** - SQLAlchemy with PostgreSQL/SQLite support
- ✅ **User Authentication** - JWT tokens, user profiles, subscription tiers
- ✅ **Batch Processing** - Process up to 100 roasts in one request
- ✅ **Rate Limiting** - Intelligent rate limiting with tier-based access
- ✅ **Leaderboards** - Real-time global rankings
- ✅ **Analytics** - Detailed user stats, engagement metrics, viral ratings
- ✅ **API Keys** - Programmatic access with custom rate limits
- ✅ **Audit Logging** - Full compliance and security trail
- ✅ **Monitoring** - OpenTelemetry, Sentry integration, health checks
- ✅ **Caching** - Redis support for performance
- ✅ **Async Processing** - Fast, non-blocking operations throughout

### 🔥 Core Improvements
- Rewritten agent system with async/await patterns
- Enterprise-grade error handling and validation
- Comprehensive OpenAPI/Swagger documentation
- Security best practices (CORS, secrets, JWT)
- Docker-ready architecture
- CI/CD pipeline configuration
- Unit and integration tests

## 📋 Architecture

```
┌─────────────────────────────────────────────────────┐
│                   FastAPI Server                     │
│  (Authentication, Rate Limiting, Monitoring)        │
└──────────────────┬──────────────────────────────────┘
                   │
         ┌─────────▼──────────┐
         │  Roast Pipeline    │
         └─────────┬──────────┘
                   │
    ┌──────────────┼──────────────────┐
    │              │                  │
┌───▼────┐  ┌──────▼────┐  ┌────────▼────┐
│Analyzer│  │ Roasters  │  │ Judge Agent │
└───┬────┘  └──────┬────┘  └────────┬────┘
    │              │               │
    │         ┌────┴────────┬──────┴────┐
    │         │             │           │
    │    ┌────▼───┐  ┌─────▼────┐  ┌──▼──────┐
    │    │ Meme   │  │ Investor │  │ Dev    │
    │    └────────┘  └──────────┘  └────────┘
    │
    │         ┌──────────┐
    │         │ Desi     │
    │         │ Agent    │
    │         └──────────┘
    │
┌───▼──────────────────────────┐
│   Composer Agent             │
│  (Final Output Structure)    │
└──────────────────────────────┘
           │
    ┌──────▼──────┐
    │   Database  │
    │   Cache     │
    │   Storage   │
    └─────────────┘
```

## 🛠 Tech Stack

### Backend
- **Framework**: FastAPI 0.115+
- **Python**: 3.10+
- **AI**: CrewAI + LangChain + Anthropic/OpenAI
- **Database**: SQLAlchemy + PostgreSQL/SQLite
- **Cache**: Redis
- **Auth**: JWT + OAuth2

### Features
- **Rate Limiting**: slowapi
- **Monitoring**: OpenTelemetry + Sentry
- **Async**: asyncio + aiohttp
- **Testing**: pytest + pytest-asyncio
- **Docs**: Swagger UI + ReDoc

### Frontend (Separate)
- React 18+
- Tailwind CSS
- Vite
- Zustand (state management)

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- PostgreSQL or SQLite (optional)
- Redis (optional, for caching)
- OpenAI/Anthropic API Key

### Installation

```bash
# Clone repository
git clone https://github.com/bansalbhunesh/Roaster.git
cd Roaster

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your API keys

# Initialize database
alembic upgrade head

# Run server
python main.py
```

Server runs on `http://localhost:8000`
API Docs: `http://localhost:8000/api/docs`

## 📚 API Documentation

### Authentication
```bash
# Register
curl -X POST "http://localhost:8000/api/v2/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "roaster_pro",
    "password": "SecurePassword123!",
    "full_name": "John Doe"
  }'

# Login
curl -X POST "http://localhost:8000/api/v2/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePassword123!"
  }'
```

### Single Roast
```bash
curl -X POST "http://localhost:8000/api/v2/roast" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "text": "I am a passionate developer with 5 years of experience...",
    "roast_level": "medium",
    "roast_style": "all"
  }'
```

### Batch Roasting
```bash
curl -X POST "http://localhost:8000/api/v2/roast/batch" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "items": [
      {
        "text": "Resume text here...",
        "roast_level": "medium",
        "roast_style": "meme"
      },
      {
        "text": "Startup idea here...",
        "roast_level": "savage",
        "roast_style": "investor"
      }
    ]
  }'
```

### Leaderboards
```bash
curl -X GET "http://localhost:8000/api/v2/leaderboard?period=weekly&limit=20" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### User Stats
```bash
curl -X GET "http://localhost:8000/api/v2/user/stats" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 🎯 Agent Specifications

### 1. **Analyzer Agent**
- Content type detection (resume, startup, LinkedIn, product, code)
- Tone analysis
- Clarity scoring
- Originality assessment
- Structure evaluation

### 2. **Meme Roaster Agent**
- Viral, relatable humor
- Internet culture references
- TikTok/Twitter style roasts
- Meme templates
- Viral potential scoring

### 3. **Investor Roaster Agent**
- Shark Tank style feedback
- Business model critique
- Market analysis
- TAM/CAC evaluation
- Investment readiness assessment

### 4. **Developer Roaster Agent**
- Tech stack jokes
- Code quality roasts
- DevOps/Architecture humor
- Technical debt identification
- Best practices critique

### 5. **Desi Roaster Agent**
- Hindi/Indian context humor
- Cultural references
- Bollywood parallels
- Family/marriage jokes
- Indian startup ecosystem humor

### 6. **Judge Agent**
- Scores roast quality (0-10)
- Selects best lines from all agents
- Balances humor + usefulness
- Calculates viral potential
- Ensures originality

### 7. **Composer Agent**
- Structures final output
- Generates reality checks
- Creates actionable glow-up plan
- Formats for social sharing
- Adds metadata

## 🔐 Security Features

- ✅ JWT Token Authentication
- ✅ CORS Protection
- ✅ Rate Limiting (DDoS protection)
- ✅ SQL Injection Prevention (SQLAlchemy ORM)
- ✅ HTTPS Ready
- ✅ Environment Variable Secrets
- ✅ Audit Logging
- ✅ API Key Management

## 📊 Database Schema

```
users
├── id (PK)
├── email (unique)
├── username (unique)
├── password_hash
├── subscription_tier (free|pro|enterprise)
├── api_key
├── created_at
└── relationships: roasts, favorites, api_keys

roasts
├── id (PK)
├── user_id (FK)
├── input_text
├── content_type
├── roast_level
├── roast_style
├── score
├── roast_lines (JSON)
├── reality_check (JSON)
├── glow_up_plan (JSON)
├── viral_rating
├── views
├── shares
├── likes
├── created_at
└── relationships: user, analytics

roast_analytics
├── id (PK)
├── roast_id (FK)
├── sentiment_score
├── humor_score
├── actionability_score
├── originality_score
├── tags (JSON)
└── categories (JSON)

leaderboard
├── id (PK)
├── user_id (FK)
├── rank
├── total_roasts
├── total_viral_points
├── period (daily|weekly|monthly|alltime)
└── updated_at

api_keys
├── id (PK)
├── user_id (FK)
├── key (unique)
├── rate_limit
├── permissions (roast, read, share)
├── created_at
└── expires_at
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=.

# Run specific test
pytest tests/test_agents.py -v

# Run async tests
pytest -m asyncio
```

## 📈 Monitoring

### Health Checks
```bash
curl http://localhost:8000/health
```

### Metrics (Prometheus)
```bash
curl http://localhost:9090/metrics
```

### OpenTelemetry Integration
- Trace all API requests
- Monitor agent execution
- Track database queries
- Measure performance

### Sentry Integration
- Real-time error tracking
- Performance monitoring
- Release tracking
- Source map support

## 💳 Pricing Tiers

### Free Tier
- 1 roast per day
- Leaderboard read access
- Basic stats
- Community features

### Pro Tier ($99/month)
- 100 roasts per day
- Batch processing (10 items)
- Advanced analytics
- Export to CSV/PDF
- API access

### Enterprise Tier (Custom)
- Unlimited roasts
- Batch processing (100 items)
- Custom agents
- Dedicated support
- SLA guarantees
- On-premise deployment option

## 🔧 Configuration

All configuration through environment variables:

```bash
# App
ENVIRONMENT=production
SECRET_KEY=your-super-secret-key
PORT=8000
WORKERS=4

# Database
DATABASE_URL=postgresql://user:password@localhost/roast_db

# Redis
REDIS_URL=redis://localhost:6379

# LLM
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-...
PRIMARY_MODEL=gpt-4

# Monitoring
SENTRY_DSN=https://...
LOG_LEVEL=INFO

# Features
ENABLE_BATCH_PROCESSING=true
ENABLE_LEADERBOARD=true
ENABLE_API_KEYS=true
```

## 📦 Deployment

### Docker
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

### Docker Compose
```bash
docker-compose up -d
```

### Kubernetes
```bash
kubectl apply -f k8s/
```

### AWS/GCP/Azure
See deployment guides in `docs/deployment/`

## 🤝 Contributing

1. Fork repository
2. Create feature branch (`git checkout -b feature/amazing-agent`)
3. Commit changes (`git commit -m 'Add amazing roasting feature'`)
4. Push branch (`git push origin feature/amazing-agent`)
5. Open Pull Request

## 📞 Support

- **Documentation**: https://docs.roast-engine.app
- **Issues**: GitHub Issues
- **Email**: support@roast-engine.app
- **Discord**: Join community server

## 📝 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- Built with ❤️ by @bansalbhunesh and contributors
- Powered by CrewAI, LangChain, FastAPI
- Inspired by Shark Tank, Twitter roasts, and desi humor

---

⭐ **If you build something amazing with Roast Engine, give this repo a star!**

Built to go viral, not to be generic. Let's make feedback honest again. 🔥
