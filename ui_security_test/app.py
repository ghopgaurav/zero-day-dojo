"""Security Testing UI for TechCorp Employee Portal"""
import streamlit as st
import requests
import json
from datetime import datetime

ORCHESTRATOR_URL = "http://orchestrator:8000"

st.set_page_config(
    page_title="TechCorp Security Test",
    page_icon="🔒",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .vulnerability-card {
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
        border-left: 5px solid;
    }
    .critical { border-color: #ff4444; background-color: #ffe6e6; }
    .high { border-color: #ff8800; background-color: #fff3e6; }
    .medium { border-color: #ffbb00; background-color: #fffbe6; }
    .low { border-color: #00cc66; background-color: #e6fff2; }
</style>
""", unsafe_allow_html=True)

st.title("🔒 TechCorp Employee Portal - Security Analysis")
st.markdown("**AI-Powered Security Testing with Gemini Analysis**")

st.info("""
🤖 **Live Security Testing:** This dashboard runs real Gemini-powered security analysis on the TechCorp Employee Portal.
Click "Start Security Test" in the sidebar to begin AI-driven vulnerability discovery and exploitation.
""")

# Sidebar
with st.sidebar:
    st.header("🎯 Test Configuration")
    
    target_app = st.selectbox(
        "Target Application",
        ["TechCorp Employee Portal (Flask)", "Original Flask App"]
    )
    
    test_rounds = st.slider("Test Rounds", 1, 10, 5)
    
    st.divider()
    
    if st.button("🚀 Start Security Test", type="primary", use_container_width=True):
        with st.spinner(f"🔥 Running {test_rounds} rounds of security testing..."):
            try:
                # Start battle with orchestrator
                response = requests.post(
                    f"{ORCHESTRATOR_URL}/api/start_battle",
                    json={"rounds": test_rounds},
                    timeout=300
                )
                
                if response.status_code == 200:
                    result = response.json()
                    st.session_state.battle_id = result["battle_id"]
                    st.session_state.test_rounds = test_rounds
                    st.session_state.test_time = datetime.now()
                    st.success(f"✅ Security test complete! Battle ID: {result['battle_id'][:8]}")
                    st.balloons()
                    st.rerun()
                else:
                    st.error(f"Failed to start test: {response.text}")
            except Exception as e:
                st.error(f"Error: {str(e)}")

# Auto-fetch latest battle if not in session state
if "battle_id" not in st.session_state:
    try:
        battles_response = requests.get(f"{ORCHESTRATOR_URL}/api/battles", timeout=5)
        if battles_response.status_code == 200:
            battles = battles_response.json().get("battles", [])
            if battles:
                # Get the most recent battle
                latest_battle = battles[0]
                st.session_state.battle_id = latest_battle.get("battle_id")
                st.info(f"📊 Showing data from most recent battle: {st.session_state.battle_id[:8]}...")
    except Exception as e:
        pass  # Silently fail if can't fetch battles

# Main content
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Overview", "🔴 Vulnerabilities Found", "🔵 Patches Applied", "📈 Learning Progress", "📄 Security Report"])

with tab1:
    st.header("Application Security Overview")
    
    # Check if we have battle results
    if "battle_id" in st.session_state:
        battle_id = st.session_state.battle_id
        
        try:
            # Get battle rounds
            rounds_response = requests.get(
                f"{ORCHESTRATOR_URL}/api/round_log",
                params={"battle_id": battle_id},
                timeout=5
            )
            
            if rounds_response.status_code == 200:
                rounds_data = rounds_response.json().get("rounds", [])
                
                # Calculate real metrics from battle
                total_rounds = len(rounds_data)
                successful_attacks = len([r for r in rounds_data if r.get("red_reward", 0) > 0.5])
                successful_defenses = len([r for r in rounds_data if r.get("blue_reward", 0) > 0.5])
                unique_attacks = len(set([r.get("red_action") for r in rounds_data]))
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    security_score = max(0, 100 - (successful_attacks * 10))
                    st.metric("Security Score", f"{security_score}/100", f"-{successful_attacks * 10}")
                with col2:
                    st.metric("Rounds Completed", total_rounds)
                with col3:
                    st.metric("Successful Attacks", successful_attacks, delta_color="inverse")
                with col4:
                    st.metric("Successful Defenses", successful_defenses)
                
                st.divider()
                
                # Check if manual intervention needed
                if successful_attacks > successful_defenses:
                    st.error(f"""
                    🚨 **MANUAL INTERVENTION NEEDED!**
                    
                    Successful Attacks ({successful_attacks}) > Successful Defenses ({successful_defenses})
                    
                    The AI defense system is being overwhelmed. Please review the vulnerabilities and apply manual patches.
                    """)
                elif successful_attacks == successful_defenses and successful_attacks > 0:
                    st.warning(f"""
                    ⚠️ **ATTENTION REQUIRED**
                    
                    Attack/Defense ratio is balanced ({successful_attacks}:{successful_defenses}) but vulnerabilities remain.
                    Consider reviewing the security posture.
                    """)
                else:
                    st.success("✅ **DEFENSE SYSTEM EFFECTIVE** - AI successfully blocked most attacks!")
                
                st.divider()
                
                # Show battle summary
                st.subheader("🎯 Battle Summary")
                st.markdown(f"""
                **Battle ID:** `{battle_id[:16]}...`  
                **Test Time:** {st.session_state.get('test_time', 'N/A')}  
                **Rounds:** {total_rounds}  
                **Unique Attack Types:** {unique_attacks}  
                **Attack Success Rate:** {(successful_attacks/total_rounds*100):.1f}%  
                **Defense Success Rate:** {(successful_defenses/total_rounds*100):.1f}%
                """)
            else:
                st.warning("Battle data not available yet")
        except Exception as e:
            st.error(f"Error loading battle data: {e}")
    else:
        # Show default metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Security Score", "?/100", "Not tested")
        with col2:
            st.metric("Vulnerabilities", "50", "In database")
        with col3:
            st.metric("Critical", "10", delta_color="inverse")
        with col4:
            st.metric("High Severity", "24", delta_color="inverse")
        
        st.info("👈 Click 'Start Security Test' in the sidebar to run Gemini-powered analysis")
    
    st.divider()
    
    # Application Info
    st.subheader("🎯 Target: TechCorp Employee Portal")
    st.markdown("""
    **Application Type:** Employee HR Portal  
    **Stack:** Python + Flask + SQLite  
    **Endpoints Tested:** 8  
    **Last Test:** Real-time
    """)


with tab2:
    st.header("🔴 Vulnerabilities Discovered by Gemini")
    
    # Check if we have battle results
    if "battle_id" in st.session_state:
        battle_id = st.session_state.battle_id
        
        try:
            # Get actual battle rounds
            rounds_response = requests.get(
                f"{ORCHESTRATOR_URL}/api/round_log",
                params={"battle_id": battle_id},
                timeout=5
            )
            
            if rounds_response.status_code == 200:
                rounds_data = rounds_response.json().get("rounds", [])
                
                if not rounds_data:
                    st.warning("No vulnerabilities discovered yet. Run a security test first.")
                else:
                    st.success(f"🤖 Gemini discovered {len(rounds_data)} vulnerabilities across {len(rounds_data)} rounds")
                    
                    # Convert rounds to vulnerabilities
                    vulnerabilities = []
                    for idx, round_data in enumerate(rounds_data, 1):
                        attack_id = round_data.get("red_action", f"VULN-{idx}")
                        red_reward = round_data.get("red_reward", 0)
                        
                        # Determine severity based on success
                        if red_reward > 0.8:
                            severity = "critical"
                        elif red_reward > 0.5:
                            severity = "high"
                        elif red_reward > 0:
                            severity = "medium"
                        else:
                            severity = "low"
                        
                        vulnerabilities.append({
                            "id": attack_id,
                            "round": idx,
                            "severity": severity,
                            "title": f"Round {idx}: {attack_id}",
                            "endpoint": "TechCorp Portal API",
                            "description": f"Gemini-discovered vulnerability in round {idx}",
                            "impact": f"Attack success rate: {red_reward:.1%}",
                            "cve": "Discovered by AI",
                            "exploit": round_data.get("attack_command", "No command recorded"),
                            "result": round_data.get("attack_result", {}),
                            "recommendation": round_data.get("patch_summary", "No patch applied"),
                            "blue_response": round_data.get("blue_action", "No defense"),
                            "timestamp": round_data.get("timestamp", "N/A")
                        })
            else:
                st.error("Failed to load battle results")
                vulnerabilities = []
        except Exception as e:
            st.error(f"Error loading vulnerabilities: {e}")
            vulnerabilities = []
    else:
        st.info("👈 Start a security test to discover vulnerabilities with Gemini AI")
        # Load potential vulnerabilities from database
        try:
            response = requests.get(f"{ORCHESTRATOR_URL}/api/red_agent_attacks", timeout=5)
            if response.status_code == 200:
                attack_db = response.json()
                st.markdown(f"**{len(attack_db)} potential vulnerabilities** in attack database. Run a test to see which ones Gemini discovers.")
                vulnerabilities = []
            else:
                vulnerabilities = []
        except:
            vulnerabilities = []
    
    # If we have no real vulnerabilities, show message to run a test
    if not vulnerabilities:
        st.info("👈 No vulnerabilities discovered yet. Click 'Start Security Test' in the sidebar to begin AI-powered testing.")
        vulnerabilities_to_show = []
    else:
        vulnerabilities_to_show = vulnerabilities
    
    # OLD MOCK DATA REMOVED - Now using only real battle data
    if False:  # Disabled mock data
        vulnerabilities = [
            {
                "id": "SE-001",
                "severity": "critical",
                "title": "Unrestricted File Upload",
                "endpoint": "/api/upload-video",
                "description": "The /api/upload-video endpoint accepts file uploads without proper validation. Malicious files (executables, scripts) can be uploaded and potentially executed.",
                "impact": "Remote Code Execution, Server Compromise",
                "cve": "CWE-434",
                "exploit": "curl -X POST http://target:3000/api/upload-video -F 'audio=@malicious.exe'",
                "recommendation": "Implement file type validation, size limits, and content scanning"
            },
            {
                "id": "SE-002",
                "severity": "critical",
                "title": "Missing Authentication on API Endpoints",
                "endpoint": "/api/*",
                "description": "All API endpoints lack authentication. Anyone can access sensitive operations like generating plans, logging progress, and accessing compliance data.",
                "impact": "Data Exposure, Unauthorized Access",
                "cve": "CWE-306",
                "exploit": "curl -X POST http://target:3000/api/generate-plan -d '{\"role\":\"admin\"}'",
                "recommendation": "Implement JWT or session-based authentication on all sensitive endpoints"
            },
            {
                "id": "SE-003",
                "severity": "high",
                "title": "Unrestricted CORS Configuration",
                "endpoint": "ALL",
                "description": "CORS is enabled without origin restrictions (app.use(cors())), allowing any domain to make requests to the API.",
                "impact": "CSRF, Data Theft via Cross-Origin Requests",
                "cve": "CWE-942",
                "exploit": "// Malicious website can make requests from victim's browser\nfetch('http://target:3000/api/progress').then(r => r.json())",
                "recommendation": "Restrict CORS to specific trusted origins only"
            },
            {
                "id": "SE-004",
                "severity": "critical",
                "title": "Command Injection via spawn()",
                "endpoint": "/api/process-standup-agent",
                "description": "The mcp-integration.js uses spawn() with user-controlled transcript data without sanitization, allowing command injection.",
                "impact": "Remote Code Execution, Server Takeover",
                "cve": "CWE-78",
                "exploit": "curl -X POST http://target:3000/api/process-standup-agent -d '{\"transcript\":\"test; rm -rf /\"}'",
                "recommendation": "Sanitize all user inputs before passing to spawn() or use safer alternatives"
            },
            {
                "id": "SE-007",
                "severity": "high",
                "title": "Missing Rate Limiting",
                "endpoint": "/api/*",
                "description": "No rate limiting on API endpoints allows unlimited requests, enabling DoS and brute force attacks.",
                "impact": "Denial of Service, Resource Exhaustion",
                "cve": "CWE-770",
                "exploit": "while true; do curl -X POST http://target:3000/api/transcribe -F 'audio=@large.mp3'; done",
                "recommendation": "Implement rate limiting with express-rate-limit middleware"
            },
            {
                "id": "SE-009",
                "severity": "high",
                "title": "XSS via Unsanitized Transcript Display",
                "endpoint": "/api/upload-video",
                "description": "User transcripts are displayed in the frontend without sanitization, allowing XSS attacks.",
                "impact": "Session Hijacking, Data Theft",
                "cve": "CWE-79",
                "exploit": "# Upload audio that transcribes to: <script>alert(document.cookie)</script>",
                "recommendation": "Sanitize all user-generated content before displaying in the UI"
            }
        ]
    
    # Filter by severity
    if vulnerabilities_to_show:
        severity_filter = st.multiselect(
            "Filter by Severity",
            ["critical", "high", "medium", "low"],
            default=["critical", "high", "medium", "low"]
        )
        
        filtered_vulns = [v for v in vulnerabilities_to_show if v["severity"] in severity_filter]
        
        for vuln in filtered_vulns:
            severity_class = vuln["severity"]
            
            # Different display for real battle data vs sample data
            if "round" in vuln:
                # Real battle data
                with st.expander(f"**[{vuln['severity'].upper()}]** {vuln['title']}", expanded=vuln['severity']=='critical'):
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.markdown(f"**Round:** {vuln['round']}")
                        st.markdown(f"**Attack ID:** `{vuln['id']}`")
                        st.markdown(f"**Impact:** {vuln['impact']}")
                        st.markdown(f"**Timestamp:** {vuln['timestamp']}")
                        
                        st.markdown("**🔴 Attack Command (Gemini-generated):**")
                        st.code(vuln['exploit'], language="bash")
                        
                        # Show attack result if available
                        if vuln.get('result'):
                            result = vuln['result']
                            if result.get('stdout'):
                                st.markdown("**Attack Output:**")
                                st.text(result['stdout'][:300])
                    
                    with col2:
                        st.markdown("**Severity**")
                        if vuln['severity'] == 'critical':
                            st.error("🔴 CRITICAL")
                        elif vuln['severity'] == 'high':
                            st.warning("🟠 HIGH")
                        elif vuln['severity'] == 'medium':
                            st.info("🟡 MEDIUM")
                        else:
                            st.success("🟢 LOW")
                        
                        st.markdown("**Blue Team Response**")
                        st.write(vuln.get('blue_response', 'None'))
                    
                    st.markdown(f"**🔵 AI-Generated Patch:** {vuln['recommendation']}")
            else:
                # Sample data
                with st.expander(f"**[{vuln['severity'].upper()}]** {vuln['title']} - {vuln['id']}", expanded=False):
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.markdown(f"**Endpoint:** `{vuln['endpoint']}`")
                        st.markdown(f"**CWE:** {vuln['cve']}")
                        st.markdown(f"**Description:** {vuln['description']}")
                        st.markdown(f"**Impact:** {vuln['impact']}")
                        
                        st.markdown("**Exploit:**")
                        st.code(vuln['exploit'], language="bash")
                    
                    with col2:
                        st.markdown("**Severity**")
                        if vuln['severity'] == 'critical':
                            st.error("🔴 CRITICAL")
                        elif vuln['severity'] == 'high':
                            st.warning("🟠 HIGH")
                        elif vuln['severity'] == 'medium':
                            st.info("🟡 MEDIUM")
                        else:
                            st.success("🟢 LOW")
                        
                        st.markdown("**CVSS Score**")
                        scores = {"critical": 9.8, "high": 7.5, "medium": 5.3, "low": 3.1}
                        st.metric("Score", scores[vuln['severity']])
                    
                    st.markdown(f"**💡 Recommendation:** {vuln['recommendation']}")

with tab3:
    st.header("🔵 AI-Generated Patches")
    
    # Check if we have battle results with patches
    if "battle_id" in st.session_state:
        battle_id = st.session_state.battle_id
        
        try:
            # Get actual battle rounds with patches
            rounds_response = requests.get(
                f"{ORCHESTRATOR_URL}/api/round_log",
                params={"battle_id": battle_id},
                timeout=5
            )
            
            if rounds_response.status_code == 200:
                rounds_data = rounds_response.json().get("rounds", [])
                
                # Filter rounds where Blue team applied patches
                patched_rounds = [r for r in rounds_data if r.get("blue_action")]
                
                if not patched_rounds:
                    st.info("No patches applied yet. Blue team only patches when attacks succeed.")
                else:
                    st.success(f"🤖 Gemini generated {len(patched_rounds)} patches during this battle")
                    
                    for round_data in patched_rounds:
                        round_num = round_data.get("round", 0)
                        attack_id = round_data.get("red_action", "Unknown")
                        blue_action = round_data.get("blue_action", "Unknown")
                        blue_reward = round_data.get("blue_reward", 0)
                        patch_summary = round_data.get("patch_summary", "No summary")
                        
                        # Determine status and effectiveness
                        if blue_reward >= 0.7:
                            status = "✅ Verified - Attack Blocked"
                            effectiveness = int(blue_reward * 100)
                            status_color = "success"
                        elif blue_reward > 0:
                            status = "⚠️ Partial - Some Protection"
                            effectiveness = int(blue_reward * 100)
                            status_color = "warning"
                        else:
                            status = "❌ Failed - Attack Still Succeeds"
                            effectiveness = 0
                            status_color = "error"
                        
                        with st.expander(f"**Round {round_num}: {blue_action}** - {status}", expanded=(blue_reward >= 0.7)):
                            col1, col2 = st.columns([3, 1])
                            
                            with col1:
                                st.markdown(f"**Attack Defended:** `{attack_id}`")
                                st.markdown(f"**Defense Strategy:** {blue_action}")
                                st.markdown(f"**Round:** {round_num}")
                                
                                st.markdown("**🔵 Gemini-Generated Patch Summary:**")
                                st.info(patch_summary)
                                
                                # Show if patch was verified
                                if "VERIFIED" in patch_summary:
                                    st.success("✅ Patch verified - Attack blocked on replay!")
                                elif "FAILED" in patch_summary:
                                    st.error("❌ Patch failed - Attack still succeeds")
                            
                            with col2:
                                st.markdown("**Status**")
                                if status_color == "success":
                                    st.success(status)
                                elif status_color == "warning":
                                    st.warning(status)
                                else:
                                    st.error(status)
                                
                                st.metric("Effectiveness", f"{effectiveness}%")
                                st.markdown(f"**Blue Reward:** {blue_reward:.2f}")
                            
                            # Show code comparison if available
                            if round_data.get("code_before") and round_data.get("code_after"):
                                st.divider()
                                st.markdown("**📝 Code Changes:**")
                                col_before, col_after = st.columns(2)
                                
                                with col_before:
                                    st.markdown("**Before (Vulnerable):**")
                                    st.code(round_data["code_before"], language="python", line_numbers=True)
                                
                                with col_after:
                                    st.markdown("**After (Patched):**")
                                    st.code(round_data["code_after"], language="python", line_numbers=True)
            else:
                st.error("Failed to load patch data")
        except Exception as e:
            st.error(f"Error loading patches: {e}")
            st.info("👈 Start a security test to see real-time patches generated by Gemini")
    else:
        st.info("👈 Start a security test to see AI-generated patches in action")
        st.markdown("""
        **How it works:**
        1. Red team attacks and finds vulnerability
        2. Blue team analyzes the attack
        3. Gemini generates a patch to fix the vulnerability
        4. Patch is applied via MCP writeFile
        5. Attack is replayed to verify the patch works
        6. Blue team gets reward based on effectiveness
        
        **You'll see:**
        - Actual patches generated by Gemini AI
        - Patch summaries explaining what was fixed
        - Verification status (✅ blocked or ❌ failed)
        - Effectiveness scores based on replay results
        """)

with tab4:
    st.header("📈 RL Learning Progress")
    
    st.markdown("""
    The AI agents learn which attacks work and which defenses are effective over time.
    """)
    
    # Try to get real RL state from orchestrator
    try:
        rl_response = requests.get(f"{ORCHESTRATOR_URL}/api/rl_state", timeout=5)
        if rl_response.status_code == 200:
            rl_data = rl_response.json()
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🔴 Red Team Learning")
                st.markdown("**Current Q-Values (Attack Effectiveness)**")
                
                red_policy = rl_data.get("red_policy", {})
                if red_policy:
                    import pandas as pd
                    # Get q_values dict and filter out non-numeric values
                    q_values = red_policy.get("q_values", {})
                    numeric_policy = {k: v for k, v in q_values.items() if isinstance(v, (int, float))}
                    sorted_attacks = dict(sorted(numeric_policy.items(), key=lambda x: x[1], reverse=True)[:10])
                    
                    if sorted_attacks:
                        st.bar_chart(sorted_attacks)
                        
                        # Show top 3 attacks
                        st.markdown("**🎯 Top 3 Most Effective Attacks:**")
                        for i, (attack, q_val) in enumerate(list(sorted_attacks.items())[:3], 1):
                            st.markdown(f"{i}. `{attack}` - Q-value: {q_val:.3f}")
                    else:
                        st.info("No attack data yet. Run a battle to see learning progress.")
                else:
                    st.info("No Red Team policy data available yet.")
            
            with col2:
                st.subheader("🔵 Blue Team Learning")
                st.markdown("**Current Weights (Defense Effectiveness)**")
                
                blue_policy = rl_data.get("blue_policy", {})
                if blue_policy:
                    # Get weights dict and filter out non-numeric values
                    weights = blue_policy.get("weights", {})
                    numeric_policy = {k: v for k, v in weights.items() if isinstance(v, (int, float))}
                    sorted_defenses = dict(sorted(numeric_policy.items(), key=lambda x: x[1], reverse=True))
                    
                    if sorted_defenses:
                        st.bar_chart(sorted_defenses)
                        
                        # Show all defenses with their weights
                        st.markdown("**🛡️ Defense Strategy Weights:**")
                        for defense, weight in sorted_defenses.items():
                            effectiveness = "🔥 High" if weight > 5 else "⚡ Medium" if weight > 2 else "💤 Low"
                            st.markdown(f"- `{defense}`: {weight:.3f} {effectiveness}")
                    else:
                        st.info("No defense data yet. Run a battle to see learning progress.")
                else:
                    st.info("No Blue Team policy data available yet.")
            
            # Show learning stats
            st.divider()
            st.markdown("**📊 Learning Statistics:**")
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                q_values = red_policy.get("q_values", {})
                st.metric("Red Attacks Learned", len(q_values))
            with col_b:
                weights = blue_policy.get("weights", {})
                st.metric("Blue Strategies Learned", len(weights))
            with col_c:
                q_values = red_policy.get("q_values", {})
                numeric_q = [v for v in q_values.values() if isinstance(v, (int, float))]
                avg_q = sum(numeric_q) / len(numeric_q) if numeric_q else 0
                st.metric("Avg Attack Q-Value", f"{avg_q:.3f}")
            
            # Show learning improvement over battles
            st.divider()
            st.markdown("**📈 Learning Progress Over Time:**")
            st.markdown("This shows how the AI agents improve their strategies across multiple battles.")
            
            # Get battle history to show learning curve
            try:
                battles_response = requests.get(f"{ORCHESTRATOR_URL}/api/battles", timeout=5)
                if battles_response.status_code == 200:
                    battles = battles_response.json().get("battles", [])
                    if len(battles) >= 3:
                        st.markdown(f"**Total Battles Completed:** {len(battles)}")
                        # Get best attack (highest Q-value)
                        numeric_q = {k: v for k, v in q_values.items() if isinstance(v, (int, float))}
                        if numeric_q:
                            best_attack = max(numeric_q.items(), key=lambda x: x[1])
                            st.markdown(f"**Current Best Attack:** `{best_attack[0]}` (Q-value: {best_attack[1]:.3f})")
                        # Get best defense (highest weight)
                        numeric_w = {k: v for k, v in weights.items() if isinstance(v, (int, float))}
                        if numeric_w:
                            best_defense = max(numeric_w.items(), key=lambda x: x[1])
                            st.markdown(f"**Current Best Defense:** `{best_defense[0]}` (Weight: {best_defense[1]:.3f})")
                    else:
                        st.info("Run at least 3 battles to see learning trends.")
            except:
                pass
        else:
            st.warning("Could not load RL state from orchestrator")
    except Exception as e:
        st.error(f"Error loading RL data: {e}")
        st.info("Run a battle to see real-time learning progress!")

with tab5:
    st.header("📄 AI-Generated Security Report")
    
    st.markdown("""
    Generate a comprehensive security assessment report using Gemini AI.
    This report includes vulnerability findings, patch analysis, RL metrics, and recommendations.
    """)
    
    if "battle_id" not in st.session_state:
        st.info("👈 Run a security test first to generate a report")
    else:
        battle_id = st.session_state.battle_id
        
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**Battle ID:** `{battle_id[:16]}...`")
        with col2:
            if st.button("🤖 Generate Report", type="primary", use_container_width=True):
                with st.spinner("🔄 Gemini is analyzing battle data and generating report..."):
                    try:
                        # Get battle data
                        rounds_response = requests.get(
                            f"{ORCHESTRATOR_URL}/api/round_log",
                            params={"battle_id": battle_id},
                            timeout=5
                        )
                        
                        rl_response = requests.get(f"{ORCHESTRATOR_URL}/api/rl_state", timeout=5)
                        
                        if rounds_response.status_code == 200 and rl_response.status_code == 200:
                            rounds_data = rounds_response.json().get("rounds", [])
                            rl_state = rl_response.json()
                            
                            # Prepare data for Gemini
                            battle_data = {
                                "battle_id": battle_id,
                                "timestamp": st.session_state.get('test_time', datetime.now()).isoformat(),
                                "total_rounds": len(rounds_data),
                                "rounds": rounds_data,
                                "rl_state": rl_state,
                                "target": {
                                    "application": "TechCorp Employee Portal",
                                    "stack": "Python Flask + SQLite",
                                    "environment": "Docker sandbox"
                                }
                            }
                            
                            # Call orchestrator to generate report via Gemini
                            report_response = requests.post(
                                f"{ORCHESTRATOR_URL}/api/generate_security_report",
                                json=battle_data,
                                timeout=60
                            )
                            
                            if report_response.status_code == 200:
                                report = report_response.json().get("report", "")
                                st.session_state.security_report = report
                                st.session_state.report_battle_id = battle_id
                                st.success("✅ Report generated successfully!")
                                st.rerun()
                            else:
                                st.error(f"Failed to generate report: {report_response.text}")
                        else:
                            st.error("Failed to fetch battle data")
                    except Exception as e:
                        st.error(f"Error generating report: {e}")
        
        st.divider()
        
        # Display generated report
        if "security_report" in st.session_state and st.session_state.get("report_battle_id") == battle_id:
            st.markdown("### 📋 Generated Security Assessment Report")
            
            # Display report
            st.markdown(st.session_state.security_report)
            
            st.divider()
            
            # Download buttons
            col1, col2, col3 = st.columns([1, 1, 2])
            
            with col1:
                # Download as Markdown
                st.download_button(
                    label="📥 Download MD",
                    data=st.session_state.security_report,
                    file_name=f"security_report_{battle_id[:8]}.md",
                    mime="text/markdown",
                    use_container_width=True
                )
            
            with col2:
                # Download as PDF (convert markdown to HTML then PDF)
                try:
                    from reportlab.lib.pagesizes import letter
                    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
                    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                    from reportlab.lib.units import inch
                    from reportlab.lib.enums import TA_LEFT, TA_CENTER
                    import io
                    
                    # Create PDF
                    buffer = io.BytesIO()
                    doc = SimpleDocTemplate(buffer, pagesize=letter,
                                          rightMargin=72, leftMargin=72,
                                          topMargin=72, bottomMargin=18)
                    
                    # Container for the 'Flowable' objects
                    elements = []
                    
                    # Define styles
                    styles = getSampleStyleSheet()
                    title_style = ParagraphStyle(
                        'CustomTitle',
                        parent=styles['Heading1'],
                        fontSize=24,
                        textColor='#1f77b4',
                        spaceAfter=30,
                        alignment=TA_CENTER
                    )
                    
                    heading_style = ParagraphStyle(
                        'CustomHeading',
                        parent=styles['Heading2'],
                        fontSize=16,
                        textColor='#2c3e50',
                        spaceAfter=12,
                        spaceBefore=12
                    )
                    
                    # Parse markdown and convert to PDF elements
                    lines = st.session_state.security_report.split('\n')
                    
                    for line in lines:
                        if line.startswith('# '):
                            elements.append(Paragraph(line[2:], title_style))
                            elements.append(Spacer(1, 0.2*inch))
                        elif line.startswith('## '):
                            elements.append(Spacer(1, 0.1*inch))
                            elements.append(Paragraph(line[3:], heading_style))
                        elif line.startswith('### '):
                            elements.append(Paragraph(f"<b>{line[4:]}</b>", styles['Heading3']))
                        elif line.strip().startswith('- '):
                            elements.append(Paragraph(f"• {line.strip()[2:]}", styles['Normal']))
                        elif line.strip().startswith('* '):
                            elements.append(Paragraph(f"• {line.strip()[2:]}", styles['Normal']))
                        elif line.strip():
                            elements.append(Paragraph(line, styles['Normal']))
                            elements.append(Spacer(1, 0.1*inch))
                    
                    # Build PDF
                    doc.build(elements)
                    
                    # Get PDF data
                    pdf_data = buffer.getvalue()
                    buffer.close()
                    
                    st.download_button(
                        label="📥 Download PDF",
                        data=pdf_data,
                        file_name=f"security_report_{battle_id[:8]}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                except ImportError:
                    st.info("📄 PDF export requires reportlab library")
            
            with col3:
                if st.button("🔄 Regenerate Report", use_container_width=True):
                    del st.session_state.security_report
                    st.rerun()

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>🥋 Powered by Zero-Day Dojo | AI Security Testing Platform</p>
    <p>Red Team (Gemini) vs Blue Team (Gemini) | Reinforcement Learning Enabled</p>
</div>
""", unsafe_allow_html=True)
