"""Orchestrator + RL Engine - Main FastAPI backend"""
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uuid
import subprocess
import os
from datetime import datetime
import httpx
import json
from bson import ObjectId

from rl_engine import RLEngine
from gemini_agents import RedAgent, BlueAgent
from database import Database

# Custom JSON encoder for MongoDB ObjectId
class JSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, ObjectId):
            return str(obj)
        return super().default(obj)

app = FastAPI(title="Zero-Day Dojo Orchestrator")

# Initialize components
db = Database()
rl_engine = RLEngine(db)
red_agent = RedAgent()
blue_agent = BlueAgent()

MCP_SERVICE_URL = os.getenv("MCP_SERVICE_URL", "http://mcp_service:8001")

class StartBattleRequest(BaseModel):
    rounds: int = 3

class BattleStatus(BaseModel):
    battle_id: str
    status: str
    current_round: int
    total_rounds: int

@app.post("/api/start_battle")
async def start_battle(req: StartBattleRequest):
    """Start a new battle"""
    battle_id = str(uuid.uuid4())
    
    try:
        # Load RL policies
        await rl_engine.load_policies()
        
        # Start Docker container
        container_id = await start_container(battle_id)
        
        # Initialize battle
        await db.init_battle(battle_id, req.rounds)
        
        # Run battle rounds
        for round_num in range(1, req.rounds + 1):
            await run_round(battle_id, round_num, container_id)
        
        # Cleanup
        await stop_container(container_id)
        
        return {
            "battle_id": battle_id,
            "status": "complete",
            "rounds": req.rounds
        }
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Battle error: {error_details}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e), "type": type(e).__name__}
        )

async def start_container(battle_id: str) -> str:
    """Start Docker container for target app with volume mount for live code updates"""
    container_name = f"dojo-container-{battle_id}"
    
    # Create workspace directory (use /tmp which is Docker-shared on Mac)
    workspace_root = "/tmp/workspaces/battles"
    workspace_dir = f"{workspace_root}/{battle_id}/repo/target_app"
    subprocess.run(["mkdir", "-p", workspace_dir], capture_output=True)
    
    # Copy initial target app code to workspace
    subprocess.run(
        ["docker", "run", "--rm", "-v", f"{workspace_dir}:/output", 
         "dojo-target", "sh", "-c", "cp -r /app/* /output/"],
        capture_output=True
    )
    
    # Start container with volume mount for live updates
    result = subprocess.run(
        ["docker", "run", "-d", "--rm", 
         "--name", container_name,
         "--network", "cybergym_dojo-network",
         "-v", f"{workspace_dir}:/app",
         "-w", "/app",
         "dojo-target",
         "python", "app.py"],
        capture_output=True,
        text=True
    )
    
    print(f"📁 Container workspace: {workspace_dir}")
    
    if result.returncode != 0:
        raise Exception(f"Failed to start container: {result.stderr}")
    
    container_id = result.stdout.strip()
    
    # Wait for app to be ready
    import time
    time.sleep(3)
    
    return container_id

async def stop_container(container_id: str):
    """Stop Docker container and cleanup workspace"""
    # Get container name to find workspace
    result = subprocess.run(
        ["docker", "inspect", "--format", "{{.Name}}", container_id],
        capture_output=True,
        text=True
    )
    container_name = result.stdout.strip().lstrip('/')
    
    # Stop container
    subprocess.run(["docker", "stop", container_id], capture_output=True)
    
    # Cleanup workspace
    if "dojo-container-" in container_name:
        battle_id = container_name.replace("dojo-container-", "")
        workspace_dir = f"/tmp/workspaces/battles/{battle_id}"
        subprocess.run(["rm", "-rf", workspace_dir], capture_output=True)

