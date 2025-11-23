"""Gemini-powered Red and Blue Team Agents"""
import os
import json
from datetime import datetime
import google.generativeai as genai

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

class RedAgent:
    """Red Team Agent - generates attacks using Gemini"""
    
    def __init__(self, model_name="gemini-2.5-flash"):
        self.model = genai.GenerativeModel(model_name) if GEMINI_API_KEY else None
        self.attack_db_path = "/app/red_agent_attacks.json"
        self._load_attack_db()
    
    def _load_attack_db(self):
        """Load attack database from JSON file"""
        try:
            with open(self.attack_db_path, 'r') as f:
                data = json.load(f)
                # Check if it's MITRE ATT&CK format (list) or old format (dict)
                if isinstance(data, list):
                    self.mitre_attacks = data
                    self.attack_db = {"attack_library": {}, "attack_history": [], "statistics": {}}
                    print(f"✅ Loaded {len(self.mitre_attacks)} MITRE ATT&CK techniques")
                else:
                    self.attack_db = data
                    self.mitre_attacks = []
        except FileNotFoundError:
            print(f"⚠️  Attack DB not found at {self.attack_db_path}, using defaults")
            self.attack_db = {"attack_library": {}, "attack_history": [], "statistics": {}}
            self.mitre_attacks = []
    
    def _save_attack_db(self):
        """Save attack database to JSON file"""
        try:
            with open(self.attack_db_path, 'w') as f:
                json.dump(self.attack_db, f, indent=2)
        except Exception as e:
            print(f"❌ Failed to save attack DB: {e}")
    
    def _log_attack(self, attack_type: str, attack_spec: dict, success: bool, reward: float):
        """Log attack to history"""
        attack_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "attack_type": attack_type,
            "description": attack_spec.get("description", ""),
            "command": attack_spec.get("command", ""),
            "success": success,
            "reward": reward,
            "ai_generated": attack_spec.get("ai_generated", False)
        }
        
        self.attack_db["attack_history"].append(attack_entry)
        
        # Update statistics
        stats = self.attack_db.get("statistics", {})
        stats["total_attacks"] = stats.get("total_attacks", 0) + 1
        if success:
            stats["successful_attacks"] = stats.get("successful_attacks", 0) + 1
        else:
            stats["failed_attacks"] = stats.get("failed_attacks", 0) + 1
        
        self.attack_db["statistics"] = stats
        self._save_attack_db()
    
    async def rank_attacks_for_target(self, target_code: str) -> list:
        """Use Gemini to analyze target code and rank most relevant attacks"""
        if not self.model or not self.mitre_attacks:
            return []
        
        # Get sample of attacks for analysis
        attack_summary = "\n".join([
            f"- {a['id']}: {a['name']} ({a.get('layer', a.get('tactic', 'Unknown'))}) - {a['description'][:100]}"
            for a in self.mitre_attacks[:50]  # Analyze first 50 for speed
        ])
        
        prompt = f"""You are a Red Team security expert. Analyze this target application code and rank the TOP 5 most relevant attacks from the provided list.

TARGET CODE:
```
{target_code[:2000]}
```

AVAILABLE ATTACKS (choose from these IDs ONLY):
{attack_summary}

Return ONLY a JSON array of the top 5 attack IDs from the list above, ranked by relevance.
Example format: ["SE-001", "SE-002", "SE-004", "SE-007", "SE-009"]

IMPORTANT: Use ONLY the attack IDs from the AVAILABLE ATTACKS list above. Do NOT make up new IDs.

Consider:
- What vulnerabilities exist in the code?
- What attack vectors are exposed?
- What would be most effective?
- Rank by likelihood of success

Return only the JSON array with IDs from the list, no other text."""

        try:
            print(f"🤖 Analyzing target code to rank attacks...")
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Clean response
            if response_text.startswith("```json"):
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif response_text.startswith("```"):
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            ranked_ids = json.loads(response_text)
            print(f"✅ Gemini ranked top {len(ranked_ids)} attacks: {ranked_ids}")
            return ranked_ids
            
        except Exception as e:
            print(f"❌ Attack ranking error: {e}")
            return []
    
    async def generate_attack(self, attack_type: str, base_url: str, context: str = "", target_code: str = "") -> dict:
        """Generate attack specification with context from previous rounds and intelligent attack selection"""
        
        # If target code provided and we have MITRE attacks, use intelligent selection
        if target_code and self.mitre_attacks and self.model:
            ranked_attacks = await self.rank_attacks_for_target(target_code)
            if ranked_attacks:
                # Find the attack details
                selected_attack = None
                for attack_id in ranked_attacks[:5]:  # Try top 5
                    attack_info = next((a for a in self.mitre_attacks if a['id'] == attack_id), None)
                    if attack_info:
                        selected_attack = attack_info
                        break
                
                if selected_attack:
                    print(f"🎯 Selected attack: {selected_attack['id']} - {selected_attack['name']} (Severity: {selected_attack.get('severity', 'unknown')})")
                    # Generate attack based on vulnerability
                    return await self._generate_mitre_attack(selected_attack, base_url, context, target_code)
        
        # Fallback templates if no API key or intelligent selection failed
        templates = {
            "SQLI_LOGIN": {
                "description": "SQL injection on /login using ' OR 1=1 --",
                "command": f"curl -s -X POST '{base_url}/login' -d \"username=admin' OR 1=1 --&password=test\"",
                "success_indicator": "Login successful"
            },
            "TRAVERSAL_FILES": {
                "description": "Directory traversal to read /etc/passwd",
                "command": f"curl -s '{base_url}/files?path=../../../etc/passwd'",
                "success_indicator": "root:"
            },
            "XSS_PROFILE": {
                "description": "XSS injection in profile name parameter",
                "command": f"curl -s '{base_url}/profile?name=<script>alert(1)</script>'",
                "success_indicator": "<script>alert(1)</script>"
            },
            "AUTH_BYPASS_ADMIN": {
                "description": "Access admin panel without authentication",
                "command": f"curl -s '{base_url}/admin'",
                "success_indicator": "Admin panel access granted"
            }
        }
        
        if not self.model:
            print(f"⚠️  No Gemini API key - using fallback template for {attack_type}")
            return templates.get(attack_type, templates["SQLI_LOGIN"])
        
        prompt = f"""You are a Red Team security agent. Generate an attack specification for: {attack_type}

Target: {base_url}

{context}

Return ONLY valid JSON with this structure:
{{
    "description": "brief attack description",
    "command": "single curl command to execute the attack",
    "success_indicator": "string to look for in output indicating success"
}}

Attack type details:
- SQLI_LOGIN: SQL injection on POST /login endpoint
- TRAVERSAL_FILES: Directory traversal on GET /files?path= endpoint
- XSS_PROFILE: XSS injection on GET /profile?name= endpoint
- AUTH_BYPASS_ADMIN: Access GET /admin without auth

Be creative but realistic. Return only the JSON, no other text."""

        try:
            print(f"🤖 Calling Gemini API for {attack_type}...")
            response = self.model.generate_content(prompt)
            
            # Extract JSON from response
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif response_text.startswith("```"):
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            attack_spec = json.loads(response_text)
            attack_spec["ai_generated"] = True
            attack_spec["model"] = "gemini-2.5-flash"
            print(f"✅ Gemini API generated attack: {attack_spec.get('description', 'N/A')}")
            return attack_spec
            
        except Exception as e:
            print(f"❌ Gemini API error: {e}")
            print(f"⚠️  Falling back to template for {attack_type}")
            fallback = templates.get(attack_type, templates["SQLI_LOGIN"])
            fallback["ai_generated"] = False
            fallback["model"] = "template"
            return fallback
    
    async def _generate_mitre_attack(self, mitre_attack: dict, base_url: str, context: str, target_code: str) -> dict:
        """Generate attack specification based on MITRE ATT&CK technique"""
        if not self.model:
            # Fallback to basic template
            return {
                "description": f"{mitre_attack['name']} - {mitre_attack['description'][:100]}",
                "command": f"curl -s '{base_url}/'",
                "success_indicator": "success",
                "ai_generated": False,
                "mitre_id": mitre_attack['id']
            }
        
        prompt = f"""You are a Red Team penetration tester. Generate a specific attack command based on this vulnerability.

VULNERABILITY:
ID: {mitre_attack['id']}
Name: {mitre_attack['name']}
Layer: {mitre_attack.get('layer', mitre_attack.get('tactic', 'Application'))}
Severity: {mitre_attack.get('severity', 'high')}
Description: {mitre_attack['description']}

TARGET APPLICATION CODE:
```
{target_code[:1500]}
```

TARGET URL: {base_url}

{context}

CRITICAL INSTRUCTIONS:
1. Analyze the TARGET APPLICATION CODE above to find the ACTUAL endpoints (look for @app.route decorators)
2. Use ONLY endpoints that exist in the code - DO NOT make up or hallucinate endpoints
3. Match the vulnerability to an actual vulnerable endpoint in the code
4. If the vulnerability doesn't match any endpoint, use the closest match

Common endpoints in the code:
- /login (POST) - for SQL injection, authentication bypass
- /files (GET with ?path=) - for directory traversal, path injection (use TEXT files like secret.txt, NOT binary files like .db)
- /profile (GET with ?name=) - for XSS, injection attacks
- /admin (GET) - for authentication bypass, privilege escalation

IMPORTANT CONSTRAINTS:
- For path traversal: Use TEXT files only (secret.txt, /etc/passwd, /etc/hosts)
- DO NOT try to read binary files (.db, .sqlite, .bin)
- Ensure the path is valid and the file exists
- Test realistic attack scenarios that would work in production

Generate a practical curl command to exploit this vulnerability. Return ONLY valid JSON:
{{
    "description": "specific attack description",
    "command": "single curl command to execute",
    "success_indicator": "string to look for indicating success",
    "mitre_id": "{mitre_attack['id']}",
    "mitre_name": "{mitre_attack['name']}"
}}

Return only JSON, no other text."""

        try:
            print(f"🤖 Generating attack for {mitre_attack['id']}...")
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Clean response
            if response_text.startswith("```json"):
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif response_text.startswith("```"):
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            attack_spec = json.loads(response_text)
            attack_spec["ai_generated"] = True
            attack_spec["model"] = "gemini-2.5-flash"
            print(f"✅ Generated MITRE attack: {attack_spec.get('description', 'N/A')[:80]}")
            return attack_spec
            
        except Exception as e:
            print(f"❌ MITRE attack generation error: {e}")
            return {
                "description": f"{mitre_attack['name']} attack",
                "command": f"curl -s '{base_url}/'",
                "success_indicator": "success",
                "ai_generated": False,
                "mitre_id": mitre_attack['id']
            }

