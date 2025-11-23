# 🎯 Streamlit Dashboard Testing Guide

## ✅ System Status: FULLY OPERATIONAL

The complete round-level RL system with working defenses is now ready for testing!

## 🌐 Access the Dashboards

### 1. Battle Arena Dashboard (Main Dashboard)
**URL:** http://localhost:8501

**What You'll See:**
- "Start New Battle" button
- Battle configuration (number of rounds)
- Real-time battle execution
- RL Policy State (Q-values and weights)
- Battle log with round-by-round results
- Defense success indicators

### 2. Security Analysis Dashboard
**URL:** http://localhost:8502

**What You'll See:**
- Shadow Engineer vulnerability database
- 50 real vulnerabilities (SE-001 through SE-050)
- Security analysis results
- Attack descriptions and severity levels

## 🧪 Testing the Working System

### Step 1: Open Battle Arena Dashboard
```
Open in browser: http://localhost:8501
```

### Step 2: Start a Battle
1. Click "Start New Battle" button
2. Set rounds to **5** (recommended for seeing multiple defenses)
3. Click "Start Battle"

### Step 3: Watch the Magic Happen! ✨

You should see the **EXACT FLOW** working:

**Round 1 Example:**
```
🔴 RED TEAM ATTACK
- Red picks: SE-027 (via epsilon-greedy)
- Gemini generates exploit
- Attack executes → SUCCESS
- Red reward: +1
- Q-values updated in MongoDB

🛡️ BLUE TEAM DEFENSE
Step 1: Blue picks ADD_AUTH_MIDDLEWARE (via softmax)
Step 2: Fetch app.py via MCP (2130 bytes)
Step 3-4: Send to Gemini Blue
  - Attack type: SE-027
  - Strategy: ADD_AUTH_MIDDLEWARE
  - File content + context
Step 5: Apply patch via MCP writeFile ✅
Step 6: Replay attack
  - Before: 1.00 → After: -0.20
Step 7: ✅ SUCCESS! Attack blocked!
Step 8: Blue reward: +1
  - Weights updated in MongoDB
```

**Round 2:**
```
🔴 RED TEAM ATTACK
- Same attack attempted
- Attack FAILS (patch still active)
- Red reward: 0.00
- Q-value DECREASES (learning!)
```

## 🎉 What Success Looks Like

### ✅ Successful Defense Indicators

1. **Blue Reward = 1.0**
   - Shows as green/success in dashboard
   - Message: "✅ VERIFIED: Attack blocked on replay!"

2. **Attack Blocked on Retest**
   - Before patch: reward = 1.0
   - After patch: reward = -0.2 or 0.0

3. **RL Learning**
   - Blue weights INCREASE for successful strategies
   - Red Q-values DECREASE for blocked attacks

4. **Round Summary Shows:**
   - "✅ DEFENSE SUCCESSFUL - Attack blocked!"

### 📊 Expected Results

**Defense Success Rate:** 30-50% (improving over time)
- Early rounds: Blue is learning
- Later rounds: Blue gets better at defending
- Some attacks will succeed (this is normal!)

**RL Learning Visible:**
- Q-values change after each round
- Weights increase for successful defenses
- Policies persist in MongoDB

## 🔍 What to Look For

### In the Dashboard:

1. **Battle Log Section**
   - Round-by-round details
   - Attack commands
   - Patch summaries
   - Reward values

2. **RL Policy State**
   - Red Q-values (should change each round)
   - Blue weights (should increase for successful strategies)

3. **Defense Success Messages**
   - Look for "✅ VERIFIED" in patch summaries
   - Green indicators for successful defenses

### Successful Round Example:
```
Round 1: SE-027
  Red Reward: 1.0 ✅
  Blue Action: ADD_AUTH_MIDDLEWARE
  Blue Reward: 1.0 ✅
  Patch: "Fixed missing authentication... ✅ VERIFIED"
  Result: ✅ DEFENSE SUCCESSFUL
```

### Failed Defense Example:
```
Round 2: SE-005
  Red Reward: 1.0 ✅
  Blue Action: ESCAPE_HTML
  Blue Reward: 0.0 ❌
  Patch: "Added HTML escaping... ❌ FAILED"
  Result: ❌ DEFENSE FAILED
```

## 🐛 Troubleshooting

### Dashboard Not Loading
```bash
# Check if containers are running
docker ps | grep dojo

# Restart dashboards
docker-compose restart ui security_ui

# Check logs
docker logs dojo-ui
docker logs dojo-security-ui
```

### No Battles Showing
```bash
# Check orchestrator
curl http://localhost:8000/health

# Restart orchestrator
docker restart dojo-orchestrator
```

### All Defenses Failing
- This is normal for early battles (Blue is learning)
- Run multiple battles to see improvement
- Check Gemini API quota (should be fresh with new key)

## 📈 Advanced Testing

### Test Multiple Battles
Run 3 battles in sequence to see RL learning:

```bash
# Battle 1
curl -X POST http://localhost:8000/api/start_battle \
  -H "Content-Type: application/json" \
  -d '{"rounds": 5}'

# Wait 2 seconds
sleep 2

# Battle 2
curl -X POST http://localhost:8000/api/start_battle \
  -H "Content-Type: application/json" \
  -d '{"rounds": 5}'

# Wait 2 seconds
sleep 2

# Battle 3
curl -X POST http://localhost:8000/api/start_battle \
  -H "Content-Type: application/json" \
  -d '{"rounds": 5}'
```

Then refresh the dashboard to see all battles and compare defense success rates!

### Check RL Learning
```bash
# View current policies
curl http://localhost:8000/api/rl_state | python3 -m json.tool

# View all battles
curl http://localhost:8000/api/battles | python3 -m json.tool
```

## 🎯 Key Features to Test

- [ ] Battle starts successfully
- [ ] Attacks execute and show results
- [ ] Blue team responds to successful attacks
- [ ] Patches are applied via MCP
- [ ] Attacks are replayed to verify patches
- [ ] At least one defense succeeds (blue_reward = 1.0)
- [ ] RL policies update after each round
- [ ] Q-values and weights change over time
- [ ] Battle log shows detailed round information
- [ ] Defense success messages appear

## 🎊 Success Criteria

Your system is working perfectly if you see:

1. ✅ At least 1 successful defense per 5-round battle
2. ✅ Blue rewards of 1.0 for successful defenses
3. ✅ "✅ VERIFIED: Attack blocked on replay!" messages
4. ✅ RL policies updating after each round
5. ✅ Q-values decreasing for blocked attacks
6. ✅ Weights increasing for successful strategies

## 🚀 You're Ready!

The system is fully operational with:
- ✅ Round-level RL learning
- ✅ MCP-based file operations
- ✅ Gemini-powered attack/defense generation
- ✅ Working patch application
- ✅ Attack replay verification
- ✅ MongoDB persistence
- ✅ Real-time dashboards

**Open http://localhost:8501 and start testing!** 🎉