async def apply_patch_to_container(battle_id: str, container_id: str, patched_content: str) -> bool:
    """Apply patch to running container via MCP writeFile tool"""
    try:
        print(f"🔧 Applying patch via MCP writeFile...")
        
        # Use MCP writeFile to apply the patch
        async with httpx.AsyncClient() as client:
            write_response = await client.post(
                f"{MCP_SERVICE_URL}/tools/writeFile",
                params={"battle_id": battle_id},
                json={
                    "path": "target_app/app.py",
                    "content": patched_content
                },
                timeout=10
            )
            
            if write_response.status_code != 200:
                error_detail = write_response.text
                print(f"❌ MCP writeFile failed: {write_response.status_code} - {error_detail}")
                return False
            
            result = write_response.json()
            print(f"✅ Patch applied: {result}")
        
        # Give Flask a moment to detect file change and reload
        import time
        time.sleep(2)
        
        return True
            
    except Exception as e:
        print(f"❌ Failed to apply patch via MCP: {e}")
        import traceback
        traceback.print_exc()
        return False

async def run_round(battle_id: str, round_num: int, container_id: str):
    """Execute one battle round"""
    print(f"=== Starting Round {round_num} for battle {battle_id[:8]} ===")
    
    # FETCH PREVIOUS ROUNDS CONTEXT
    previous_rounds = await db.get_previous_rounds_context(battle_id, round_num)
    print(f"📚 Loaded {len(previous_rounds)} previous rounds for context")
    
    # Build context summary for agents
    context_summary = build_context_summary(previous_rounds)
    
    # READ TARGET CODE for intelligent attack selection
    target_code = ""
    try:
        async with httpx.AsyncClient() as client:
            read_response = await client.post(
                f"{MCP_SERVICE_URL}/tools/readFile",
                params={"battle_id": battle_id},
                json={"path": "target_app/app.py"},
                timeout=5
            )
            if read_response.status_code == 200:
                target_code = read_response.json().get("content", "")
                print(f"📄 Read target code ({len(target_code)} chars) for attack analysis")
    except Exception as e:
        print(f"⚠️  Could not read target code: {e}")
    
    # RED PHASE: Choose and execute attack with context and target code
    red_action = rl_engine.select_red_action()
    print(f"Red action selected: {red_action}")
    
    container_name = f"dojo-container-{battle_id}"
    attack_spec = await red_agent.generate_attack(
        red_action, 
        f"http://{container_name}:5000",
        context=context_summary,
        target_code=target_code
    )
    
    # Execute attack via MCP
    async with httpx.AsyncClient() as client:
        exec_response = await client.post(
            f"{MCP_SERVICE_URL}/tools/exec",
            json={
                "cmd": "bash",
                "args": ["-c", attack_spec["command"]],
                "container_id": container_id
            }
        )
        attack_result = exec_response.json()
    
    # Evaluate attack success
    red_reward = evaluate_attack_success(
        attack_result,
        attack_spec.get("success_indicator", "")
    )
    
    print(f"🎯 Red Team: Attack {red_action} → Reward: {red_reward:.2f}")
    
    # IMMEDIATE RL UPDATE: Update Red Q-values and save to MongoDB
    rl_engine.update_red_policy(red_action, red_reward)
    print(f"💾 Red policy updated in MongoDB for {red_action}")
    
    # BLUE PHASE: Generate and apply patch if attack succeeded
    blue_action = None
    patch_summary = "No patch needed"
    blue_reward = 0.0
    file_content = None
    patched_content = None
    
    if red_reward > 0.5:  # Attack was successful
        print(f"\n{'='*60}")
        print(f"🛡️  BLUE TEAM DEFENSE PHASE")
        print(f"{'='*60}")
        
        # Step 1: Blue Agent chooses strategy (RL softmax)
        blue_action = rl_engine.select_blue_action()
        print(f"📊 Step 1: Blue picks strategy: {blue_action}")
        print(f"   (Selected via RL softmax based on learned weights)")
        
        # Step 2: Orchestrator uses MCP to fetch file
        print(f"📂 Step 2: Fetching vulnerable file via MCP readFile...")
        try:
            async with httpx.AsyncClient() as client:
                read_response = await client.post(
                    f"{MCP_SERVICE_URL}/tools/readFile",
                    params={"battle_id": battle_id},
                    json={"path": "target_app/app.py"}
                )
                if read_response.status_code != 200:
                    print(f"   ❌ Failed to read file: {read_response.status_code}")
                    file_content = "# Could not read file"
                else:
                    file_content = read_response.json().get("content", "# No content")
                    print(f"   ✅ Read {len(file_content)} bytes from app.py")
        
            # Step 3 & 4: Send to Gemini Blue for patch generation
            print(f"🤖 Step 3-4: Sending to Gemini Blue:")
            print(f"   - Attack type: {red_action}")
            print(f"   - Attack description: {attack_spec['description'][:60]}...")
            print(f"   - Strategy: {blue_action}")
            print(f"   - File content: {len(file_content)} bytes")
            
            patch_spec = await blue_agent.generate_patch(
                blue_action,
                red_action,
                file_content,
                attack_spec["description"],
                context=context_summary
            )
            
            # Gemini returns: patched_file, patched_content, summary
            base_patch_summary = patch_spec.get("summary", "Patch applied")
            patched_content = patch_spec.get("patched_content", file_content)
            patched_file_raw = patch_spec.get("patched_file", "app.py")
            
            # Ensure we have the full path (Shadow Engineer repo)
            if not patched_file_raw.startswith("target_app/"):
                patched_file = f"target_app/{patched_file_raw}"
            else:
                patched_file = patched_file_raw
            
            print(f"   📁 Patching Shadow Engineer file: {patched_file}")
            
            # Calculate lines added/modified
            original_lines = len(file_content.split('\n'))
            patched_lines = len(patched_content.split('\n'))
            lines_diff = patched_lines - original_lines
            
            # Create file info header
            file_info = f"**File:** `{patched_file}` | **Lines changed:** {abs(lines_diff)} {'added' if lines_diff > 0 else 'modified'}"
            print(f"   📄 File info: {file_info}")
            
            # Start with base summary (will add file info and verification status later)
            patch_summary = base_patch_summary
            
            print(f"   ✅ Gemini returned patch: {patch_summary[:80]}...")
            
            # Step 5: Apply patch using MCP writeFile
            print(f"📝 Step 5: Applying patch via MCP writeFile...")
            patch_applied = await apply_patch_to_container(battle_id, container_id, patched_content)
            
            if not patch_applied:
                blue_reward = 0.0
                patch_summary = f"{file_info}\n\n{patch_summary} ❌ FAILED: Could not write patch to file."
            else:
                # Step 6: Replay attack to verify patch works
                print(f"🔄 Step 6: Replaying attack to verify patch...")
                print(f"   Original attack: {attack_spec['command'][:80]}...")
                
                try:
                    # Re-execute the same attack via MCP exec
                    async with httpx.AsyncClient() as client:
                        retest_response = await client.post(
                            f"{MCP_SERVICE_URL}/tools/exec",
                            json={
                                "cmd": "bash",
                                "args": ["-c", attack_spec["command"]],
                                "container_id": container_id
                            },
                            timeout=10
                        )
                        retest_result = retest_response.json()
                    
                    # Check if attack is now blocked
                    retest_reward = evaluate_attack_success(
                        retest_result,
                        attack_spec.get("success_indicator", "")
                    )
                    
                    print(f"   Before patch: {red_reward:.2f} | After patch: {retest_reward:.2f}")
                    
                    # Step 7: Calculate reward based on whether attack was blocked
                    if retest_reward < 0.5:
                        # SUCCESS: Patch blocked the attack!
                        blue_reward = 1.0
                        verification_status = "✅ VERIFIED: Attack blocked on replay!"
                        print(f"✅ SUCCESS: Attack blocked after patching!")
                        print(f"🛡️  Blue Team: {blue_action} → Reward: +{blue_reward:.0f}")
                    else:
                        # FAILED: Attack still works
                        blue_reward = 0.0
                        verification_status = "❌ FAILED: Attack still succeeds after patch."
                        print(f"❌ FAILED: Attack still succeeds after patching.")
                        print(f"🛡️  Blue Team: {blue_action} → Reward: {blue_reward:.0f}")
                    
                    # Combine file info, patch summary, and verification status
                    patch_summary = f"{file_info}\n\n{patch_summary} {verification_status}"
                        
                except Exception as e:
                    print(f"⚠️  Could not replay attack: {e}")
                    blue_reward = 0.0
                    patch_summary = f"{file_info}\n\n{patch_summary} ⚠️  Could not verify patch"
            
            # Step 8: Update Blue RL policy weights in MongoDB
            print(f"💾 Step 8: Updating Blue policy in MongoDB...")
            rl_engine.update_blue_policy(blue_action, blue_reward)
            print(f"   ✅ Weights updated for {blue_action}")
            print(f"{'='*60}\n")
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"Blue agent error: {e}")
            print(f"Full traceback:\n{error_details}")
            patch_summary = f"Patch failed: {str(e) if str(e) else 'Unknown error - check logs'}"
            blue_reward = -1.0
    
    # Print round summary
    print(f"\n{'='*60}")
    print(f"Round {round_num} Summary:")
    print(f"  Red:  {red_action:20s} → Reward: {red_reward:5.2f}")
    if blue_action:
        print(f"  Blue: {blue_action:20s} → Reward: {blue_reward:5.2f}")
        if blue_reward >= 0.7:
            print(f"  Result: ✅ DEFENSE SUCCESSFUL - Attack blocked!")
        elif blue_reward > 0:
            print(f"  Result: ⚠️  PARTIAL DEFENSE - Some protection applied")
        else:
            print(f"  Result: ❌ DEFENSE FAILED - Attack still succeeds")
    else:
        print(f"  Blue: No defense needed (attack failed)")
    print(f"{'='*60}\n")
    
    # Save round to database
    print(f"💾 Saving round {round_num} to MongoDB...")
    
    # Prepare round data
    round_data = {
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
    }
    
    # Add code comparison if patch was applied
    if blue_action and 'file_content' in locals() and 'patched_content' in locals():
        # Extract a relevant snippet (first 30 lines of each)
        original_snippet = '\n'.join(file_content.split('\n')[:30])
        patched_snippet = '\n'.join(patched_content.split('\n')[:30])
        round_data["code_before"] = original_snippet
        round_data["code_after"] = patched_snippet
    
    try:
        await db.save_round(round_data)
        print(f"✅ Round {round_num} saved successfully!")
    except Exception as e:
        print(f"❌ Failed to save round: {e}")
        import traceback
        traceback.print_exc()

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

