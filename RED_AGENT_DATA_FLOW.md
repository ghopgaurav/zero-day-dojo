# Red Agent Data Flow & Round Context System

## Overview
The Red Agent receives context from previous rounds stored in MongoDB Atlas, allowing it to learn from past attacks and adapt its strategy.

## Data Flow Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     MongoDB Atlas Cloud                          │
│  Database: zeroday_dojo                                         │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Collection: battle_rounds                                 │  │
│  │ ┌────────────────────────────────────────────────────┐   │  │
│  │ │ Round 1: {                                         │   │  │
│  │ │   battle_id: "abc-123",                           │   │  │
│  │ │   round: 1,                                       │   │  │
│  │ │   red_action: "SQLI_LOGIN",                       │   │  │
│  │ │   red_reward: 1.0,                                │   │  │
│  │ │   attack_command: "curl ...",                     │   │  │
│  │ │   attack_result: {...},                           │   │  │
│  │ │   blue_action: "PARAM_SQL",                       │   │  │
│  │ │   patch_summary: "Added parameterized queries"    │   │  │
│  │ │ }                                                  │   │  │
│  │ └────────────────────────────────────────────────────┘   │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                    [Network Connection]
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│              orchestrator/database.py                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ async def get_previous_rounds_context(                   │  │
│  │     battle_id: str,                                      │  │
│  │     current_round: int                                   │  │
│  │ ) -> list:                                               │  │
│  │     """Fetch all rounds before current_round"""          │  │
│  │     cursor = self.rounds.find({                          │  │
│  │         "battle_id": battle_id,                          │  │
│  │         "round": {"$lt": current_round}                  │  │
│  │     }).sort("round", 1)                                  │  │
│  │     return await cursor.to_list(length=100)              │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                    [Returns list of rounds]
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│              orchestrator/main.py                                │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ async def run_round(battle_id, round_num, container_id): │  │
│  │                                                           │  │
│  │   # STEP 1: Fetch previous rounds from MongoDB          │  │
│  │   previous_rounds = await db.get_previous_rounds_context(│  │
│  │       battle_id, round_num                               │  │
│  │   )                                                       │  │
│  │   print(f"📚 Loaded {len(previous_rounds)} rounds")      │  │
│  │                                                           │  │
│  │   # STEP 2: Build context summary                        │  │
│  │   context_summary = build_context_summary(previous_rounds)│ │
│  │                                                           │  │
│  │   # STEP 3: Pass context to Red Agent                    │  │
│  │   attack_spec = await red_agent.generate_attack(         │  │
│  │       red_action,                                         │  │
│  │       base_url,                                           │  │
│  │       context=context_summary  # ← Context passed here   │  │
│  │   )                                                       │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ def build_context_summary(previous_rounds: list) -> str: │  │
│  │     """Build human-readable summary of past rounds"""     │  │
│  │     summary = [f"Previous rounds: {len(previous_rounds)}"]│ │
│  │     for round_data in previous_rounds:                    │  │
│  │         summary.append(                                   │  │
│  │             f"Round {round_data['round']}: "              │  │
│  │             f"Red used '{round_data['red_action']}' "     │  │
│  │             f"(reward: {round_data['red_reward']}). "     │  │
│  │             f"Blue response: {round_data['blue_action']}" │  │
│  │         )                                                  │  │
│  │     return "\n".join(summary)                             │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                    [Context string passed]
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│           orchestrator/gemini_agents.py                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ class RedAgent:                                           │  │
│  │                                                           │  │
│  │   async def generate_attack(                             │  │
│  │       self,                                               │  │
│  │       attack_type: str,                                   │  │
│  │       base_url: str,                                      │  │
│  │       context: str = ""  # ← Receives context here       │  │
│  │   ) -> dict:                                              │  │
│  │                                                           │  │
│  │       # Context is available for AI decision making      │  │
│  │       prompt = f"""                                       │  │
│  │       You are a Red Team agent.                          │  │
│  │       Attack type: {attack_type}                         │  │
│  │       Target: {base_url}                                 │  │
│  │                                                           │  │
│  │       {context}  # ← Context injected into prompt        │  │
│  │                                                           │  │
│  │       Generate attack specification...                   │  │
│  │       """                                                 │  │
│  │                                                           │  │
│  │       # Returns attack specification                     │  │
│  │       return {                                            │  │
│  │           "description": "...",                           │  │
│  │           "command": "curl ...",                          │  │
│  │           "success_indicator": "..."                      │  │
│  │       }                                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Key Files & Their Roles

### 1. **orchestrator/database.py** (Lines 66-74)
**Purpose:** MongoDB interface for fetching round history

```python
async def get_previous_rounds_context(self, battle_id: str, current_round: int) -> list:
    """Get context from previous rounds for the current battle"""
    cursor = self.rounds.find(
        {"battle_id": battle_id, "round": {"$lt": current_round}},
        {"_id": 0}
    ).sort("round", 1)
    previous_rounds = await cursor.to_list(length=100)
    return previous_rounds
```

**What it does:**
- Queries MongoDB Atlas for all rounds with `round < current_round`
- Returns list of previous round documents
- Each document contains: attack type, reward, command, result, patch info

---

### 2. **orchestrator/main.py** (Lines 107-120)
**Purpose:** Orchestrates battle rounds and passes context to agents

