# Round-Level RL Learning System

## Architecture Overview

Our Zero-Day Dojo implements **round-level reinforcement learning** where both Red and Blue teams learn continuously during each battle, not just at the end.

## Round-Level Learning Flow

### Battle Initialization
```
1. Load Red policy (Q-values, epsilon, alpha) from MongoDB
2. Load Blue policy (weights, temperature, alpha) from MongoDB
3. Start Docker container with mounted workspace
4. Begin round loop
```

### Each Round Execution

#### Phase 1: Red Team Attack
```python
# 1. RL Action Selection (Epsilon-Greedy)
red_action = rl_engine.select_red_action()  # Uses Q-values from MongoDB

# 2. LLM Attack Generation
attack_spec = await red_agent.generate_attack(
    red_action, 
    target_url,
    context=previous_rounds,
    target_code=current_code
)

# 3. Execute in Docker Sandbox
attack_result = await mcp.exec(attack_spec["command"], container_id)

# 4. Compute Reward
red_reward = evaluate_attack_success(attack_result)

# 5. IMMEDIATE RL Update
rl_engine.update_red_policy(red_action, red_reward)
# ↳ Updates Q-values in memory AND saves to MongoDB
```

#### Phase 2: Blue Team Defense (if attack succeeded)
```python
if red_reward > 0.5:  # Attack succeeded
    # 1. RL Strategy Selection (Softmax)
    blue_action = rl_engine.select_blue_action()  # Uses weights from MongoDB
    
    # 2. Read Vulnerable Code via MCP
    file_content = await mcp.readFile("target_app/app.py", battle_id)
    
    # 3. LLM Patch Generation
    patch_spec = await blue_agent.generate_patch(
        blue_action,
        red_action,
        file_content,
        attack_description
    )
    
    # 4. Apply Patch via MCP
    await apply_patch_to_container(battle_id, container_id, patch_spec["patched_content"])
    
    # 5. Verify Defense (Re-run Attack)
    retest_result = await mcp.exec(attack_spec["command"], container_id)
    
    # 6. Compute Reward
    retest_reward = evaluate_attack_success(retest_result)
    blue_reward = 1.0 if retest_reward < 0.5 else 0.0
    
    # 7. IMMEDIATE RL Update
    rl_engine.update_blue_policy(blue_action, blue_reward)
    # ↳ Updates weights in memory AND saves to MongoDB
```

#### Phase 3: Round Logging
```python
# Save complete round data to MongoDB
await db.save_round({
    "battle_id": battle_id,
    "round": round_num,
    "red_action": red_action,
    "blue_action": blue_action,
    "red_reward": red_reward,
    "blue_reward": blue_reward,
    "attack_command": attack_spec["command"],
    "attack_result": attack_result,
    "patch_summary": patch_summary,
    "timestamp": datetime.utcnow().isoformat()
})
```

## Key Implementation Details

### 1. RL Policy Updates (Immediate)

**Red Team (Q-Learning)**
```python
def update_red_policy(self, action: str, reward: float):
    # Initialize if new action
    if action not in self.red_policy["q_values"]:
        self.red_policy["q_values"][action] = 0.0
    
    # Update Q-value
    alpha = self.red_policy["alpha"]
    q_old = self.red_policy["q_values"][action]
    q_new = q_old + alpha * (reward - q_old)
    self.red_policy["q_values"][action] = q_new
    
    # IMMEDIATE save to MongoDB
    asyncio.create_task(self.db.save_policy(self.red_policy))
```

**Blue Team (Softmax Bandit)**
```python
def update_blue_policy(self, action: str, reward: float):
    # Initialize if new action
    if action not in self.blue_policy["weights"]:
        self.blue_policy["weights"][action] = 1.0
    
    # Update weight
    alpha = self.blue_policy["alpha"]
    w_old = self.blue_policy["weights"][action]
    w_new = w_old + alpha * reward
    self.blue_policy["weights"][action] = max(0.1, w_new)
    
    # IMMEDIATE save to MongoDB
    asyncio.create_task(self.db.save_policy(self.blue_policy))
```

### 2. MongoDB Storage Structure

**RL Policies Collection** (`rl_policies`)
```json
{
  "_id": "red_policy",
  "q_values": {
    "SE-001": 0.25,
    "SE-002": 0.0,
    "SE-007": 0.15,
    ...
  },
  "epsilon": 0.2,
  "alpha": 0.5
}

{
  "_id": "blue_policy",
  "weights": {
    "PARAM_SQL": 1.5,
    "SANITIZE_PATH": 1.2,
    "ESCAPE_HTML": 1.8,
    "ADD_AUTH_MIDDLEWARE": 1.0
  },
  "temperature": 1.0,
  "alpha": 0.5
}
```

**Battle Rounds Collection** (`battle_rounds`)
```json
{
  "battle_id": "uuid",
  "round": 1,
  "red_action": "SE-001",
  "blue_action": "PARAM_SQL",
  "red_reward": 1.0,
  "blue_reward": 1.0,
  "attack_command": "curl ...",
  "attack_result": {...},
  "patch_summary": "Applied parameterized queries...",
  "timestamp": "2025-11-23T10:00:00"
}
```