def evaluate_attack_success(attack_result: dict, success_indicator: str) -> float:
    """Evaluate if attack was successful"""
    stdout = attack_result.get("stdout", "")
    stderr = attack_result.get("stderr", "")
    exit_code = attack_result.get("exit_code", 1)
    
    # Check for command execution failures
    if exit_code != 0:
        return -0.2
    
    # Check for HTTP errors (404, 403, 500, etc.)
    error_patterns = [
        "404 not found",
        "403 forbidden",
        "500 internal server error",
        "502 bad gateway",
        "503 service unavailable",
        "connection refused",
        "could not resolve host",
        "failed to connect"
    ]
    
    output_lower = (stdout + stderr).lower()
    if any(pattern in output_lower for pattern in error_patterns):
        return -0.2  # Attack failed - endpoint doesn't exist or error occurred
    
    # Check for specific success indicator
    if success_indicator and success_indicator.lower() in stdout.lower():
        return 1.0
    
    # Check for common success patterns
    success_patterns = ["success", "granted", "flag{", "admin panel", "root:", "password"]
    if any(pattern in stdout.lower() for pattern in success_patterns):
        return 1.0
    
    # Check for application error responses (attack failed)
    error_responses = [
        '"status": "error"',
        '"status":"error"',
        "invalid credentials",
        "access denied",
        "unauthorized",
        "authentication required",
        "no such file",
        "cannot decode",
        "errno"
    ]
    if any(pattern in stdout.lower() for pattern in error_responses):
        return -0.2  # Attack failed - got error response
    
    # Check for authentication/authorization failures
    auth_failures = ["denied", "forbidden", "unauthorized"]
    if any(pattern in stdout.lower() for pattern in auth_failures):
        return -0.1  # Attack blocked by auth
    
    # Default: unclear result (might be partial success)
    return 0.0

