# ✅ Zero-Day Dojo Dashboards - Complete Setup

## 🎮 Dashboard 1: AI Battle Arena (Port 8501)
**URL:** http://localhost:8501

### Features:
- ✅ Start AI-powered Red vs Blue battles
- ✅ Select number of rounds (1-10)
- ✅ Real-time battle execution
- ✅ Round-by-round analysis with:
  - Red Team attacks (Gemini-generated)
  - Blue Team defenses (Gemini-generated)
  - Success/failure indicators
  - Attack commands and results
  - Patch summaries
- ✅ RL Learning visualization:
  - Red Agent Q-values
  - Blue Agent weights
  - Learning progress over time
- ✅ MongoDB Atlas integration
- ✅ Round context memory system

### How to Use:
1. Open http://localhost:8501
2. In sidebar, select rounds (2-3 recommended)
3. Click "🚀 Start Battle"
4. Wait for completion (~30-60 seconds)
5. View detailed results automatically

---

## 🔒 Dashboard 2: Security Analysis (Port 8502)
**URL:** http://localhost:8502

### Features:
- ✅ **50 Real Vulnerabilities** from Shadow Engineer codebase
- ✅ **Live Data** from attack database API
- ✅ **Severity Filtering** (Critical, High, Medium, Low)
- ✅ **Detailed Vulnerability Cards** with:
  - Vulnerability ID (SE-001 to SE-050)
  - Severity level and CVSS score
  - Target endpoint
  - CWE mapping
  - Exploit technique
  - Remediation recommendations
- ✅ **AI-Generated Patches** with code examples
- ✅ **RL Learning Progress** charts
- ✅ **Attack Success Rates** visualization

### Tabs:
1. **📊 Overview**
   - Security score
   - Total vulnerabilities count
   - Critical/High severity counts
   - Endpoint analysis
   - Attack success rates

2. **🔴 Vulnerabilities Found**
   - All 50 Shadow Engineer vulnerabilities
   - Filter by severity
   - Expandable cards with full details
   - Exploit examples
   - CWE references

3. **🔵 Patches Applied**
   - AI-generated security patches
   - Code examples in JavaScript/Node.js
   - Effectiveness ratings
   - Apply patch buttons

4. **📈 Learning Progress**
   - Red Team learning curves
   - Blue Team defense effectiveness
   - Q-values and weights over time
   - Success rate trends

### How to Use:
1. Open http://localhost:8502
2. View Overview tab for summary
3. Click "Vulnerabilities Found" tab
4. Filter by severity if needed
5. Expand vulnerability cards for details
6. View patches in "Patches Applied" tab

---

## 📊 Data Flow

### Battle Dashboard (8501):
```
User clicks "Start Battle"
    ↓
POST /api/start_battle
    ↓
Orchestrator runs rounds:
  - Reads Shadow Engineer code
  - Gemini ranks top 5 attacks
  - Selects best attack
  - Executes exploit
  - Generates patch
  - Saves to MongoDB Atlas
    ↓
UI fetches results:
  - GET /api/battle_status
  - GET /api/round_log
  - GET /api/rl_state
    ↓
Display results with charts
```

### Security Dashboard (8502):
```
Dashboard loads
    ↓
GET /api/red_agent_attacks
    ↓
Receives 50 vulnerabilities
    ↓
Displays in organized tabs:
  - Overview metrics
  - Vulnerability cards
  - Patch recommendations
  - Learning charts
```

---

## 🎯 Attack Database Integration

### API Endpoint:
```bash
curl http://localhost:8000/api/red_agent_attacks
```

### Response Format:
```json
[
  {
    "id": "SE-001",
    "name": "Unrestricted File Upload",
    "layer": "Application",
    "severity": "critical",
    "description": "...",
    "target_endpoint": "/api/upload-video",
    "method": "POST",
    "vulnerable_code": "upload.single('audio')",
    "exploit_technique": "...",
    "cwe": "CWE-434"
  },
  ...
]
```

### Security Dashboard Uses:
- Loads all 50 vulnerabilities
- Displays with severity colors
- Shows exploit techniques
- Provides remediation guidance
- Tracks which attacks succeeded

---

## 🚀 Quick Start Guide

### 1. Start All Services:
```bash
docker-compose up -d
```