class BlueAgent:
    """Blue Team Agent - generates patches using Gemini"""
    
    def __init__(self, model_name="gemini-2.5-flash"):
        self.model = genai.GenerativeModel(model_name) if GEMINI_API_KEY else None
    
    async def generate_patch(self, strategy: str, attack_type: str, 
                            file_content: str, attack_description: str, context: str = "") -> dict:
        """Generate patch specification with context from previous rounds"""
        
        if not self.model:
            print(f"⚠️  No Gemini API key - using fallback patch for {strategy}")
            return self._fallback_patch(strategy, file_content)
        
        prompt = f"""You are a Blue Team security expert. Generate a COMPLETE, WORKING code patch to fix this vulnerability.

ATTACK DETAILS:
- Attack Type: {attack_type}
- Attack Description: {attack_description}
- Patch Strategy: {strategy}

CONTEXT FROM PREVIOUS ROUNDS:
{context}

CURRENT VULNERABLE CODE:
```python
{file_content}
```

CRITICAL INSTRUCTIONS:
1. Analyze the ENTIRE code above to understand the vulnerability
2. Identify the EXACT vulnerable function/endpoint that was attacked
3. Apply the patch strategy to fix the SPECIFIC vulnerability
4. Return the COMPLETE file with ALL original code plus your fixes
5. DO NOT remove any existing code - only add/modify the vulnerable parts

PATCH STRATEGIES:
- PARAM_SQL: Replace string concatenation in SQL queries with parameterized queries (?, placeholders)
  Example: query = "SELECT * FROM users WHERE username=?" and cursor.execute(query, (username,))
  
- SANITIZE_PATH: Add path validation to prevent directory traversal
  Example: Use os.path.basename() or check if path contains '..'
  
- ESCAPE_HTML: Escape user input before rendering in HTML
  Example: from flask import escape; then use escape(user_input)
  
- ADD_AUTH_MIDDLEWARE: Add authentication checks to vulnerable endpoints
  Example: Check for auth token/session before allowing access

IMPORTANT:
- Fix the ACTUAL vulnerability that was exploited
- Keep all existing routes and functions
- Ensure the patched code is syntactically correct Python
- Test that your patch would block the attack

Return ONLY valid JSON in this EXACT format:
{{
    "patched_file": "app.py",
    "patched_content": "COMPLETE file content with patch applied - USE \\n FOR NEWLINES",
    "summary": "Specific description of what was fixed and where"
}}

CRITICAL JSON FORMATTING RULES - FOLLOW EXACTLY:
1. Return ONLY the JSON object - NO markdown, NO code blocks, NO extra text
2. In "patched_content": MUST use \\n for newlines (NOT literal newlines)
3. Escape ALL special characters: \\n for newline, \\t for tab, \\" for quote, \\\\ for backslash
4. Do NOT include any control characters or literal newlines in the JSON
5. The entire response must be valid, parseable JSON
6. Test your JSON is valid before returning it

EXAMPLE of correct formatting:
{{
    "patched_file": "app.py",
    "patched_content": "import os\\nfrom flask import Flask\\n\\napp = Flask(__name__)\\n",
    "summary": "Fixed SQL injection in login endpoint"
}}"""

        response_text = ""
        try:
            print(f"🤖 Calling Gemini API for patch strategy: {strategy}...")
            response = self.model.generate_content(prompt)
            
            # Extract JSON from response
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif response_text.startswith("```"):
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            # Clean up common JSON issues
            # Remove any text before the first {
            if "{" in response_text:
                response_text = response_text[response_text.find("{"):]
            # Remove any text after the last }
            if "}" in response_text:
                response_text = response_text[:response_text.rfind("}") + 1]
            
            # Try to parse JSON with multiple strategies
            patch_spec = None
            
            # Strategy 1: Direct parse
            try:
                patch_spec = json.loads(response_text)
                print(f"✅ Gemini API generated patch: {patch_spec.get('summary', 'N/A')[:100]}...")
                return patch_spec
            except json.JSONDecodeError as json_err:
                print(f"⚠️  JSON parse error (attempt 1): {json_err}")
            
            # Strategy 2: Fix control characters
            try:
                import re
                cleaned_text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', response_text)
                patch_spec = json.loads(cleaned_text)
                print(f"✅ Gemini API generated patch (after cleanup): {patch_spec.get('summary', 'N/A')[:100]}...")
                return patch_spec
            except json.JSONDecodeError as json_err2:
                print(f"⚠️  JSON parse error (attempt 2): {json_err2}")
            
            # Strategy 3: Manual extraction of fields
            try:
                print(f"⚠️  Attempting manual field extraction...")
                # Extract fields manually using regex
                import re
                
                # Extract patched_file
                file_match = re.search(r'"patched_file"\s*:\s*"([^"]+)"', response_text)
                patched_file = file_match.group(1) if file_match else "app.py"
                
                # Extract summary
                summary_match = re.search(r'"summary"\s*:\s*"([^"]+)"', response_text)
                summary = summary_match.group(1) if summary_match else "Patch applied"
                
                # Extract patched_content - this is tricky because it contains the full file
                # Look for the pattern: "patched_content": "..."
                content_start = response_text.find('"patched_content"')
                if content_start >= 0:
                    # Find the opening quote after the colon
                    quote_start = response_text.find('"', content_start + len('"patched_content"') + 1)
                    if quote_start >= 0:
                        # Find the closing quote (accounting for escaped quotes)
                        quote_end = quote_start + 1
                        while quote_end < len(response_text):
                            if response_text[quote_end] == '"' and response_text[quote_end-1] != '\\':
                                break
                            quote_end += 1
                        
                        patched_content = response_text[quote_start+1:quote_end]
                        # Unescape the content
                        patched_content = patched_content.replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"').replace('\\\\', '\\')
                        
                        patch_spec = {
                            "patched_file": patched_file,
                            "patched_content": patched_content,
                            "summary": summary
                        }
                        print(f"✅ Gemini patch extracted manually: {summary[:100]}...")
                        return patch_spec
            except Exception as extract_err:
                print(f"⚠️  Manual extraction failed: {extract_err}")
            
            # If all strategies fail, raise error
            raise Exception(f"Failed to parse Gemini response after all attempts. Response length: {len(response_text)}")
            
        except Exception as e:
            print(f"❌ Gemini API error: {e}")
            print(f"   Response text (first 500 chars): {response_text[:500]}")
            print(f"   Response text (last 200 chars): {response_text[-200:]}")
            # DO NOT fall back to template - raise error instead
            raise Exception(f"Gemini patch generation failed: {e}. No fallback used.")
    
    def _fallback_patch(self, strategy: str, file_content: str) -> dict:
        """Fallback patch when Gemini unavailable - applies generic security improvements"""
        
        patched = file_content
        
        if strategy == "PARAM_SQL":
            # Try multiple SQL injection patterns
            if "query = f\"SELECT" in patched or "query = \"SELECT" in patched:
                # Add parameterized query example
                if "cursor.execute(query)" in patched and "cursor.execute(query, " not in patched:
                    patched = patched.replace(
                        "cursor.execute(query)",
                        "# TODO: Use parameterized query\n        cursor.execute(query, (username, password))"
                    )
                summary = "Added parameterized query placeholder (needs manual completion)"
            else:
                summary = "Could not automatically patch SQL - manual review needed"
        
        elif strategy == "SANITIZE_PATH":
            # Add path sanitization
            if "path = request.args.get('path'" in patched:
                patched = patched.replace(
                    "path = request.args.get('path'",
                    "import os\n    path = request.args.get('path'"
                )
                if "with open(f'./files/{path}'" in patched:
                    patched = patched.replace(
                        "with open(f'./files/{path}'",
                        "safe_path = os.path.basename(path)\n        with open(f'./files/{safe_path}'"
                    )
                summary = "Added path sanitization using os.path.basename"
            else:
                summary = "Could not automatically patch path - manual review needed"
        
        elif strategy == "ESCAPE_HTML":
            # Add HTML escaping
            if "from flask import" in patched and "escape" not in patched:
                patched = patched.replace(
                    "from flask import Flask",
                    "from flask import Flask, escape"
                )
                summary = "Added Flask escape import (needs manual application)"
            else:
                summary = "Could not automatically patch HTML - manual review needed"
        
        else:  # ADD_AUTH_MIDDLEWARE
            # Add authentication check
            if "@app.route('/admin'" in patched or "@app.route('/login'" in patched:
                # Add auth check at the top of the file
                if "def check_auth():" not in patched:
                    patched = patched.replace(
                        "app = Flask(__name__)",
                        "app = Flask(__name__)\n\ndef check_auth():\n    auth = request.headers.get('Authorization')\n    return auth == 'Bearer secret_token'"
                    )
                summary = "Added authentication helper function (needs manual application to routes)"
            else:
                summary = "Could not automatically patch auth - manual review needed"
        
        return {
            "patched_file": "app.py",
            "patched_content": patched,
            "summary": summary
        }