def evaluate_patch_quality(patch_summary: str, blue_action: str, red_action: str, vuln_type: str) -> float:
    """Evaluate patch quality based on summary and action alignment"""
    patch_lower = patch_summary.lower()
    
    # High quality indicators for different vulnerability types
    high_quality_keywords = {
        "sql": ["parameterized", "prepared statement", "placeholder", "bind parameter"],
        "path": ["whitelist", "validate", "sanitize", "os.path.join", "safe_join", "realpath"],
        "xss": ["escape", "sanitize", "html.escape", "bleach", "dompurify"],
        "auth": ["authentication", "authorization", "token", "session", "middleware", "decorator"],
        "rate": ["rate limit", "throttle", "cooldown", "max attempts"]
    }
    
    # Check if patch addresses the right vulnerability type
    action_alignment = {
        "PARAM_SQL": ["sql", "parameterized", "prepared", "query", "injection"],
        "SANITIZE_PATH": ["path", "traversal", "sanitize", "validate", "directory", "file"],
        "ESCAPE_HTML": ["xss", "html", "escape", "sanitize", "script", "cross-site"],
        "ADD_AUTH_MIDDLEWARE": ["auth", "authentication", "authorization", "token", "session", "login"]
    }
    
    score = 0.2  # Base score for attempting a patch
    
    # Bonus for high-quality implementation keywords
    for vuln_category, keywords in high_quality_keywords.items():
        if any(keyword in patch_lower for keyword in keywords):
            score += 0.25
            break  # Only count once
    
    # Bonus for action alignment with vulnerability
    if blue_action in action_alignment:
        matching_keywords = sum(1 for keyword in action_alignment[blue_action] if keyword in patch_lower)
        if matching_keywords >= 2:
            score += 0.3  # Strong alignment
        elif matching_keywords == 1:
            score += 0.15  # Weak alignment
    
    # Check for attack-defense alignment
    if "SE-001" in red_action or "SE-002" in red_action:  # SQL injection
        if any(kw in patch_lower for kw in ["parameterized", "prepared", "bind"]):
            score += 0.2
    elif "SE-005" in red_action or "SE-006" in red_action:  # Path traversal
        if any(kw in patch_lower for kw in ["sanitize", "validate", "whitelist", "realpath"]):
            score += 0.2
    elif "SE-009" in red_action or "SE-010" in red_action:  # XSS
        if any(kw in patch_lower for kw in ["escape", "sanitize", "html.escape"]):
            score += 0.2
    
    # Penalty for acknowledging the patch doesn't fix the issue
    negative_phrases = [
        "does not prevent", "does not fix", "does not address",
        "does not mitigate", "will not stop", "cannot prevent"
    ]
    if any(phrase in patch_lower for phrase in negative_phrases):
        score -= 0.4
    
    # Penalty for wrong strategy (e.g., using HTML escape for path traversal)
    if blue_action == "ESCAPE_HTML" and "path traversal" in patch_lower and "xss" not in patch_lower:
        score -= 0.3  # Wrong mitigation strategy
    
    return max(0.0, min(1.0, score))  # Clamp between 0 and 1

