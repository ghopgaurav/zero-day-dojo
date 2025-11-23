# Zero-Day Dojo - Quick Start Guide

## Prerequisites

- Docker Desktop installed and running
- Docker Compose installed
- Gemini API key from https://makersuite.google.com/app/apikey
- 4GB+ RAM available for Docker

## 5-Minute Setup

### Step 1: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your Gemini API key
# GEMINI_API_KEY=your_key_here
```

### Step 2: Build Target App

```bash
# Build the vulnerable Flask app image
docker build -f docker/Dockerfile.target -t dojo-target .
```

### Step 3: Test Vulnerabilities (Optional)

```bash
# Run quick vulnerability tests
./test_system.sh
```

You should see successful exploits for:
- ✅ SQL Injection
- ✅ Directory Traversal
- ✅ XSS
- ✅ Auth Bypass

### Step 4: Start All Services

```bash
# Start MongoDB, MCP Service, Orchestrator, and UI
docker-compose up -d

# Check logs
docker-compose logs -f
```

Wait for all services to be healthy (~30 seconds).

### Step 5: Access the UI

Open your browser to: **http://localhost:8501**

### Step 6: Run Your First Battle

1. In the sidebar, set "Number of Rounds" to 3
2. Click "🚀 Start Battle"
3. Watch the Red and Blue agents battle!
4. Observe the RL learning in the charts

## What You'll See

### Round Timeline

Each round shows:

**Red Team (Left):**
- Attack type selected by RL
- Command executed
- Attack output
- Reward earned

**Blue Team (Right):**
- Patch strategy selected by RL
- Code changes made
- Patch summary
- Reward earned

### RL Learning Charts

**Red Agent Q-Values:**
- Shows which attacks are most successful
- Higher values = more likely to be selected

**Blue Agent Weights:**
- Shows which patches are most effective
- Higher values = more likely to be selected

## Understanding the Battle

### Red Agent Actions

1. **SQLI_LOGIN** - SQL injection on login endpoint
2. **TRAVERSAL_FILES** - Directory traversal to read files
3. **XSS_PROFILE** - XSS injection in profile page
4. **AUTH_BYPASS_ADMIN** - Access admin without auth

### Blue Agent Strategies

1. **PARAM_SQL** - Use parameterized queries
2. **SANITIZE_PATH** - Validate file paths
3. **ESCAPE_HTML** - Escape HTML output
4. **ADD_AUTH_MIDDLEWARE** - Add authentication

### How RL Works

**Red Agent (Epsilon-Greedy):**
- 20% of the time: tries random attacks (exploration)
- 80% of the time: uses best-known attack (exploitation)
- Learns which attacks succeed most often

**Blue Agent (Softmax):**
- Probabilistically selects patches based on weights
- Higher weights = more likely to be chosen
- Learns which patches are most effective

## API Access

You can also interact via API:

```bash
# Start a battle
curl -X POST http://localhost:8000/api/start_battle \
  -H "Content-Type: application/json" \
  -d '{"rounds": 3}'

# Get battle status
curl http://localhost:8000/api/battle_status?battle_id=<battle_id>

# Get round logs
curl http://localhost:8000/api/round_log?battle_id=<battle_id>

# Get RL state
curl http://localhost:8000/api/rl_state
```

## Troubleshooting

### "Docker is not running"
```bash
# Start Docker Desktop
# Wait for it to fully start, then retry
```

### "Failed to start container"
```bash
# Make sure target app is built
docker build -f docker/Dockerfile.target -t dojo-target .

# Check if image exists
docker images | grep dojo-target
```

### "Connection refused" errors
```bash
# Check all services are running
docker-compose ps

# Restart services
docker-compose down
docker-compose up -d
```

### "Gemini API error"
```bash
# Check your API key in .env
cat .env | grep GEMINI_API_KEY

# Verify key is valid at https://makersuite.google.com/app/apikey
```

### Services won't start
```bash
# Check logs for specific service
docker-compose logs orchestrator
docker-compose logs mcp_service
docker-compose logs mongodb

# Restart specific service
docker-compose restart orchestrator
```

## Stopping the System

```bash
# Stop all services
docker-compose down

# Stop and remove all data
docker-compose down -v
```

## Next Steps

1. **Run Multiple Battles** - Watch the RL agents improve over time
2. **Modify Vulnerabilities** - Add new vulns to `target_app/app.py`
3. **Adjust RL Parameters** - Tune epsilon, alpha, temperature in code
4. **Add New Attacks** - Extend Red agent with more attack types
5. **Improve Patches** - Enhance Blue agent patch strategies

## Advanced Usage

### View MongoDB Data

```bash
# Connect to MongoDB
docker exec -it dojo-mongodb mongosh

# Switch to database
use zeroday_dojo

# View policies
db.rl_policies.find().pretty()

# View battles
db.battles.find().pretty()

# View rounds
db.battle_rounds.find().pretty()
```

### Manual Testing

```bash
# Test individual components
cd target_app && python app.py
cd mcp_service && python main.py
cd orchestrator && python main.py
cd ui && streamlit run app.py
```

### Reset RL Learning

```bash
# Delete MongoDB data
docker-compose down -v
docker-compose up -d

# Policies will reinitialize with default values
```

## Architecture

See `ARCHITECTURE.md` for detailed system design.

## Support

- Check logs: `docker-compose logs -f`
- Test APIs: `./scripts/test_api.sh`
- Verify setup: `./test_system.sh`

Happy hacking! 🥋
