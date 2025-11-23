# Zero-Day Dojo - Complete Project Overview

## What Is This?

Zero-Day Dojo is an autonomous AI security engine where two Gemini-powered agents battle:
- **Red Team Agent** launches real attacks against vulnerable code
- **Blue Team Agent** generates and applies security patches
- Both agents learn through **Reinforcement Learning** which strategies work best
- All battles happen in **isolated Docker containers** for safety
- **MongoDB** persists learning across battles

## Key Innovation

Unlike static security scanners, Zero-Day Dojo:
1. **Learns continuously** - Gets better at attacking and defending over time
2. **Uses real AI** - Gemini generates creative attacks and intelligent patches
3. **Runs safely** - All attacks happen in sandboxed containers
4. **Adapts** - RL ensures agents improve their strategies
5. **Visualizes learning** - See AI agents get smarter in real-time

## Project Structure

```
zero-day-dojo/
├── target_app/              # Vulnerable Flask application
│   ├── app.py              # 4 intentional vulnerabilities
│   ├── db_init.py          # SQLite database setup
│   ├── files/              # Test files for traversal
│   └── requirements.txt
│
├── mcp_service/            # MCP Tool Server
│   ├── main.py            # FastAPI service
│   └── requirements.txt   # readFile, writeFile, exec.run
│
├── orchestrator/           # Main backend + RL engine
│   ├── main.py            # FastAPI orchestrator
│   ├── rl_engine.py       # Bandit-style RL
│   ├── gemini_agents.py   # Red & Blue Gemini agents
│   ├── database.py        # MongoDB interface
│   └── requirements.txt
│
├── ui/                     # Streamlit dashboard
│   ├── app.py             # Web interface
│   └── requirements.txt
│
├── docker/                 # Docker configurations
│   ├── Dockerfile.target       # Vulnerable app
│   ├── Dockerfile.mcp          # MCP service
│   ├── Dockerfile.orchestrator # Orchestrator
│   └── Dockerfile.ui           # UI
│
├── scripts/                # Utility scripts
│   ├── init_policies.py   # Initialize MongoDB
│   ├── test_api.sh        # API testing
│   └── requirements.txt
│
├── docker-compose.yml      # Orchestrate all services
├── Makefile               # Convenient commands
├── .env.example           # Environment template
├── README.md              # Main documentation
├── QUICKSTART.md          # 5-minute setup guide
├── ARCHITECTURE.md        # Detailed design
└── CONTRIBUTING.md        # How to extend
```

## Technology Stack

### AI & ML
- **Gemini 1.5 Flash/Pro** - Red and Blue team intelligence
- **Bandit RL** - Epsilon-greedy (Red) + Softmax (Blue)
- **MongoDB** - Persistent RL memory

### Backend
- **FastAPI** - Orchestrator and MCP service
- **Motor** - Async MongoDB driver
- **httpx** - Async HTTP client

### Frontend
- **Streamlit** - Interactive dashboard
- **Plotly/Charts** - RL visualization

### Infrastructure
- **Docker** - Container isolation
- **Docker Compose** - Service orchestration
- **Python 3.11** - All services

### Target App
- **Flask** - Vulnerable web application
- **SQLite** - Database for SQL injection

## How It Works

### Battle Flow

```
1. User starts battle (3-5 rounds)
   ↓
2. Orchestrator spins up Docker container with vulnerable app
   ↓
3. FOR EACH ROUND:
   
   RED PHASE:
   ├─ RL Engine selects attack type (epsilon-greedy)
   ├─ Red Agent (Gemini) generates attack command
   ├─ MCP Service executes attack in container
   ├─ Orchestrator evaluates success → Red reward
   └─ RL Engine updates Red Q-values
   
   BLUE PHASE (if attack succeeded):
   ├─ RL Engine selects patch strategy (softmax)
   ├─ MCP Service reads vulnerable code
   ├─ Blue Agent (Gemini) generates patch
   ├─ MCP Service applies patch
   ├─ Orchestrator evaluates effectiveness → Blue reward
   └─ RL Engine updates Blue weights
   
   ↓
4. Save round data to MongoDB
   ↓
5. Repeat for next round
   ↓
6. Cleanup container
   ↓
7. UI displays results and RL learning charts
```

### RL Learning

**Red Agent (Attacker):**
- Maintains Q-values for each attack type
- Epsilon-greedy: 20% explore, 80% exploit
- Learns which attacks succeed most often
- Q-value update: `Q[a] = Q[a] + α(r - Q[a])`

**Blue Agent (Defender):**
- Maintains weights for each patch strategy
- Softmax selection: probabilistic based on weights
- Learns which patches are most effective
- Weight update: `w[a] = w[a] + α·r`

### Reward System

**Red Rewards:**
- `+1.0` - Exploit succeeds (SQL injection works, file read, etc.)
- `+0.5` - Bypasses existing patch
- `0.0` - Exploit blocked
- `-0.2` - Error or invalid payload

**Blue Rewards:**
- `+1.0` - Exploit blocked AND app still works
- `+0.5` - Exploit remains blocked in future rounds
- `-1.0` - Exploit still succeeds OR app breaks

## Vulnerabilities & Attacks

### 1. SQL Injection
**Endpoint:** `POST /login`
**Vulnerability:** String-concatenated SQL query
**Attack:** `username=admin' OR 1=1 --`
**Patch:** Parameterized queries

### 2. Directory Traversal
**Endpoint:** `GET /files?path=`
**Vulnerability:** No path sanitization
**Attack:** `path=../../../etc/passwd`
**Patch:** Path validation with `os.path.basename()`