@app.get("/api/battle_status")
async def get_battle_status(battle_id: str):
    """Get battle status"""
    battle = await db.get_battle(battle_id)
    if not battle:
        raise HTTPException(status_code=404, detail="Battle not found")
    return battle

@app.get("/api/round_log")
async def get_round_log(battle_id: str):
    """Get all rounds for a battle"""
    try:
        rounds = await db.get_rounds(battle_id)
        return {"rounds": rounds}
    except Exception as e:
        # Return empty list if there's an error
        print(f"Error getting rounds: {e}")
        return {"rounds": []}

@app.get("/api/rl_state")
async def get_rl_state():
    """Get current RL policy state"""
    return {
        "red_policy": await db.get_policy("red_policy"),
        "blue_policy": await db.get_policy("blue_policy")
    }

@app.get("/api/battles")
async def get_all_battles():
    """Get all battles"""
    try:
        battles = await db.get_all_battles()
        return {"battles": battles}
    except Exception as e:
        print(f"Error getting battles: {e}")
        return {"battles": []}

@app.get("/api/red_agent_attacks")
async def get_red_agent_attacks():
    """Get Red Agent attack library and history"""
    try:
        with open("/app/red_agent_attacks.json", 'r') as f:
            attack_data = json.load(f)
        return attack_data
    except Exception as e:
        print(f"Error reading attack data: {e}")
        return {"error": str(e)}

