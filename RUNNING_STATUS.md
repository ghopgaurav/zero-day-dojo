# 🥋 Zero-Day Dojo - RUNNING STATUS

## ✅ System is LIVE and READY!

All services are up and running successfully!

---

## 🚀 Running Services

### 1. MongoDB (Database)
- **Status:** ✅ Running
- **Port:** 27017
- **Container:** dojo-mongodb
- **Purpose:** Stores RL policies and battle history

### 2. MCP Tool Service
- **Status:** ✅ Running
- **Port:** 8001
- **Container:** dojo-mcp
- **Health:** http://localhost:8001/health
- **Purpose:** Provides file and exec tools

### 3. Orchestrator + RL Engine
- **Status:** ✅ Running
- **Port:** 8000
- **Container:** dojo-orchestrator
- **Health:** http://localhost:8000/health
- **Purpose:** Coordinates battles, Red/Blue agents, RL learning
- **API Key:** ✅ Configured (Gemini)

### 4. Streamlit UI
- **Status:** ✅ Running
- **Port:** 8501
- **Container:** dojo-ui
- **URL:** http://localhost:8501
- **Purpose:** Interactive dashboard

---

## 🎮 How to Use

### Option 1: Use the Web UI (Recommended)

1. **Open your browser:**
   ```
   http://localhost:8501
   ```

2. **Start a battle:**
   - Set number of rounds (3-5 recommended)
   - Click "🚀 Start Battle"
   - Watch the AI agents battle in real-time!

3. **Observe:**
   - Round-by-round timeline
   - Red Team attacks
   - Blue Team patches
   - RL learning charts

### Option 2: Use the API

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

### Option 3: Run Test Script

```bash
./test_battle.sh
```

---

## 📊 What Happens in a Battle

### Round Flow:

1. **Red Phase:**
   - RL Engine selects attack type (epsilon-greedy)
   - Gemini generates attack command
   - MCP Service executes in Docker container
   - Orchestrator evaluates success → Red reward
   - Q-values updated and saved to MongoDB

2. **Blue Phase (if attack succeeded):**
   - RL Engine selects patch strategy (softmax)
   - MCP Service reads vulnerable code
   - Gemini generates patch
   - MCP Service applies patch
   - Orchestrator evaluates effectiveness → Blue reward
   - Weights updated and saved to MongoDB

3. **Learning:**
   - Both agents improve their strategies
   - Policies persist in MongoDB
   - Next battle uses learned knowledge

---

## 🔍 Monitoring

### Check Service Health

```bash
# All services
docker-compose ps

# Orchestrator health
curl http://localhost:8000/health

# MCP Service health
curl http://localhost:8001/health

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs orchestrator
docker-compose logs mcp_service
docker-compose logs mongodb
docker-compose logs ui
```

### Check MongoDB Data

```bash
# Connect to MongoDB
docker exec -it dojo-mongodb mongosh

# In MongoDB shell:
use zeroday_dojo
show collections
db.rl_policies.find().pretty()
db.battles.find().pretty()
db.battle_rounds.find().pretty()
```

---

## 🎯 Vulnerabilities Available

The target app has 4 vulnerabilities ready to exploit:

1. **SQL Injection** - `POST /login`
   - Attack: `username=admin' OR 1=1 --`
   - Patch: Parameterized queries

2. **Directory Traversal** - `GET /files?path=`
   - Attack: `path=../../../etc/passwd`
   - Patch: Path sanitization

3. **XSS** - `GET /profile?name=`
   - Attack: `name=<script>alert(1)</script>`
   - Patch: HTML escaping

4. **Auth Bypass** - `GET /admin`
   - Attack: Direct access
   - Patch: Authentication middleware

---

## 🛠️ Management Commands

```bash
# View all services
docker-compose ps

# View logs
docker-compose logs -f

# Restart a service
docker-compose restart orchestrator

# Stop all services
docker-compose down

# Stop and remove all data
docker-compose down -v

# Rebuild a service
docker-compose build orchestrator
docker-compose up -d orchestrator
```

---

## 📈 Expected Behavior

### First Battle:
- Red attacks will likely succeed (Q-values start at 0)
- Blue patches will be applied
- RL values will start changing

### After Multiple Battles:
- Red learns which attacks work best (higher Q-values)
- Blue learns which patches are most effective (higher weights)
- System gets smarter over time!

---

## 🐛 Troubleshooting

### If UI won't load:
```bash
docker-compose logs ui
docker-compose restart ui
```

### If battles fail:
```bash
docker-compose logs orchestrator
# Check Gemini API key in .env
```

### If containers keep restarting:
```bash
docker-compose logs
docker-compose down
docker-compose up -d
```

### Reset everything:
```bash
docker-compose down -v
docker-compose up -d
```

---

## 📚 Documentation

- **START_HERE.md** - Quick start guide
- **QUICKSTART.md** - Detailed setup
- **ARCHITECTURE.md** - System design
- **CONTRIBUTING.md** - How to extend
- **DEPLOYMENT.md** - Production deployment
- **CHECKLIST.md** - Verification checklist

---

## 🎉 Success Indicators

You'll know it's working when:

✅ All 4 services show "Up" in `docker-compose ps`
✅ UI loads at http://localhost:8501
✅ Health endpoints respond
✅ Battles start and complete
✅ Red attacks execute
✅ Blue patches generate
✅ RL charts show values
✅ MongoDB stores data

---

## 🚀 Next Steps

1. **Run your first battle** - Open http://localhost:8501
2. **Watch the learning** - Run multiple battles
3. **Explore the data** - Check MongoDB
4. **Extend the system** - Add new vulnerabilities
5. **Deploy to production** - See DEPLOYMENT.md

---

## 🎯 Current Status

**System:** ✅ FULLY OPERATIONAL
**Services:** ✅ ALL RUNNING
**API Key:** ✅ CONFIGURED
**Ready for:** ✅ BATTLES

**Go to:** http://localhost:8501

**Let the AI security battle begin!** 🥋

---

Last Updated: $(date)
