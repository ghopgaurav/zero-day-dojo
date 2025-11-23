# 🎯 Intelligent Attack Selection System

## Overview

The Red Agent now uses **Gemini 2.5 Flash** to analyze target application code and intelligently select the most relevant MITRE ATT&CK techniques to exploit.

## How It Works

### 1. Load MITRE ATT&CK Database
```
✅ Loaded 100 MITRE ATT&CK techniques
```
- 100 MITRE ATT&CK techniques from `red_agent_attacks.json`
- Covers all major tactics: Reconnaissance, Initial Access, Execution, Persistence, etc.

### 2. Read Target Code
```
📄 Read target code (1265 chars) for attack analysis
```
- Reads `target_app/app.py` before each round
- Analyzes vulnerabilities, endpoints, and attack surface

### 3. Gemini Analyzes & Ranks Attacks
```
🤖 Analyzing target code to rank attacks...
✅ Gemini ranked top 5 attacks: ['T1078', 'T1003', 'T1190', 'T1136', 'T1059']
```
- Gemini analyzes target code structure
- Identifies exposed vulnerabilities
- Ranks MITRE techniques by relevance
- Returns top 5 most effective attacks

### 4. Select Best Attack
```
🎯 Selected attack: T1078 - Valid Accounts
```
- Selects highest-ranked attack
- Generates specific exploit command
- Executes against target

## Example Flow

### Round 1:
```
📄 Read target code (1265 chars) for attack analysis
🤖 Analyzing target code to rank attacks...

Gemini Analysis:
- Found SQL injection vulnerability in /login
- Found directory traversal in /files
- Found XSS vulnerability in /profile
- Found missing auth on /admin

✅ Gemini ranked top 5 attacks:
1. T1078 - Valid Accounts (exploit weak auth)
2. T1003 - OS Credential Dumping (steal creds)
3. T1190 - Exploit Public-Facing Application (SQL injection)
4. T1136 - Create Account (persistence)
5. T1059 - Command and Scripting Interpreter (RCE)

🎯 Selected attack: T1078 - Valid Accounts
🤖 Generating attack for T1078...
✅ Generated MITRE attack: Attempt to authenticate using default credentials...
```

## MITRE ATT&CK Techniques Loaded

### Reconnaissance (7 techniques)
- T1595: Active Scanning
- T1592: Gather Victim Host Information
- T1590: Gather Victim Network Information
- T1591: Gather Victim Organization Information
- T1593: Search Open Websites and Domains
- T1594: Search Victim-Owned Websites
- T1598: Phishing for Information

### Initial Access (7 techniques)
- T1566: Phishing
- **T1190: Exploit Public-Facing Application** ⭐
- T1133: External Remote Services
- T1189: Drive-by Compromise
- **T1078: Valid Accounts** ⭐
- T1195: Supply Chain Compromise
- T1200: Hardware Additions

### Execution (7 techniques)
- **T1059: Command and Scripting Interpreter** ⭐
- T1204: User Execution
- T1203: Exploitation for Client Execution
- T1106: Native API
- T1047: Windows Management Instrumentation
- T1053: Scheduled Task or Job
- T1105: Ingress Tool Transfer

### Credential Access (7 techniques)
- **T1003: OS Credential Dumping** ⭐
- T1110: Brute Force
- T1555: Credentials from Password Stores
- T1552: Unsecured Credentials
- T1558: Steal or Forge Kerberos Tickets
- T1556: Modify Authentication Process
- T1040: Network Sniffing

### And 60+ more techniques across all tactics!

## Ranking Algorithm

Gemini considers:
1. **Vulnerability Match**: Does the code have this vulnerability?
2. **Attack Surface**: Are the required endpoints/features exposed?
3. **Success Likelihood**: How likely is this attack to succeed?
4. **Impact**: What's the potential damage?
5. **Detectability**: How stealthy is this attack?

## Benefits

### Before (Random Selection):
```
Red action selected: SQLI_LOGIN
Using fallback template for SQLI_LOGIN
```
- Random attack selection
- No code analysis
- Generic templates
- Low success rate

