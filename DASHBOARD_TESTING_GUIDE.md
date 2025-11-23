# 🎯 Dashboard Testing Guide

## Dashboards are LIVE! 🚀

Both Streamlit dashboards are now running and ready for testing.

## Access the Dashboards

### 1. Battle Arena Dashboard (RL Learning)
**URL:** http://localhost:8501

**Features:**
- Start new battles with configurable rounds
- View real-time RL policy state (Q-values and weights)
- See battle history and round-by-round results
- Monitor Red vs Blue performance
- Track learning progress over time

**What to Test:**
1. Click "Start New Battle" button
2. Set number of rounds (try 3-5 rounds)
3. Watch the battle progress in real-time
4. Check the RL Policy State section to see Q-values updating
5. View the Battle Log to see attack/defense details
6. Look for successful defenses (blue_reward = 1.0)

### 2. Security Analysis Dashboard
**URL:** http://localhost:8502

**Features:**
- Analyze Shadow Engineer codebase vulnerabilities
- View 50 real vulnerabilities from the attack database
- See vulnerability severity and descriptions
- Run security tests on target applications

**What to Test:**
1. Browse the vulnerability database
2. See the 50 Shadow Engineer attacks (SE-001 through SE-050)
3. View attack descriptions and severity levels
4. Check the security analysis results

## Expected Behavior

### Battle Arena Dashboard

**When you start a battle, you should see:**

1. **Battle Progress**
   - Round-by-round execution
   - Red team attacks being selected
   - Blue team defenses being applied
   - Real-time reward updates

2. **RL Policy Updates**
   - Red Q-values changing after each round
   - Blue weights increasing for successful strategies
   - Epsilon-greedy exploration in action

3. **Defense Success**
   - Some rounds: Blue reward = 0.0 (defense failed)
   - Some rounds: Blue reward = 1.0 (defense succeeded!) ✅
   - Patch summaries showing "✅ VERIFIED" for successful defenses

4. **Battle Summary**
   - Total rounds completed
   - Red wins vs Blue wins
   - Attack success rate
   - Defense success rate

### Example Successful Round

```
Round 2:
  Red Action: SE-007 (Missing Rate Limiting)
  Red Reward: 1.0 (attack succeeded)
  
  Blue Action: ADD_AUTH_MIDDLEWARE
  Blue Reward: 1.0 (defense succeeded!) ✅
  
  Patch Summary: "✅ VERIFIED: Patch successfully blocked the attack on retest!"
  
  Result: Attack was blocked after patching!
```

## Testing Checklist

### Battle Arena Dashboard
- [ ] Dashboard loads successfully
- [ ] "Start New Battle" button works
- [ ] Battle executes and completes
- [ ] RL policies update after each round
- [ ] Battle log shows round details
- [ ] At least one defense succeeds (blue_reward = 1.0)
- [ ] Q-values and weights change over time

### Security Analysis Dashboard
- [ ] Dashboard loads successfully
- [ ] Vulnerability list displays
- [ ] 50 Shadow Engineer attacks visible
- [ ] Severity levels shown correctly
- [ ] Attack descriptions readable

## Troubleshooting

### Dashboard won't load
```bash
# Check if containers are running
docker ps | grep dojo

# Restart dashboards
docker-compose restart ui security_ui

# Check logs
docker logs dojo-ui
docker logs dojo-security-ui
```

### Battle not starting
```bash
# Check orchestrator is running
curl http://localhost:8000/health

# Check orchestrator logs
docker logs dojo-orchestrator

# Restart orchestrator
docker restart dojo-orchestrator
```

### No defenses succeeding
- This is normal for early rounds (Blue team is learning)
- Run multiple battles to see improvement
- Check that MCP service is running: `docker ps | grep mcp`
- Verify volume mounts: `ls /tmp/workspaces/battles/`

## Quick Test Commands

### Start a battle via API (to see backend working)
```bash
curl -X POST http://localhost:8000/api/start_battle \
  -H "Content-Type: application/json" \
  -d '{"rounds": 3}'
```

### Check RL state
```bash
curl http://localhost:8000/api/rl_state | python3 -m json.tool
```

### View recent battles
```bash
curl http://localhost:8000/api/battles | python3 -m json.tool
```

## What Success Looks Like

### ✅ System Working Correctly
- Battles complete without errors
- RL policies update after each round
- Some defenses succeed (blue_reward = 1.0)
- Patches are applied via MCP
- Containers restart with patched code
- Attacks are blocked on retest

### 📊 Expected Metrics
- **Red Success Rate:** 60-80% (attacks often succeed)
- **Blue Success Rate:** 20-40% (defenses improving over time)
- **Defense Success Rate:** Increases with more battles
- **RL Learning:** Q-values and weights evolve

## Advanced Testing

### Run Multiple Battles
```bash
# Run 3 battles in sequence
for i in {1..3}; do
  echo "Battle $i"
  curl -X POST http://localhost:8000/api/start_battle \
    -H "Content-Type: application/json" \
    -d '{"rounds": 5}'
  sleep 2
done
```

### Monitor RL Learning
```bash
# Watch Q-values change
watch -n 5 'curl -s http://localhost:8000/api/rl_state | python3 -m json.tool | grep -A 5 q_values'
```

### Check Defense Success Rate
```bash
# Get all battles and calculate success rate
curl -s http://localhost:8000/api/battles | python3 -c "
import sys, json
data = json.load(sys.stdin)
print(f'Total battles: {len(data[\"battles\"])}')
"
```

## Support

If you encounter issues:
1. Check all containers are running: `docker ps`
2. Check orchestrator logs: `docker logs dojo-orchestrator`
3. Check MCP logs: `docker logs dojo-mcp`
4. Verify MongoDB connection: `docker logs dojo-mongodb`
5. Restart all services: `docker-compose restart`

## Enjoy Testing! 🎉

The system is fully operational with:
- ✅ Round-level RL learning
- ✅ MCP-based patching
- ✅ Working defenses
- ✅ Real-time dashboards
- ✅ MongoDB persistence

Have fun watching the AI agents battle it out! 🤖⚔️🤖
