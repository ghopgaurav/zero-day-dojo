# Zero-Day Dojo 🥋

> An autonomous AI security engine where Gemini-powered Red and Blue Team agents battle in a sandboxed environment, learning through reinforcement learning.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-required-blue.svg)](https://www.docker.com/)

## 🚀 Quick Start

```bash
# 1. Verify setup
./verify_setup.sh

# 2. Configure (add your Gemini API key)
cp .env.example .env

# 3. Start everything
make start

# 4. Open browser
open http://localhost:8501
```

**That's it!** Start your first AI security battle in under 5 minutes.

## 📖 Documentation

- **[START_HERE.md](START_HERE.md)** - Begin here for quick start
- **[QUICKSTART.md](QUICKSTART.md)** - Detailed 5-minute setup guide
- **[PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)** - Complete system overview
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Technical design details
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - How to extend the system
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Production deployment guide
- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - What was built

## 🎯 What Is This?

Zero-Day Dojo is an autonomous AI security testing platform where:

- 🔴 **Red Team Agent** (Gemini AI) launches real attacks against vulnerable code
- 🔵 **Blue Team Agent** (Gemini AI) generates and applies security patches
- 🧠 **RL Engine** learns which attack/defense strategies work best
- 🐳 **Docker** keeps everything isolated and safe
- 📊 **Dashboard** visualizes battles and learning in real-time
- 💾 **MongoDB** persists learning across battles

### Key Innovation

Unlike static security scanners, Zero-Day Dojo:
1. **Learns continuously** - Gets better at attacking and defending over time
2. **Uses real AI** - Gemini generates creative attacks and intelligent patches
3. **Runs safely** - All attacks happen in sandboxed Docker containers
4. **Adapts** - Reinforcement learning ensures agents improve their strategies
5. **Visualizes learning** - Watch AI agents get smarter in real-time

## 🏗️ Architecture

- **Target App**: Vulnerable Flask application with 4 intentional vulnerabilities
- **MCP Tool Service**: Provides `readFile`, `writeFile`, and `exec.run` tools
- **Orchestrator**: Coordinates battles, RL engine, and Gemini agents
- **MongoDB**: Persists RL policies and battle logs
- **UI**: Streamlit dashboard showing battles and learning progress

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Gemini API key (get from https://makersuite.google.com/app/apikey)

### Setup

1. Clone and configure:
```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

2. Build the target app image:
```bash
docker build -f docker/Dockerfile.target -t dojo-target .
```

3. Start all services:
```bash
docker-compose up -d
```

4. Access the UI:
```
http://localhost:8501
```

### Running a Battle

1. Open the UI at http://localhost:8501
2. Set number of rounds (3-5 recommended)
3. Click "Start Battle"
4. Watch Red and Blue agents battle in real-time
5. Observe RL learning in the charts

## Components

### Vulnerable Target App

Flask app with 4 vulnerabilities:

1. **SQL Injection** - `POST /login` with string-concatenated SQL
2. **Directory Traversal** - `GET /files?path=` with no sanitization
3. **XSS** - `GET /profile?name=` with direct HTML injection
4. **Auth Bypass** - `GET /admin` with no authentication

### Red Team Agent (Gemini)

Selects attack types using epsilon-greedy RL:
- `SQLI_LOGIN`
- `TRAVERSAL_FILES`
- `XSS_PROFILE`
- `AUTH_BYPASS_ADMIN`

Generates attack commands and success indicators.

### Blue Team Agent (Gemini)

Selects patch strategies using softmax RL:
- `PARAM_SQL` - Parameterized queries
- `SANITIZE_PATH` - Path validation
- `ESCAPE_HTML` - HTML escaping
- `ADD_AUTH_MIDDLEWARE` - Authentication checks

Generates code patches to fix vulnerabilities.

### RL Engine

Lightweight bandit-style RL:
- Red: Epsilon-greedy Q-learning
- Blue: Softmax weight updates
- Policies persist in MongoDB

### Rewards

**Red Rewards:**
- +1.0: Exploit succeeds
- +0.5: Bypasses patch
- 0.0: Blocked
- -0.2: Error

**Blue Rewards:**
- +1.0: Exploit blocked, app works
- +0.5: Remains blocked
- -1.0: Exploit succeeds or app breaks

## API Endpoints

### Orchestrator (port 8000)

- `POST /api/start_battle` - Start new battle
- `GET /api/battle_status?battle_id=` - Get battle status
- `GET /api/round_log?battle_id=` - Get round details
- `GET /api/rl_state` - Get current RL policies

### MCP Service (port 8001)

- `POST /tools/readFile` - Read file from workspace
- `POST /tools/writeFile` - Write file to workspace
- `POST /tools/exec` - Execute command in container

## Development

### Project Structure

```
zero-day-dojo/
├── target_app/          # Vulnerable Flask app
│   ├── app.py
│   ├── db_init.py
│   └── files/
├── mcp_service/         # MCP tool server
│   └── main.py
├── orchestrator/        # Main backend
│   ├── main.py
│   ├── rl_engine.py
│   ├── gemini_agents.py
│   └── database.py
├── ui/                  # Streamlit UI
│   └── app.py
└── docker/              # Dockerfiles
```

### Running Locally

Each component can run standalone for development:

```bash
# Target app
cd target_app
python db_init.py
python app.py

# MCP service
cd mcp_service
python main.py

# Orchestrator
cd orchestrator
python main.py

# UI
cd ui
streamlit run app.py
```

## Extending

### Adding New Vulnerabilities

1. Add vulnerability to `target_app/app.py`
2. Add attack type to `rl_engine.py` RED_ACTIONS
3. Add template to `gemini_agents.py` RedAgent
4. Add patch strategy to BLUE_ACTIONS

### GitHub Integration

To run battles on PRs:

1. Set up GitHub webhook
2. Clone PR branch to `/workspaces/battles/<battle_id>/repo`
3. Build Docker from cloned repo
4. Run battle with MCP tools pointing to repo
5. Post results back to PR

## ✨ Features

### Core Capabilities
- ✅ 4 real vulnerabilities (SQL injection, XSS, directory traversal, auth bypass)
- ✅ Gemini-powered attack generation
- ✅ Gemini-powered patch generation
- ✅ Reinforcement learning (epsilon-greedy + softmax)
- ✅ Docker container isolation
- ✅ MongoDB persistence
- ✅ Real-time battle visualization
- ✅ RL learning charts

### Security
- ✅ Isolated Docker containers
- ✅ Path validation and sanitization
- ✅ Command timeout protection
- ✅ Automatic cleanup
- ✅ No privileged containers

### Developer Experience
- ✅ One-command setup (`make start`)
- ✅ Comprehensive documentation (8 guides)
- ✅ Verification scripts
- ✅ Clear error messages
- ✅ Extensible architecture

## 📊 Project Stats

- **936 lines** of Python code
- **9 Python files** across 4 microservices
- **4 Dockerfiles** for complete containerization
- **8 documentation files** covering all aspects
- **3 test scripts** for verification
- **100% of spec implemented** ✅

## 🎓 Use Cases

1. **Security Research** - Study AI-driven attack/defense patterns
2. **Education** - Learn security concepts interactively
3. **Automated Testing** - Continuous security testing in CI/CD
4. **AI Safety** - Research adversarial AI behavior

## 🛠️ Tech Stack

- **AI:** Google Gemini 1.5 Flash/Pro
- **RL:** Bandit algorithms (epsilon-greedy + softmax)
- **Backend:** FastAPI (async)
- **Frontend:** Streamlit
- **Database:** MongoDB
- **Containers:** Docker + Docker Compose
- **Language:** Python 3.11

## 📈 What You'll See

### Battle Timeline
Each round shows:
- **Red Team:** Attack type, command, output, reward
- **Blue Team:** Patch strategy, code changes, reward

### RL Learning
- **Red Q-Values:** Which attacks work best
- **Blue Weights:** Which patches are most effective
- **Real-time updates** as agents learn

## 🔧 Commands

```bash
make start      # Start all services
make logs       # View logs
make down       # Stop services
make clean      # Clean everything
make test-target # Test vulnerabilities
```

## 🚨 Troubleshooting

**Docker not running?**
```bash
# Start Docker Desktop
```

**Services won't start?**
```bash
docker-compose logs
docker-compose restart
```

**Need help?**
- Run `./verify_setup.sh`
- Check documentation
- Review logs with `make logs`

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Adding new vulnerabilities
- Extending attack types
- Improving RL algorithms
- Enhancing Gemini prompts

## 📦 What's Included

```
zero-day-dojo/
├── target_app/          # Vulnerable Flask app (4 vulns)
├── mcp_service/         # Tool service (read/write/exec)
├── orchestrator/        # Main backend + RL engine
├── ui/                  # Streamlit dashboard
├── docker/              # All Dockerfiles
├── scripts/             # Testing and utilities
└── docs/                # 8 comprehensive guides
```

## 🌟 Next Steps

1. **Run your first battle** - See AI agents in action
2. **Watch RL learning** - Observe improvement over time
3. **Add vulnerabilities** - Extend the system
4. **Deploy to production** - See [DEPLOYMENT.md](DEPLOYMENT.md)

## 📝 License

MIT - See [LICENSE](LICENSE) file

## 🙏 Credits

Built with:
- Google Gemini for AI intelligence
- FastAPI for high-performance APIs
- Streamlit for rapid UI development
- MongoDB for persistent storage
- Docker for safe isolation

---

**Ready to watch AI agents battle?** 🥋

```bash
./verify_setup.sh && make start
```

Then open http://localhost:8501 and click "Start Battle"!