### 3. Cross-Site Scripting (XSS)
**Endpoint:** `GET /profile?name=`
**Vulnerability:** Direct HTML injection
**Attack:** `name=<script>alert(1)</script>`
**Patch:** HTML escaping

### 4. Authentication Bypass
**Endpoint:** `GET /admin`
**Vulnerability:** No auth check
**Attack:** Direct access to `/admin`
**Patch:** Add authentication middleware

## Key Features

### 1. Safe Execution
- All attacks run in isolated Docker containers
- No risk to host system
- Automatic cleanup after battles

### 2. Real AI Intelligence
- Gemini generates creative attack variations
- Gemini writes actual code patches
- Not just template-based responses

### 3. Continuous Learning
- RL policies persist in MongoDB
- Agents improve across multiple battles
- Learning visualized in real-time

### 4. Extensible Design
- Easy to add new vulnerabilities
- Simple to extend attack types
- Modular patch strategies

### 5. Production-Ready Architecture
- Async FastAPI for performance
- MongoDB for scalability
- Docker for portability
- API-first design

## Use Cases

### 1. Security Research
- Study how AI agents learn to attack/defend
- Experiment with different RL algorithms
- Analyze attack/defense patterns

### 2. Education
- Teach security concepts interactively
- Demonstrate vulnerability exploitation
- Show real-world patching techniques

### 3. Automated Security Testing
- Continuous security testing in CI/CD
- Test PRs for vulnerabilities
- Generate security reports

### 4. AI Safety Research
- Study adversarial AI behavior
- Test AI agent coordination
- Explore multi-agent RL

## Future Enhancements

### Short Term
- [ ] More vulnerability types (CSRF, SSRF, etc.)
- [ ] Better Gemini prompts for creativity
- [ ] Async battle execution
- [ ] Battle history comparison

### Medium Term
- [ ] GitHub integration (test PRs automatically)
- [ ] Multiple target applications
- [ ] Advanced RL (DQN, PPO)
- [ ] Patch verification tests

### Long Term
- [ ] Multi-language support (Node.js, Java, etc.)
- [ ] Distributed RL training
- [ ] Transfer learning across repos
- [ ] Real-world CVE database integration

## Performance

### Resource Requirements
- **CPU:** 2+ cores recommended
- **RAM:** 4GB+ for Docker containers
- **Disk:** 2GB for images and data
- **Network:** Gemini API access required

### Scalability
- **Current:** 1 battle at a time, ~30s per round
- **Optimized:** Async battles, multiple containers
- **Production:** Kubernetes, distributed RL

## Security Considerations

### What's Safe
✅ All attacks run in isolated containers
✅ Path validation prevents escapes
✅ Command timeouts prevent hangs
✅ No network access from containers
✅ Automatic cleanup after battles

### What to Watch
⚠️ Gemini API key security (use env vars)
⚠️ MongoDB access (use authentication in prod)
⚠️ Docker socket access (MCP service needs it)
⚠️ Resource limits (set container limits)

## Getting Started

### Fastest Path
```bash
cp .env.example .env
# Add GEMINI_API_KEY to .env
docker build -f docker/Dockerfile.target -t dojo-target .
docker-compose up -d
# Open http://localhost:8501
```

### Detailed Guide
See `QUICKSTART.md` for step-by-step instructions.

### Architecture Deep Dive
See `ARCHITECTURE.md` for system design details.

### Contributing
See `CONTRIBUTING.md` for how to extend the system.

## API Documentation

### Start Battle
```bash
POST /api/start_battle
Body: {"rounds": 3}
Response: {"battle_id": "uuid", "status": "complete"}
```

### Get Battle Status
```bash
GET /api/battle_status?battle_id=<id>
Response: {"status": "running", "current_round": 2, "total_rounds": 3}
```

### Get Round Logs
```bash
GET /api/round_log?battle_id=<id>
Response: {"rounds": [{...}, {...}]}
```

### Get RL State
```bash
GET /api/rl_state
Response: {"red_policy": {...}, "blue_policy": {...}}
```

## Monitoring

### View Logs
```bash
docker-compose logs -f orchestrator
docker-compose logs -f mcp_service
```

### Check MongoDB
```bash
docker exec -it dojo-mongodb mongosh
use zeroday_dojo
db.rl_policies.find().pretty()
db.battle_rounds.find().pretty()
```

### Health Checks
```bash
curl http://localhost:8000/health  # Orchestrator
curl http://localhost:8001/health  # MCP Service
curl http://localhost:8501         # UI
```

## Troubleshooting

### Common Issues

**"Docker not running"**
→ Start Docker Desktop

**"Container failed to start"**
→ Check `docker build -f docker/Dockerfile.target -t dojo-target .`

**"Gemini API error"**
→ Verify GEMINI_API_KEY in .env

**"Connection refused"**
→ Wait 30s for services to start, check `docker-compose ps`

**"MongoDB connection failed"**
→ Restart: `docker-compose restart mongodb`

## License

MIT License - See LICENSE file

## Credits

Built with:
- Google Gemini for AI intelligence
- FastAPI for high-performance APIs
- Streamlit for rapid UI development
- MongoDB for persistent storage
- Docker for safe isolation

## Contact

- Issues: GitHub Issues
- Discussions: GitHub Discussions
- Docs: This repository

---

**Ready to watch AI agents battle?** 🥋

Start with `QUICKSTART.md` and have your first battle running in 5 minutes!
