"""Streamlit UI for Zero-Day Dojo"""
import streamlit as st
import requests
import time
import json

ORCHESTRATOR_URL = "http://orchestrator:8000"

st.set_page_config(page_title="Zero-Day Dojo", layout="wide")

st.title("🥋 Zero-Day Dojo")
st.markdown("**Autonomous AI Security Engine** - Red vs Blue Team Battle")

# Sidebar controls
with st.sidebar:
    st.header("Battle Controls")
    rounds = st.number_input("Number of Rounds", min_value=1, max_value=10, value=3)
    
    if st.button("🚀 Start Battle", type="primary", use_container_width=True):
        with st.spinner(f"🔥 Running {rounds} rounds... This may take a minute..."):
            try:
                response = requests.post(
                    f"{ORCHESTRATOR_URL}/api/start_battle",
                    json={"rounds": rounds},
                    timeout=300
                )
                if response.status_code == 200:
                    result = response.json()
                    st.session_state.battle_id = result["battle_id"]
                    st.session_state.just_completed = True
                    st.success(f"✅ Battle Complete! ID: {result['battle_id'][:8]}")
                    st.balloons()
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error(f"❌ Failed to start battle: {response.text}")
            except requests.exceptions.Timeout:
                st.error("⏱️ Battle timed out. Try fewer rounds.")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    st.divider()
    
    if "battle_id" in st.session_state:
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.rerun()
        
        if st.button("🆕 New Battle", use_container_width=True):
            del st.session_state.battle_id
            if "just_completed" in st.session_state:
                del st.session_state.just_completed
            st.rerun()
    
    st.divider()
    st.caption("🔗 **Other Dashboards:**")
    st.caption("• Security Analysis: [localhost:8502](http://localhost:8502)")
    st.caption("• API Docs: [localhost:8000/docs](http://localhost:8000/docs)")

# Main content
if "battle_id" in st.session_state:
    battle_id = st.session_state.battle_id
    
    try:
        # Get battle status
        status_response = requests.get(
            f"{ORCHESTRATOR_URL}/api/battle_status",
            params={"battle_id": battle_id},
            timeout=5
        )
        
        if status_response.status_code != 200:
            st.error(f"Failed to get battle status: {status_response.status_code}")
            del st.session_state.battle_id
            st.rerun()
        
        battle_status = status_response.json()
        
        # Get rounds
        rounds_response = requests.get(
            f"{ORCHESTRATOR_URL}/api/round_log",
            params={"battle_id": battle_id},
            timeout=5
        )
        
        if rounds_response.status_code != 200:
            st.warning("Battle completed but round data unavailable")
            rounds_data = []
        else:
            try:
                rounds_data = rounds_response.json().get("rounds", [])
            except:
                rounds_data = []
        
        # Display status
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Battle ID", battle_id[:8])
        with col2:
            st.metric("Status", battle_status.get("status", "unknown"))
        with col3:
            st.metric("Rounds", f"{battle_status.get('current_round', 0)}/{battle_status.get('total_rounds', 0)}")
        
        st.divider()
        
        # Display rounds
        st.header("⚔️ Battle Timeline")
        
        if not rounds_data:
            st.warning("No round data available yet. Battle may still be running...")
        else:
            # Show completion message if just finished
            if st.session_state.get("just_completed", False):
                st.success(f"🎉 Battle completed with {len(rounds_data)} rounds!")
                st.session_state.just_completed = False
            
            for round_data in rounds_data:
                round_num = round_data['round']
                red_reward = round_data['red_reward']
                
                # Determine round outcome
                if red_reward > 0.5:
                    outcome = "🔴 Red Team Won"
                    outcome_color = "red"
                elif red_reward < 0:
                    outcome = "🔵 Blue Team Won"
                    outcome_color = "blue"
                else:
                    outcome = "⚪ Draw"
                    outcome_color = "gray"
                
                with st.expander(f"**Round {round_num}** - {outcome}", expanded=(round_num == len(rounds_data))):
                    col_red, col_blue = st.columns(2)
                    
                    with col_red:
                        st.markdown("### 🔴 Red Team Attack")
                        st.write(f"**Attack Type:** `{round_data['red_action']}`")
                        st.metric("Reward", f"{round_data['red_reward']:.2f}", 
                                 delta="Success" if red_reward > 0.5 else "Failed")
                        
                        with st.container(border=True):
                            st.caption("Attack Command:")
                            st.code(round_data['attack_command'], language="bash")
                        
                        result = round_data.get('attack_result', {})
                        if result.get('stdout'):
                            with st.container(border=True):
                                st.caption("Attack Output:")
                                st.text(result['stdout'][:300])
                        
                        if result.get('exit_code', 0) != 0:
                            st.error(f"Exit code: {result.get('exit_code')}")
                    
                    with col_blue:
                        st.markdown("### 🔵 Blue Team Defense")
                        if round_data.get('blue_action'):
                            st.write(f"**Defense Strategy:** `{round_data['blue_action']}`")
                            st.metric("Reward", f"{round_data['blue_reward']:.2f}",
                                     delta="Effective" if round_data['blue_reward'] > 0.5 else "Ineffective")
                            
                            with st.container(border=True):
                                st.caption("Patch Applied:")
                                st.info(round_data.get('patch_summary', 'No details'))
                        else:
                            st.write("*Attack failed - no patch needed*")
                            st.caption("Blue team didn't need to respond")
                    
                    # Show timestamp
                    st.caption(f"⏰ {round_data.get('timestamp', 'N/A')}")
        
        st.divider()
        
        # RL Visualization
        st.header("🧠 RL Learning State")
        
        rl_response = requests.get(f"{ORCHESTRATOR_URL}/api/rl_state")
        rl_state = rl_response.json()
        
        col_red_rl, col_blue_rl = st.columns(2)
        
        with col_red_rl:
            st.subheader("Red Agent Q-Values")
            red_policy = rl_state.get("red_policy", {})
            q_values = red_policy.get("q_values", {})
            st.bar_chart(q_values)
        
        with col_blue_rl:
            st.subheader("Blue Agent Weights")
            blue_policy = rl_state.get("blue_policy", {})
            weights = blue_policy.get("weights", {})
            st.bar_chart(weights)
    
    except requests.exceptions.RequestException as e:
        st.error(f"Connection error: {str(e)}")
        st.info("Make sure the orchestrator is running at http://orchestrator:8000")
        if st.button("Clear Battle ID"):
            del st.session_state.battle_id
            st.rerun()
    except Exception as e:
        st.error(f"Error loading battle data: {str(e)}")
        if st.button("Clear Battle ID and Retry"):
            del st.session_state.battle_id
            st.rerun()