```python
async def run_round(battle_id: str, round_num: int, container_id: str):
    # FETCH PREVIOUS ROUNDS CONTEXT
    previous_rounds = await db.get_previous_rounds_context(battle_id, round_num)
    print(f"📚 Loaded {len(previous_rounds)} previous rounds for context")
    
    # Build context summary for agents
    context_summary = build_context_summary(previous_rounds)
    
    # RED PHASE: Choose and execute attack with context
    red_action = rl_engine.select_red_action()
    
    container_name = f"dojo-container-{battle_id}"
    attack_spec = await red_agent.generate_attack(
        red_action, 
        f"http://{container_name}:5000",
        context=context_summary  # ← Context passed here
    )
```

**What it does:**
- Fetches previous rounds from database
- Builds human-readable context summary
- Passes context to Red Agent's `generate_attack()` method

---

### 3. **orchestrator/main.py** (Lines 180-200)
**Purpose:** Builds context summary from raw round data

```python
def build_context_summary(previous_rounds: list) -> str:
    """Build a summary of previous rounds for agent context"""
    if not previous_rounds:
        return "This is the first round. No previous context available."
    
    summary_parts = [f"Previous rounds context ({len(previous_rounds)} rounds):"]
    
    for round_data in previous_rounds:
        round_num = round_data.get("round", "?")
        red_action = round_data.get("red_action", "unknown")
        red_reward = round_data.get("red_reward", 0)
        blue_action = round_data.get("blue_action", "none")
        patch_summary = round_data.get("patch_summary", "")
        
        summary_parts.append(
            f"\nRound {round_num}: Red used '{red_action}' "
            f"(reward: {red_reward:.2f}). "
            f"Blue response: {blue_action or 'none'}. "
            f"Patch: {patch_summary[:100]}"
        )
    
    return "\n".join(summary_parts)
```

**What it does:**
- Converts raw MongoDB documents into readable text
- Summarizes what attacks were tried and their success
- Shows what defenses Blue Team applied

---

### 4. **orchestrator/gemini_agents.py** (Lines 17-60)
**Purpose:** Red Agent that receives and uses context

```python
class RedAgent:
    async def generate_attack(self, attack_type: str, base_url: str, context: str = "") -> dict:
        """Generate attack specification with context from previous rounds"""
        
        # Context is available here for decision making
        prompt = f"""You are a Red Team security agent.
        
        Attack type: {attack_type}
        Target: {base_url}
        
        {context}  # ← Previous rounds context injected here
        
        Generate attack specification...
        """
        
        # AI can now see what worked/failed in previous rounds
        # and adapt its strategy accordingly
```

**What it does:**
- Receives context string with previous round history
- Can use context to make smarter attack decisions
- Knows what attacks succeeded/failed before

---

## Example Context Flow

### Round 1:
```
📚 Loaded 0 previous rounds for context
Context: "This is the first round. No previous context available."
Red Agent: Tries SQLI_LOGIN (blind attempt)
Result: Success! Reward: 1.0
Saved to MongoDB ✓
```

### Round 2:
```
📚 Loaded 1 previous rounds for context
Context: "Previous rounds context (1 rounds):
Round 1: Red used 'SQLI_LOGIN' (reward: 1.00). 
Blue response: PARAM_SQL. 
Patch: Replaced string-formatted SQL with parameterized query"

Red Agent: Knows SQLI_LOGIN worked but was patched
           Tries different attack: XSS_PROFILE
Result: Success! Reward: 1.0
Saved to MongoDB ✓
```

### Round 3:
```
📚 Loaded 2 previous rounds for context
Context: "Previous rounds context (2 rounds):
Round 1: Red used 'SQLI_LOGIN' (reward: 1.00). Blue: PARAM_SQL
Round 2: Red used 'XSS_PROFILE' (reward: 1.00). Blue: ESCAPE_HTML"

Red Agent: Knows both SQLI and XSS were patched
           Tries AUTH_BYPASS_ADMIN (different vector)
Result: Success! Reward: 1.0
Saved to MongoDB ✓
```

## Data Storage in MongoDB Atlas

**Collection:** `battle_rounds`

**Document Structure:**
```json
{
  "battle_id": "223a64ad-aed8-49fe-8ed3-fc586fb31985",
  "round": 1,
  "red_action": "SQLI_LOGIN",
  "red_reward": 1.0,
  "blue_action": "PARAM_SQL",
  "blue_reward": 0.5,
  "attack_command": "curl -s -X POST 'http://...'",
  "attack_result": {
    "stdout": "{\"message\":\"Login successful\"}",
    "stderr": "",
    "exit_code": 0
  },
  "patch_summary": "Replaced string-formatted SQL with parameterized query",
  "timestamp": "2025-11-23T08:46:26.368747"
}
```

## Summary

**Files Created/Modified:**
1. ✅ `orchestrator/database.py` - Added `get_previous_rounds_context()` method
2. ✅ `orchestrator/main.py` - Added context fetching and `build_context_summary()` function
3. ✅ `orchestrator/gemini_agents.py` - Updated `generate_attack()` to accept context parameter

**Data Flow:**
1. MongoDB Atlas stores all round results
2. `database.py` fetches previous rounds
3. `main.py` builds context summary
4. Red Agent receives context and can adapt strategy
5. New round results saved back to MongoDB

**Result:** Red Agent now has memory of previous rounds and can learn from past attacks!