### 2. Verify Services:
```bash
docker-compose ps

# Should show:
# ✔ dojo-mongodb       Running  27017
# ✔ dojo-mcp           Running  8001
# ✔ dojo-orchestrator  Running  8000
# ✔ dojo-ui            Running  8501
# ✔ dojo-security-ui   Running  8502
```

### 3. Access Dashboards:
- **Battle Arena:** http://localhost:8501
- **Security Analysis:** http://localhost:8502
- **API Docs:** http://localhost:8000/docs

### 4. Run a Test Battle:
```bash
# Via API
curl -X POST http://localhost:8000/api/start_battle \
  -H "Content-Type: application/json" \
  -d '{"rounds": 2}'

# Or via UI at http://localhost:8501
```

---

## 📈 What You'll See

### Battle Dashboard Results:
```
Round 1 - 🔴 Red Team Won

🔴 Red Team Attack
Attack Type: SE-002 - Missing Authentication
Reward: 1.00 ↑ Success

Attack Command:
curl -X POST http://target:5000/api/generate-plan -d '{"role":"admin"}'

Attack Output:
{"success":true,"plan":"..."}

🔵 Blue Team Defense
Defense Strategy: JWT_AUTH_MIDDLEWARE
Reward: 0.95 ↑ Effective

Patch Applied:
Implemented JWT authentication middleware with token validation
```

### Security Dashboard:
- **Overview:** 50 vulnerabilities, 10 critical, 24 high
- **Vulnerabilities:** Expandable cards with full details
- **Patches:** AI-generated code fixes
- **Learning:** Charts showing improvement over time

---

## 🔧 Troubleshooting

### Dashboard Not Loading?
```bash
# Check if container is running
docker ps | grep dojo-ui
docker ps | grep dojo-security-ui

# View logs
docker logs dojo-ui
docker logs dojo-security-ui

# Restart
docker-compose restart ui security_ui
```

### No Data Showing?
```bash
# Check orchestrator
docker logs dojo-orchestrator

# Test API
curl http://localhost:8000/health
curl http://localhost:8000/api/red_agent_attacks

# Restart orchestrator
docker-compose restart orchestrator
```

### Battle Times Out?
- Try fewer rounds (1-2 instead of 10)
- Check Gemini API key is set
- View orchestrator logs for errors

---

## 🎨 Dashboard Features Comparison

| Feature | Battle Dashboard (8501) | Security Dashboard (8502) |
|---------|------------------------|---------------------------|
| **Purpose** | Real-time AI battles | Static security analysis |
| **Data Source** | Live battle execution | Attack database API |
| **Interactivity** | Start battles, view results | View vulnerabilities, patches |
| **Updates** | Real-time during battle | On page load |
| **Focus** | RL learning, AI agents | Vulnerability details |
| **Use Case** | Testing, training | Analysis, reporting |

---

## 📊 Statistics

### Battle Dashboard:
- **Battles Run:** Tracked in MongoDB
- **Rounds Completed:** Per battle
- **Attacks Executed:** All logged
- **Patches Applied:** Tracked per round
- **RL Updates:** Continuous learning

### Security Dashboard:
- **Total Vulnerabilities:** 50
- **Critical:** 10 (20%)
- **High:** 24 (48%)
- **Medium:** 14 (28%)
- **Low:** 2 (4%)
- **Layers Covered:** Application (84%), Presentation (8%), Session (8%), Transport (2%)

---

## 🎯 Next Steps

1. ✅ Open both dashboards side by side
2. ✅ Run a 3-round battle on port 8501
3. ✅ View detailed vulnerabilities on port 8502
4. ✅ Check MongoDB Atlas for persisted data
5. ✅ Compare RL learning across multiple battles
6. ✅ Review AI-generated patches
7. ✅ Export vulnerability reports

---

## 🎉 Summary

Both dashboards are now fully operational with:
- ✅ **Real Shadow Engineer vulnerabilities** (50 attacks)
- ✅ **Gemini AI integration** for intelligent attack selection
- ✅ **MongoDB Atlas persistence** for all battle data
- ✅ **Round context memory** for learning
- ✅ **Interactive visualizations** for RL progress
- ✅ **Detailed vulnerability analysis** with patches
- ✅ **Live data integration** between services

The Zero-Day Dojo is ready for realistic AI-powered security testing! 🥋