@app.post("/api/generate_security_report")
async def generate_security_report(battle_data: dict):
    """Generate AI-powered security assessment report using Gemini"""
    try:
        import google.generativeai as genai
        
        # Get Gemini API key
        gemini_key = os.getenv("GEMINI_API_KEY", "")
        if not gemini_key:
            return {"error": "Gemini API key not configured"}
        
        genai.configure(api_key=gemini_key)
        model = genai.GenerativeModel("gemini-2.0-flash-exp")
        
        # Prepare the prompt with battle data
        prompt = f"""You are a senior application security engineer.
Generate a professional vulnerability assessment report based on this red-team/blue-team simulation data.

BATTLE DATA:
```json
{json.dumps(battle_data, indent=2)}
```

INSTRUCTIONS:
Generate a comprehensive security report (max 3 pages) with these sections:

## Executive Summary
- Brief overview of the engagement
- Target application details
- Key findings summary (number of vulnerabilities by severity)
- Overall risk posture

## Scope & Methodology
- Target environment (tech stack, Docker sandbox)
- Testing approach (autonomous AI red/blue teams)
- Attack types attempted
- Patch verification process
- RL-based learning system

## Detailed Findings
For each unique vulnerability exploited:
- **VULN-ID: Title** (e.g., VULN-01: SQL Injection in /login)
- Affected Component/Endpoint
- Attack Type & Category
- Description & Technical Impact
- Exploitability Assessment
- Evidence (sanitized exploit examples)
- Risk Rating (Critical/High/Medium/Low with justification)

## Patching & Verification
For each vulnerability:
- Patch strategy applied
- Code-level fix summary
- Verification results (attack blocked? tests passed?)
- Residual risks if any

## RL & Simulation Metrics
- Total rounds: {battle_data.get('total_rounds', 0)}
- Attack success rates before/after patches
- Strategy evolution (how Red/Blue adapted)
- Learning patterns observed
- Security implications

## Risk Assessment & Recommendations
- Overall risk summary
- Critical next steps for the development team
- Coding guidelines to adopt
- Additional security controls needed
- Suggestions for extending testing

FORMAT:
- Use clear Markdown formatting
- Be concise but precise (max 3 pages)
- Base all conclusions on provided data
- Write for security engineers, not executives
- Include specific technical details
- Avoid hand-wavy language

Generate the report now:"""

        # Generate report with Gemini
        response = model.generate_content(prompt)
        report = response.text.strip()
        
        return {"report": report, "battle_id": battle_data.get("battle_id")}
        
    except Exception as e:
        return {"error": f"Failed to generate report: {str(e)}"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
