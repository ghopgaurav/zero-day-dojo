# 🎮 Dashboard Access Guide

## Available Dashboards

### 1. Zero-Day Dojo Battle Dashboard (Main)
**URL:** http://localhost:8501

**Features:**
- Start AI-powered Red vs Blue battles
- Select number of rounds (1-10)
- Real-time battle results
- Round-by-round attack/defense analysis
- RL learning visualization (Q-values, weights)
- Gemini AI-generated attacks and patches
- MongoDB Atlas data persistence

**How to Use:**
1. Open http://localhost:8501 in your browser
2. In the sidebar, select number of rounds
3. Click "🚀 Start Battle"
4. Wait for battle to complete (shows spinner)
5. View detailed round-by-round results
6. See RL learning state at the bottom

### 2. Shadow Engineer Security Analysis
**URL:** http://localhost:8502

**Features:**
- Static security analysis of Shadow Engineer app
- 6 vulnerabilities discovered
- AI-generated patches for each vulnerability
- Detailed vulnerability descriptions
- Severity ratings

### 3. API Documentation
**URL:** http://localhost:8000/docs

**Features:**
- Interactive API documentation
- Test API endpoints directly
- View request/response schemas
- Try out attacks manually

## Battle Dashboard Features

### Before Starting Battle:
- Welcome screen with instructions
- Attack type descriptions
- How the system works
- Links to other dashboards

### During Battle:
- Loading spinner with progress message
- "Running X rounds... This may take a minute..."

### After Battle Completes:
- Success message with battle ID
- Balloons animation 🎉
- Automatic data refresh
- Round-by-round timeline

### Round Display:
Each round shows:
- **Round number** and **outcome** (Red Won/Blue Won/Draw)
- **Red Team section:**
  - Attack type
  - Reward score with success/failed indicator
  - Attack command (curl)
  - Attack output
  - Exit code if failed
- **Blue Team section:**
  - Defense strategy
  - Reward score with effective/ineffective indicator
  - Patch summary
  - Or "no patch needed" if attack failed
- **Timestamp** of the round

### RL Learning Visualization:
- **Red Agent Q-Values:** Bar chart showing attack preferences
- **Blue Agent Weights:** Bar chart showing defense preferences

### Sidebar Controls:
- **Start Battle:** Initiates new battle
- **Refresh Data:** Reloads current battle data
- **New Battle:** Clears current battle and starts fresh
- **Links:** Quick access to other dashboards

## Testing the Dashboard

### Quick Test:
```bash
# 1. Open dashboard
open http://localhost:8501

# 2. Start a 2-round battle
# - Set rounds to 2
# - Click "Start Battle"
# - Wait ~30 seconds

# 3. View results
# - See round timeline
# - Check RL learning charts
# - Click "New Battle" to try again
```

### What You'll See:

**Round 1 Example:**
```
Round 1 - 🔴 Red Team Won

🔴 Red Team Attack
Attack Type: SQLI_LOGIN
Reward: 1.00 ↑ Success

Attack Command:
curl -X POST -d "username=' OR 1=1 -- -&password=anypassword" http://target:5000/login

Attack Output:
{"message":"Login successful","status":"success"}

🔵 Blue Team Defense
Defense Strategy: PARAM_SQL
Reward: 0.50 ↑ Effective

Patch Applied:
Replaced string-formatted SQL with parameterized query using prepared statements
```

## Data Flow

1. **User clicks "Start Battle"**
   ↓
2. **UI sends POST to /api/start_battle**
   ↓
3. **Orchestrator runs all rounds**
   - Fetches context from MongoDB
   - Red Agent generates attack (Gemini API)
   - Executes attack in Docker container
   - Blue Agent generates patch (Gemini API)
   - Saves round to MongoDB Atlas
   ↓
4. **Battle completes, returns battle_id**
   ↓
5. **UI fetches battle data**
   - GET /api/battle_status
   - GET /api/round_log
   - GET /api/rl_state
   ↓
6. **UI displays results**
   - Round timeline
   - RL charts
   - Success indicators

## Troubleshooting

### Dashboard not loading?
```bash
# Check if UI container is running
docker ps | grep dojo-ui

# Check UI logs
docker logs dojo-ui

# Restart UI
docker-compose restart ui
```

### "Connection error" message?
```bash
# Check if orchestrator is running
docker ps | grep dojo-orchestrator

# Check orchestrator logs
docker logs dojo-orchestrator

# Restart orchestrator
docker-compose restart orchestrator
```

### Battle times out?
- Try fewer rounds (1-3 instead of 10)
- Check orchestrator logs for errors
- Verify Gemini API key is set

### No round data showing?
- Click "Refresh Data" button
- Check MongoDB Atlas connection
- Verify battle completed successfully

## System Status Check

```bash
# Check all services
docker-compose ps

# Should show:
# ✔ dojo-mongodb       Running
# ✔ dojo-mcp           Running
# ✔ dojo-orchestrator  Running
# ✔ dojo-ui            Running
# ✔ dojo-security-ui   Running

# Test API
curl http://localhost:8000/health

# Test UI
curl -I http://localhost:8501
```

## Next Steps

1. ✅ Open http://localhost:8501
2. ✅ Start a 3-round battle
3. ✅ Watch the AI agents battle
4. ✅ View RL learning in action
5. ✅ Check MongoDB Atlas for persisted data
6. ✅ Try different numbers of rounds
7. ✅ Compare Q-values across battles

Enjoy watching the AI security battle! 🥋
