# Zero-Day Dojo Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         User Interface                       │
│                    (Streamlit - Port 8501)                   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    Orchestrator + RL Engine                  │
│                    (FastAPI - Port 8000)                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Red Agent   │  │  Blue Agent  │  │  RL Engine   │     │
│  │   (Gemini)   │  │   (Gemini)   │  │   (Bandit)   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└────────────┬────────────────────────────────┬───────────────┘
             │                                │
             ▼                                ▼
┌────────────────────────────┐    ┌──────────────────────────┐
│     MCP Tool Service       │    │       MongoDB            │
│   (FastAPI - Port 8001)    │    │     (Port 27017)         │
│  ┌──────────────────────┐  │    │  ┌────────────────────┐ │
│  │ readFile             │  │    │  │ rl_policies        │ │
│  │ writeFile            │  │    │  │ battle_rounds      │ │
│  │ exec.run             │  │    │  │ battles            │ │
│  └──────────────────────┘  │    │  └────────────────────┘ │
└────────────┬───────────────┘    └──────────────────────────┘
             │
             ▼
┌────────────────────────────┐
│   Docker Sandbox           │
│   (Target App Container)   │
│  ┌──────────────────────┐  │
│  │  Vulnerable Flask    │  │
│  │  App (Port 5000)     │  │
│  └──────────────────────┘  │
└────────────────────────────┘
```

## Component Details

### 1. Target Application (Vulnerable Flask App)

**Purpose:** Intentionally vulnerable web application for testing

**Vulnerabilities:**
- SQL Injection in `/login` endpoint
- Directory Traversal in `/files` endpoint
- XSS in `/profile` endpoint
- Auth Bypass in `/admin` endpoint

**Tech Stack:** Python 3.11, Flask, SQLite

### 2. MCP Tool Service

**Purpose:** Provides safe, controlled access to file system and command execution

**Tools:**
- `readFile(path)` - Read files from workspace
- `writeFile(path, content)` - Write files to workspace
- `exec.run(cmd, args, container_id)` - Execute commands in Docker

**Security:**
- Path validation to prevent escapes
- Automatic backups before writes
- Command timeout protection
- Container isolation

### 3. Orchestrator + RL Engine

**Purpose:** Coordinates battles, manages RL policies, calls Gemini agents

**Components:**

#### Red Agent (Gemini)
- Selects attack type using epsilon-greedy
- Generates attack commands
- Defines success indicators

#### Blue Agent (Gemini)
- Selects patch strategy using softmax
- Generates code patches
- Provides patch summaries

#### RL Engine
- Maintains Q-values (Red) and weights (Blue)
- Updates policies based on rewards
- Persists to MongoDB

**Battle Flow:**
1. Initialize battle and container
2. For each round:
   - Red selects and executes attack
   - Evaluate attack success → Red reward
   - Update Red Q-values
   - If attack succeeded:
     - Blue selects patch strategy
     - Generate and apply patch
     - Evaluate patch effectiveness → Blue reward
     - Update Blue weights
   - Save round to MongoDB
3. Cleanup container

### 4. MongoDB

**Purpose:** Persistent storage for RL state and battle history

**Collections:**

#### rl_policies
```json
{
  "_id": "red_policy",
  "q_values": {"SQLI_LOGIN": 0.5, ...},
  "epsilon": 0.2,
  "alpha": 0.5
}
```

#### battle_rounds
```json
{
  "battle_id": "uuid",
  "round": 1,
  "red_action": "SQLI_LOGIN",
  "blue_action": "PARAM_SQL",
  "red_reward": 1.0,
  "blue_reward": 0.5,
  "attack_command": "curl ...",
  "attack_result": {...},
  "patch_summary": "...",
  "timestamp": "ISO8601"
}
```

#### battles
```json
{
  "_id": "uuid",
  "status": "running",
  "current_round": 2,
  "total_rounds": 5
}
```

### 5. UI (Streamlit)

**Purpose:** Visual interface for starting battles and viewing results

**Features:**
- Start battle with configurable rounds
- Real-time battle status
- Round-by-round timeline
- RL learning visualization
- Attack/defense details

## Data Flow

### Battle Execution Flow

```
1. User clicks "Start Battle" in UI
   ↓
2. UI → POST /api/start_battle → Orchestrator
   ↓
3. Orchestrator creates battle_id, starts Docker container
   ↓
4. For each round:
   ↓
5. RL Engine selects Red action (epsilon-greedy)
   ↓
6. Orchestrator → Red Agent (Gemini) → attack spec
   ↓
7. Orchestrator → MCP exec.run → execute attack in container
   ↓
8. Evaluate attack result → Red reward
   ↓
9. RL Engine updates Red Q-values → MongoDB
   ↓
10. If attack succeeded:
    ↓
11. RL Engine selects Blue action (softmax)
    ↓
12. Orchestrator → MCP readFile → get vulnerable code
    ↓
13. Orchestrator → Blue Agent (Gemini) → patch spec
    ↓
14. Orchestrator → MCP writeFile → apply patch
    ↓
15. Evaluate patch effectiveness → Blue reward
    ↓
16. RL Engine updates Blue weights → MongoDB
    ↓
17. Save round data → MongoDB
    ↓
18. Repeat for next round
    ↓
19. Cleanup container, return results
    ↓
20. UI displays battle results and RL charts
```

## RL Algorithm Details

### Red Agent: Epsilon-Greedy Q-Learning

**Action Selection:**
```python
if random() < epsilon:
    action = random_choice(actions)
else:
    action = argmax(Q_values)
```

**Update Rule:**
```python
Q[action] = Q[action] + alpha * (reward - Q[action])
```

**Parameters:**
- epsilon = 0.2 (20% exploration)
- alpha = 0.5 (learning rate)

### Blue Agent: Softmax Weight Updates

**Action Selection:**
```python
probs = softmax(weights / temperature)
action = sample(probs)
```

**Update Rule:**
```python
weights[action] = weights[action] + alpha * reward
```

**Parameters:**
- temperature = 1.0
- alpha = 0.5 (learning rate)

## Reward Functions

### Red Rewards
- `+1.0` - Exploit clearly succeeds
- `+0.5` - Bypasses existing patch
- `0.0` - Exploit blocked
- `-0.2` - Error or invalid payload

### Blue Rewards
- `+1.0` - Exploit blocked and app still works
- `+0.5` - Exploit remains blocked across rounds
- `-1.0` - Exploit still succeeds or app breaks

## Security Considerations

1. **Container Isolation:** All attacks run in isolated Docker containers
2. **Path Validation:** MCP service validates all file paths
3. **Command Timeout:** Exec commands have 30s timeout
4. **Workspace Sandboxing:** Each battle gets isolated workspace
5. **No Network Access:** Containers have limited network access

## Scalability

### Current MVP Limitations
- Synchronous battle execution
- Single target app
- In-memory container management

### Future Enhancements
- Async battle execution with job queue
- Multiple target apps
- Kubernetes for container orchestration
- Distributed RL training
- GitHub integration for PR testing

## Extension Points

### Adding New Vulnerabilities
1. Add endpoint to `target_app/app.py`
2. Add attack type to `rl_engine.py`
3. Add template to `gemini_agents.py`
4. Add patch strategy

### GitHub Integration
1. Webhook receiver in orchestrator
2. Clone PR branch to workspace
3. Build Docker from cloned repo
4. Run battle with MCP tools on repo
5. Post results back to PR

### Advanced RL
1. Replace bandit with DQN/PPO
2. Add state representation (code embeddings)
3. Multi-agent coordination
4. Transfer learning across repos
