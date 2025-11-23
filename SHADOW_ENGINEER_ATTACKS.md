# 🎯 Shadow Engineer Attack Database

## Overview

Custom attack database with **50 real vulnerabilities** found in the Shadow Engineer codebase. Gemini analyzes the target code and intelligently selects the top 5 most relevant attacks.

## Attack Categories by OSI Layer

### Application Layer (7) - 42 Attacks
Most vulnerabilities exist at the application layer where business logic resides.

**Critical Severity (10):**
- SE-001: Unrestricted File Upload
- SE-002: Missing Authentication on API Endpoints
- SE-004: Command Injection via spawn()
- SE-018: Unprotected AWS Credentials
- SE-027: Insecure Deserialization
- SE-041: SQL Injection (Future Risk)

**High Severity (20):**
- SE-003: Unrestricted CORS Configuration
- SE-005: Path Traversal in Static File Serving
- SE-007: Missing Rate Limiting
- SE-008: Insecure Direct Object Reference (IDOR)
- SE-009: XSS via Unsanitized Transcript Display
- And 15 more...

**Medium/Low Severity (12):**
- SE-006: Sensitive Data Exposure in Error Messages
- SE-010: Unvalidated File Size
- SE-011: Missing Input Validation
- And 9 more...

### Presentation Layer (6) - 4 Attacks
- SE-013: Unencrypted HTTP Communication (High)
- SE-014: Missing Security Headers (Medium)
- SE-030: Missing Subresource Integrity (Low)
- SE-031: DOM-Based XSS (High)
- SE-032: Clickjacking Vulnerability (Medium)

### Session Layer (5) - 4 Attacks
- SE-015: Session Fixation (High)
- SE-016: Missing Session Timeout (Medium)
- SE-017: Predictable Session IDs (High)
- SE-029: Timing Attack on Session Validation (Medium)
- SE-034: Weak Session Cookie Configuration (High)

### Transport Layer (4) - 1 Attack
- SE-033: Insufficient Transport Layer Security (High)

## Attack Database Structure

Each attack includes:
```json
{
  "id": "SE-001",
  "name": "Unrestricted File Upload",
  "layer": "Application",
  "severity": "critical",
  "description": "Detailed vulnerability description",
  "target_endpoint": "/api/upload-video",
  "method": "POST",
  "vulnerable_code": "upload.single('audio')",
  "exploit_technique": "Upload malicious file disguised as audio/video",
  "cwe": "CWE-434"
}
```

## Top 10 Most Critical Vulnerabilities

### 1. SE-002: Missing Authentication (Critical)
**Impact:** Complete system compromise
**Affected:** All API endpoints
**Exploit:** Direct API access without credentials

### 2. SE-001: Unrestricted File Upload (Critical)
**Impact:** Remote code execution
**Affected:** `/api/upload-video`
**Exploit:** Upload malicious executables

### 3. SE-004: Command Injection (Critical)
**Impact:** Server takeover
**Affected:** `/api/process-standup-agent`
**Exploit:** Inject shell commands in transcript

### 4. SE-018: Unprotected AWS Credentials (Critical)
**Impact:** Cloud infrastructure compromise
**Affected:** Environment variables
**Exploit:** Access AWS keys to control cloud resources

### 5. SE-027: Insecure Deserialization (Critical)
**Impact:** Remote code execution
**Affected:** All POST endpoints
**Exploit:** Send malicious JSON payloads

### 6. SE-003: Unrestricted CORS (High)
**Impact:** Data theft via cross-origin requests
**Affected:** All endpoints
**Exploit:** Make requests from malicious sites

### 7. SE-007: Missing Rate Limiting (High)
**Impact:** Denial of service, brute force
**Affected:** All endpoints
**Exploit:** Send unlimited requests

### 8. SE-008: IDOR (High)
**Impact:** Unauthorized data access
**Affected:** `/api/progress`
**Exploit:** Access other users' data

### 9. SE-013: Unencrypted HTTP (High)
**Impact:** Data interception
**Affected:** All communications
**Exploit:** Man-in-the-middle attacks

### 10. SE-015: Session Fixation (High)
**Impact:** Account takeover
**Affected:** `/api/agent-chat`
**Exploit:** Force victim to use attacker's session

## How Gemini Ranks Attacks

