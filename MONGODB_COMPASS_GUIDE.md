# MongoDB Compass Connection Guide

## Connection Details

**Connection String:** `mongodb://localhost:27017`

**Database Name:** `zeroday_dojo`

## Collections

### 1. battles
Stores battle metadata and status.

**Fields:**
- `_id` (string): Battle UUID
- `status` (string): "running" or "complete"
- `current_round` (int): Current round number
- `total_rounds` (int): Total rounds in battle

### 2. battle_rounds
Stores detailed round-by-round results with context for next rounds.

**Fields:**
- `_id` (ObjectId): MongoDB auto-generated ID
- `battle_id` (string): Reference to battle
- `round` (int): Round number
- `red_action` (string): Attack type used (SQLI_LOGIN, XSS_PROFILE, etc.)
- `blue_action` (string): Defense strategy (PARAM_SQL, ESCAPE_HTML, etc.)
- `red_reward` (float): Attack success score (-1.0 to 1.0)
- `blue_reward` (float): Defense success score (-1.0 to 1.0)
- `attack_command` (string): Actual curl command executed
- `attack_result` (object): stdout, stderr, exit_code
- `patch_summary` (string): Description of applied patch
- `timestamp` (string): ISO timestamp

### 3. rl_policies
Stores reinforcement learning state for Red and Blue agents.

**Fields:**
- `_id` (string): "red_policy" or "blue_policy"
- `q_values` (object): Action-value mappings
- `action_counts` (object): Number of times each action taken
- `epsilon` (float): Exploration rate (Red agent)
- `temperature` (float): Softmax temperature (Blue agent)

## How to View Data in Compass

1. Open MongoDB Compass
2. Connect using: `mongodb://localhost:27017`
3. In the left sidebar, click on **`zeroday_dojo`** database
4. Click on any collection to view documents
5. Use the filter bar to query specific battles:
   ```json
   {"battle_id": "2db2afe4-b98a-448f-95bb-905e9dcc1c85"}
   ```

## Round Memory Context System

Each round fetches previous rounds from the same battle:

```javascript
// Query used to get context for round 3
db.battle_rounds.find({
  "battle_id": "some-uuid",
  "round": {"$lt": 3}
}).sort({"round": 1})
```

This context is passed to both Red and Blue agents so they can:
- Learn from previous successful/failed attacks
- Avoid repeating ineffective strategies
- Build on previous patches
- Adapt tactics based on opponent behavior

## Verify Data

Run this command to check your data:
```bash
./verify_mongodb.sh
```

Or manually:
```bash
docker exec dojo-mongodb mongosh zeroday_dojo --eval "db.battle_rounds.find().pretty()"
```
