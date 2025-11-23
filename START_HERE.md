# 🥋 Zero-Day Dojo - START HERE

Welcome! This is your complete, production-ready Zero-Day Dojo implementation.

## What You Have

A fully functional autonomous AI security engine where:
- 🔴 **Red Team Agent** (Gemini) launches real attacks
- 🔵 **Blue Team Agent** (Gemini) generates security patches
- 🧠 **RL Engine** learns which strategies work best
- 🐳 **Docker** keeps everything safe and isolated
- 📊 **Streamlit UI** visualizes the battles
- 💾 **MongoDB** persists learning across battles

## Quick Start (5 Minutes)

```bash
# 1. Verify everything is ready
./verify_setup.sh

# 2. Add your Gemini API key
cp .env.example .env
# Edit .env and add: GEMINI_API_KEY=your_key_here

# 3. Build and start everything
make start

# 4. Open your browser
open http://localhost:8501

# 5. Click "Start Battle" and watch!
```

## Project Structure

```
zero-day-dojo/
├── 📱 UI (Streamlit)          → Port 8501
├── 🎮 Orchestrator (FastAPI)  → Port 8000
├── 🛠️  MCP Service (FastAPI)   → Port 8001
├── 💾 MongoDB                  → Port 27017
└── 🎯 Target App (Flask)       → Dynamic ports
```

## Documentation Guide

### For Getting Started
1. **START_HERE.md** ← You are here
2. **QUICKSTART.md** - Detailed 5-minute setup
3. **README.md** - Main project documentation

### For Understanding
4. **PROJECT_OVERVIEW.md** - Complete system overview
5. **ARCHITECTURE.md** - Technical design details

### For Extending
6. **CONTRIBUTING.md** - How to add features
7. **DEPLOYMENT.md** - Production deployment

## Key Files

### Target Application (Vulnerable)
- `target_app/app.py` - Flask app with 4 vulnerabilities
- `target_app/db_init.py` - Database setup

### MCP Tool Service
- `mcp_service/main.py` - File and exec tools

### Orchestrator (Main Backend)
- `orchestrator/main.py` - Battle coordination
- `orchestrator/rl_engine.py` - Reinforcement learning
- `orchestrator/gemini_agents.py` - Red & Blue AI agents
- `orchestrator/database.py` - MongoDB interface

### User Interface
- `ui/app.py` - Streamlit dashboard

### Infrastructure
- `docker-compose.yml` - All services
- `Makefile` - Convenient commands
- `docker/` - All Dockerfiles

## Common Commands

```bash
# Start everything
make start

# View logs
make logs

# Stop everything
make down

# Clean everything (including data)
make clean

# Test target app vulnerabilities
make test-target

# Rebuild after changes
make build
```

## What Happens in a Battle?

1. **Round 1-N:**
   - Red Agent selects attack (SQL injection, XSS, etc.)
   - Gemini generates attack command
   - Attack executes in Docker container
   - Red gets reward based on success
   - If attack succeeds:
     - Blue Agent selects patch strategy
     - Gemini generates code patch
     - Patch applied to vulnerable code
     - Blue gets reward based on effectiveness
   - Both agents update their RL policies

2. **Learning:**
   - Red learns which attacks work best
   - Blue learns which patches are most effective
   - Policies persist in MongoDB
   - Next battle uses learned knowledge

## Vulnerabilities Included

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

## Troubleshooting

### Docker not running?
```bash
# Start Docker Desktop and wait for it to be ready
```

### Services won't start?
```bash
# Check what's wrong
docker-compose ps
docker-compose logs

# Restart
docker-compose down
docker-compose up -d
```

### No Gemini API key?
```bash
# System will work with fallback templates
# But for best results, get a free key:
# https://makersuite.google.com/app/apikey
```

### Port already in use?
```bash
# Check what's using the port
lsof -i :8501  # or :8000, :8001, :27017

# Stop the conflicting service or change ports in docker-compose.yml
```

## Testing

### Test Target App
```bash
./test_system.sh
```

### Test APIs
```bash
./scripts/test_api.sh
```

### Manual Testing
```bash
# Start target app
docker run --rm -p 5000:5000 dojo-target

# Test SQL injection
curl -X POST 'http://localhost:5000/login' \
  -d "username=admin' OR 1=1 --&password=test"
```

## Next Steps

### Immediate
1. Run your first battle
2. Watch the RL learning charts
3. Run multiple battles to see improvement

### Short Term
1. Add new vulnerabilities (see CONTRIBUTING.md)
2. Tune RL parameters
3. Improve Gemini prompts

### Long Term
1. GitHub integration for PR testing
2. Multiple target applications
3. Advanced RL algorithms (DQN, PPO)
4. Production deployment (see DEPLOYMENT.md)

## Architecture at a Glance

```
User → UI → Orchestrator → {
    Red Agent (Gemini) → MCP Service → Docker Container
    Blue Agent (Gemini) → MCP Service → Docker Container
    RL Engine → MongoDB
}
```

## Key Technologies

- **AI:** Google Gemini 1.5 Flash/Pro
- **RL:** Epsilon-greedy + Softmax bandits
- **Backend:** FastAPI (async)
- **Frontend:** Streamlit
- **Database:** MongoDB
- **Containers:** Docker + Docker Compose
- **Language:** Python 3.11

## Security Notes

✅ **Safe:**
- All attacks run in isolated containers
- Path validation prevents escapes
- Command timeouts prevent hangs
- Automatic cleanup

⚠️ **Important:**
- Keep Gemini API key secure (use .env)
- Don't expose MongoDB without auth in production
- Set resource limits on containers
- Use HTTPS in production

## Getting Help

1. **Check logs:** `docker-compose logs -f`
2. **Verify setup:** `./verify_setup.sh`
3. **Read docs:** See documentation list above
4. **Test system:** `./test_system.sh`
5. **Open issue:** GitHub Issues

## Success Indicators

You'll know it's working when:
- ✅ All services show "Up" in `docker-compose ps`
- ✅ UI loads at http://localhost:8501
- ✅ Battle starts and shows rounds
- ✅ Red attacks succeed initially
- ✅ Blue patches get applied
- ✅ RL charts show changing values
- ✅ MongoDB stores battle history

## Performance

**Expected:**
- Battle startup: ~5 seconds
- Round execution: ~10-30 seconds
- Memory usage: ~2GB total
- Disk usage: ~1GB

**Scales to:**
- Multiple concurrent battles (with async)
- Hundreds of rounds
- Thousands of battles in history

## What Makes This Special?

1. **Real AI** - Not templates, actual Gemini intelligence
2. **Real Learning** - RL policies improve over time
3. **Real Attacks** - Actual exploits in safe containers
4. **Real Patches** - Generated code fixes
5. **Production Ready** - Complete, documented, deployable

## Credits

Built with:
- Google Gemini for AI
- FastAPI for performance
- Streamlit for rapid UI
- MongoDB for persistence
- Docker for safety

## License

MIT - See LICENSE file

---

## Ready? Let's Go! 🚀

```bash
./verify_setup.sh && make start
```

Then open http://localhost:8501 and click "Start Battle"!

Watch AI agents battle and learn in real-time. 🥋