else:
    # Welcome screen
    st.markdown("""
    <div style="text-align: center; padding: 2rem;">
        <h2>👈 Start a battle using the sidebar controls</h2>
        <p style="font-size: 1.2rem; color: #666;">Select number of rounds and click "Start Battle"</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🎯 How It Works")
        st.markdown("""
        1. **🤖 Red Team Agent** (Gemini 2.5 Flash)
           - Generates creative attacks
           - Learns from previous rounds
           - Adapts strategy based on defenses
        
        2. **🛡️ Blue Team Agent** (Gemini 2.5 Flash)
           - Analyzes vulnerabilities
           - Generates security patches
           - Applies fixes to code
        
        3. **🧠 RL Engine**
           - Tracks success rates
           - Updates Q-values
           - Optimizes strategies
        
        4. **💾 MongoDB Atlas**
           - Persists all battle data
           - Stores round context
           - Enables learning across battles
        """)
    
    with col2:
        st.markdown("### ⚔️ Attack Types")
        st.markdown("""
        **SQLI_LOGIN**
        - SQL Injection on `/login`
        - Bypass authentication
        - Severity: 🔴 Critical
        
        **TRAVERSAL_FILES**
        - Directory Traversal on `/files`
        - Read sensitive files
        - Severity: 🟠 High
        
        **XSS_PROFILE**
        - Cross-Site Scripting on `/profile`
        - Inject malicious scripts
        - Severity: 🟡 Medium
        
        **AUTH_BYPASS_ADMIN**
        - Access `/admin` without auth
        - Broken access control
        - Severity: 🔴 Critical
        """)
    
    st.divider()
    
    col_a, col_b, col_c = st.columns(3)
    
    with col_a:
        st.info("**🎮 This Dashboard (8501)**\n\nReal-time AI battles with RL learning")
    
    with col_b:
        st.info("**🔒 Security Analysis (8502)**\n\nShadow Engineer vulnerability report")
    
    with col_c:
        st.info("**📚 API Docs (8000/docs)**\n\nFull API documentation")