### Analysis Process:
1. **Read Target Code** - Fetches Shadow Engineer source code
2. **Identify Patterns** - Looks for vulnerable code patterns
3. **Match Attacks** - Compares code against attack database
4. **Score Relevance** - Ranks attacks by exploitability
5. **Select Top 5** - Returns most relevant attacks

### Ranking Criteria:
- **Code Pattern Match**: Does vulnerable code exist?
- **Endpoint Exposure**: Is the vulnerable endpoint accessible?
- **Exploit Feasibility**: How easy is it to exploit?
- **Impact Severity**: What's the potential damage?
- **Attack Success Rate**: Historical success of this attack type

## Example Gemini Analysis

### Input:
```javascript
// Shadow Engineer server.js
app.post('/api/upload-video', upload.single('audio'), async (req, res) => {
  const audioBuffer = req.file.buffer;
  const userId = req.body.userId || 'new_engineer';
  // No authentication check
  // No file type validation
  // No size limits
});
```

### Gemini Output:
```
🤖 Analyzing target code to rank attacks...
✅ Gemini ranked top 5 attacks:
1. SE-001: Unrestricted File Upload (Critical)
2. SE-002: Missing Authentication (Critical)
3. SE-010: Unvalidated File Size (Medium)
4. SE-022: Missing Content-Type Validation (Medium)
5. SE-009: XSS via Unsanitized Transcript (High)

🎯 Selected attack: SE-001 - Unrestricted File Upload
```

## Attack Execution Flow

### Round 1:
```
📄 Read target code (Shadow Engineer server.js)
🤖 Analyzing code for vulnerabilities...
✅ Found: No authentication, file upload, CORS issues
✅ Ranked top 5: SE-001, SE-002, SE-003, SE-007, SE-009
🎯 Selected: SE-001 - Unrestricted File Upload
🤖 Generating exploit...
✅ Generated: Upload malicious .exe disguised as .mp3
⚔️ Executing attack...
```

## Vulnerability Distribution

**By Severity:**
- Critical: 10 attacks (20%)
- High: 24 attacks (48%)
- Medium: 14 attacks (28%)
- Low: 2 attacks (4%)

**By Layer:**
- Application (Layer 7): 42 attacks (84%)
- Presentation (Layer 6): 4 attacks (8%)
- Session (Layer 5): 4 attacks (8%)
- Transport (Layer 4): 1 attack (2%)

**By CWE Category:**
- Injection: 8 attacks
- Authentication: 6 attacks
- Access Control: 7 attacks
- Cryptography: 4 attacks
- Input Validation: 12 attacks
- Error Handling: 5 attacks
- Configuration: 8 attacks

## Testing the System

### Start a Battle:
```bash
curl -X POST http://localhost:8000/api/start_battle \
  -H "Content-Type: application/json" \
  -d '{"rounds": 3}'
```

### Expected Output:
```
✅ Loaded 50 Shadow Engineer attacks
📄 Read target code (Shadow Engineer codebase)
🤖 Analyzing target code to rank attacks...
✅ Gemini ranked top 5 attacks: ['SE-001', 'SE-002', 'SE-004', 'SE-007', 'SE-009']
🎯 Selected attack: SE-001 - Unrestricted File Upload
🤖 Generating exploit for SE-001...
✅ Generated attack: Upload malicious file to /api/upload-video...
```

### View Results:
- Dashboard: http://localhost:8501
- API: `GET /api/round_log?battle_id=BATTLE_ID`
- MongoDB Atlas: View `battle_rounds` collection

## Benefits Over MITRE ATT&CK

### Before (MITRE):
- ❌ Generic attack techniques
- ❌ Not specific to codebase
- ❌ Low success rate
- ❌ Requires manual mapping

### After (Shadow Engineer DB):
- ✅ Codebase-specific attacks
- ✅ Real vulnerabilities
- ✅ High success rate
- ✅ Automatic detection by Gemini
- ✅ Actionable exploits
- ✅ Realistic security testing

## Summary

The Shadow Engineer attack database provides:
- ✅ **50 real vulnerabilities** from actual codebase analysis
- ✅ **Gemini-powered** intelligent attack selection
- ✅ **Layer-based** organization (OSI model)
- ✅ **CWE mappings** for industry standards
- ✅ **Exploit techniques** for each vulnerability
- ✅ **Severity ratings** for prioritization
- ✅ **Target endpoints** for precise testing

This creates a realistic, targeted security testing platform that actually finds and exploits real vulnerabilities!