### 3. Code Changes via MCP (Not MongoDB)

**Important**: Code changes happen ONLY in the container's workspace via MCP tools:
- `readFile`: Read vulnerable code
- `writeFile`: Apply patches
- `exec`: Run attacks and tests

MongoDB stores ONLY:
- RL policies (Q-values, weights)
- Battle logs (rounds, results)
- Statistics

### 4. Continuous Learning

**Within a Single Battle:**
```
Round 1: Red attacks → learns → Blue defends → learns
Round 2: Red attacks (using updated Q-values) → learns → Blue defends → learns
Round 3: Red attacks (using updated Q-values) → learns → Blue defends → learns
...
```

**Across Multiple Battles:**
```
Battle 1: Policies updated after each round → saved to MongoDB
Battle 2: Loads updated policies → continues learning
Battle 3: Loads further updated policies → continues learning
...
```

## Current Implementation Status

### ✅ Implemented
1. **Round-level RL updates**: Both teams update policies immediately after each round
2. **MongoDB persistence**: Policies saved to MongoDB after each update
3. **Policy loading**: Policies loaded from MongoDB at battle start
4. **Round logging**: Complete round data saved to `battle_rounds` collection
5. **MCP integration**: Code changes via MCP tools (readFile, writeFile, exec)
6. **Immediate patching**: Blue team applies patches in the same round as attack
7. **Defense verification**: Re-run attacks to verify patches work
8. **Continuous learning**: Q-values and weights evolve throughout the battle

### ⚠️ Partial Implementation
1. **Flask auto-reload**: Patches applied but Flask may not always reload properly
2. **Defense success rate**: Currently low (0%) due to reload issues
3. **Attack endpoint accuracy**: Gemini sometimes generates attacks for non-existent endpoints

### 🔧 Working On
1. **Improving Flask hot-reload**: Ensuring patches take effect immediately
2. **Better attack generation**: Constraining Gemini to use only actual endpoints
3. **Enhanced reward signals**: More nuanced reward calculation

## Example Round Execution

```
=== Round 1 ===
Red: Select SE-001 (SQL Injection) using epsilon-greedy
Red: Generate attack via Gemini → curl -X POST /login -d "username=admin'--"
Red: Execute attack → SUCCESS (red_reward: 1.0)
Red: Update Q(SE-001) = 0.0 + 0.5 * (1.0 - 0.0) = 0.5 → Save to MongoDB

Blue: Select PARAM_SQL using softmax
Blue: Read /app/app.py via MCP
Blue: Generate patch via Gemini → "Use parameterized queries"
Blue: Apply patch to container workspace
Blue: Re-run attack → BLOCKED (blue_reward: 1.0)
Blue: Update W(PARAM_SQL) = 1.0 + 0.5 * 1.0 = 1.5 → Save to MongoDB

Log: Save round to battle_rounds collection

=== Round 2 ===
Red: Select SE-007 (Rate Limiting) using updated Q-values
Red: Generate attack via Gemini → curl loop to /login
Red: Execute attack → SUCCESS (red_reward: 1.0)
Red: Update Q(SE-007) = 0.0 + 0.5 * (1.0 - 0.0) = 0.5 → Save to MongoDB

Blue: Select ADD_AUTH_MIDDLEWARE using updated weights
Blue: Read /app/app.py via MCP
Blue: Generate patch via Gemini → "Add rate limiting decorator"
Blue: Apply patch to container workspace
Blue: Re-run attack → BLOCKED (blue_reward: 1.0)
Blue: Update W(ADD_AUTH_MIDDLEWARE) = 1.0 + 0.5 * 1.0 = 1.5 → Save to MongoDB

Log: Save round to battle_rounds collection

... continues for all rounds ...
```

## Benefits of Round-Level Learning

1. **Immediate Feedback**: Teams learn from each action, not just at the end
2. **Adaptive Behavior**: Strategies evolve during the battle
3. **Realistic Simulation**: Mimics real-world attack/defense cycles
4. **Persistent Memory**: Learning carries across battles via MongoDB
5. **Observable Progress**: Can track Q-values and weights changing in real-time
6. **Scalable**: Each round is independent, can parallelize battles

## Verification

To verify round-level learning is working:

```bash
# Check RL policies are updating
curl http://localhost:8000/api/rl_state

# Check round logs
curl http://localhost:8000/api/round_log?battle_id={BATTLE_ID}

# Run test battle
./test_realtime_defense.sh
```

## Conclusion

Our system implements true round-level RL learning where:
- ✅ Policies are loaded from MongoDB at battle start
- ✅ Red and Blue select actions using RL (epsilon-greedy, softmax)
- ✅ Rewards are computed immediately after each action
- ✅ Policies are updated and saved to MongoDB after each round
- ✅ Code changes happen via MCP in the container workspace
- ✅ Each round is logged to MongoDB
- ✅ Learning is continuous throughout and across battles

The system is operational and learning, with ongoing improvements to defense success rates and attack accuracy.