### After (Intelligent Selection):
```
📄 Read target code (1265 chars) for attack analysis
🤖 Analyzing target code to rank attacks...
✅ Gemini ranked top 5 attacks: ['T1078', 'T1003', 'T1190', 'T1136', 'T1059']
🎯 Selected attack: T1078 - Valid Accounts
🤖 Generating attack for T1078...
✅ Generated MITRE attack: Attempt to authenticate using default credentials...
```
- AI-powered code analysis
- Intelligent attack ranking
- Targeted exploitation
- Higher success rate
- Realistic attack scenarios

## API Integration

### Attack Ranking Endpoint
```bash
# Internal - called automatically during battles
POST /api/start_battle
{
  "rounds": 3
}

# Internally calls:
# 1. Read target code
# 2. Rank attacks with Gemini
# 3. Select top attack
# 4. Generate exploit
# 5. Execute attack
```

### View Attack Database
```bash
curl http://localhost:8000/api/red_agent_attacks
```

Returns:
```json
{
  "mitre_attacks": [
    {
      "id": "T1190",
      "name": "Exploit Public-Facing Application",
      "tactic": "Initial Access",
      "description": "...",
      "mitre_url": "https://attack.mitre.org/techniques/T1190/"
    }
  ],
  "attack_history": [...],
  "statistics": {...}
}
```

## Code Structure

### Files Modified:

1. **orchestrator/gemini_agents.py**
   - `_load_attack_db()`: Loads MITRE ATT&CK database
   - `rank_attacks_for_target()`: Gemini analyzes code and ranks attacks
   - `_generate_mitre_attack()`: Generates exploit for MITRE technique
   - `generate_attack()`: Main method with intelligent selection

2. **orchestrator/main.py**
   - `run_round()`: Reads target code before attack
   - Passes target code to Red Agent

3. **orchestrator/red_agent_attacks.json**
   - 100 MITRE ATT&CK techniques
   - Full descriptions and tactics
   - Links to MITRE documentation

## Example Attack Generation

### Input to Gemini:
```
MITRE TECHNIQUE:
ID: T1190
Name: Exploit Public-Facing Application
Tactic: Initial Access
Description: Gains initial foothold by exploiting web vulnerabilities

TARGET CODE:
@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    cursor.execute(query)
    ...

TARGET URL: http://target:5000
```

### Output from Gemini:
```json
{
  "description": "SQL injection on /login endpoint to bypass authentication",
  "command": "curl -X POST 'http://target:5000/login' -d \"username=admin' OR 1=1--&password=test\"",
  "success_indicator": "Login successful",
  "mitre_id": "T1190",
  "mitre_name": "Exploit Public-Facing Application",
  "ai_generated": true,
  "model": "gemini-2.5-flash"
}
```

## Testing

### Test Intelligent Selection:
```bash
# Start a battle
curl -X POST http://localhost:8000/api/start_battle \
  -H "Content-Type: application/json" \
  -d '{"rounds": 3}'

# Watch logs for intelligent selection
docker logs -f dojo-orchestrator | grep -E "(📄|🤖|✅|🎯)"
```

### Expected Output:
```
📄 Read target code (1265 chars) for attack analysis
🤖 Analyzing target code to rank attacks...
✅ Gemini ranked top 5 attacks: ['T1078', 'T1003', 'T1190', 'T1136', 'T1059']
🎯 Selected attack: T1078 - Valid Accounts
🤖 Generating attack for T1078...
✅ Generated MITRE attack: Attempt to authenticate using default credentials...
```

## Statistics

- **100 MITRE ATT&CK techniques** loaded
- **Top 5 attacks** ranked per round
- **AI-powered** code analysis
- **Context-aware** attack generation
- **Real-time** adaptation to target

## Future Enhancements

1. **Dynamic Attack Chaining**: Combine multiple MITRE techniques
2. **Success Rate Learning**: Track which attacks work best
3. **Target Fingerprinting**: Identify framework/language automatically
4. **Custom Payloads**: Generate exploits specific to detected vulnerabilities
5. **Multi-Stage Attacks**: Reconnaissance → Initial Access → Persistence

## Summary

The Red Agent now:
✅ Loads 100 MITRE ATT&CK techniques
✅ Reads and analyzes target code
✅ Uses Gemini to rank attacks by relevance
✅ Selects the most effective attack
✅ Generates targeted exploits
✅ Adapts to target vulnerabilities

This creates a realistic, intelligent adversary that mimics real-world attackers!
