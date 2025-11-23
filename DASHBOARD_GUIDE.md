# 📊 Zero-Day Dojo - Dashboard Guide

## Understanding the Two Dashboards

Zero-Day Dojo has **TWO separate dashboards** that serve different purposes:

---

## 🎮 Dashboard 1: Real-Time Battle UI (Port 8501)

**URL:** http://localhost:8501

### Purpose
Shows **LIVE AI security battles** where Red and Blue agents fight in real-time.

### What You See
- ✅ **Real battles** you start by clicking "Start Battle"
- ✅ **Live RL learning** - Q-values and weights update after each battle
- ✅ **Round-by-round timeline** - See each attack and defense
- ✅ **Attack commands** - Actual curl commands executed
- ✅ **Rewards** - Real rewards calculated from battle results
- ✅ **MongoDB data** - All data comes from actual battles stored in MongoDB

### Target Application
- **Flask vulnerable app** (built into Zero-Day Dojo)
- 4 vulnerabilities: SQL injection, XSS, directory traversal, auth bypass
- Runs in Docker containers during battles

### How to Use
1. Set number of rounds (1-5)
2. Click "🚀 Start Battle"
3. Watch Red and Blue agents battle
4. See RL learning charts update
5. View round details

### Data Source
- **LIVE** - Generated from actual battles
- **Dynamic** - Changes with each battle
- **Persistent** - Stored in MongoDB

---

## 🔒 Dashboard 2: Shadow Engineer Security Analysis (Port 8502)

**URL:** http://localhost:8502

### Purpose
Shows **STATIC security analysis** of the Shadow Engineer application (from GitHub).

### What You See
- ✅ **6 vulnerabilities** discovered in Shadow Engineer
- ✅ **AI-generated patches** with code examples
- ✅ **CVSS scores** and severity ratings
- ✅ **Exploit code** for each vulnerability
- ✅ **Patch effectiveness** metrics
- ✅ **RL learning simulation** (mock data showing how AI would learn)

### Target Application
- **Shadow Engineer** (AI Onboarding Copilot)
- Node.js + Express + AWS Bedrock
- Cloned from: https://github.com/kunaalvadgama007/ShadowEngineer-AWS-Hackathon-2025

### Vulnerabilities Found
1. 🔴 **CRITICAL:** Unrestricted File Upload (CVSS 9.8)
2. 🟠 **HIGH:** Missing Authentication (CVSS 7.5)
3. 🟠 **HIGH:** CORS Misconfiguration (CVSS 7.5)
4. 🟡 **MEDIUM:** Sensitive Data in Errors (CVSS 5.3)
5. 🟡 **MEDIUM:** No Rate Limiting (CVSS 5.3)
6. 🟢 **LOW:** Missing Security Headers (CVSS 3.1)

### How to Use
1. Browse through tabs: Overview, Vulnerabilities, Patches, Learning
2. Review vulnerability details
3. Copy AI-generated patch code
4. Apply patches to Shadow Engineer repository

### Data Source
- **STATIC** - Pre-analyzed security report
- **Fixed** - Doesn't change with battles
- **Educational** - Shows what a real security analysis looks like

---

## 🔄 Why Two Dashboards?

### Dashboard 1 (8501) - Interactive Testing
- **Purpose:** Run live security tests
- **Use Case:** Test your own applications
- **Data:** Real-time from battles
- **Target:** Any vulnerable app you configure

### Dashboard 2 (8502) - Security Report
- **Purpose:** View comprehensive security analysis
- **Use Case:** See example of AI-powered security testing
- **Data:** Static analysis report
- **Target:** Shadow Engineer (specific app)

---

## 📋 Quick Comparison

| Feature | Battle UI (8501) | Security UI (8502) |
|---------|------------------|-------------------|
| **Purpose** | Live battles | Security report |
| **Data** | Real-time | Static |
| **Target** | Flask app | Shadow Engineer |
| **Interactive** | Yes | No |
| **RL Learning** | Live updates | Mock simulation |
| **Battles** | You start them | Pre-analyzed |
| **Vulnerabilities** | 4 (Flask) | 6 (Shadow Engineer) |
| **Patches** | Generated live | Pre-generated |
| **Use Case** | Testing | Analysis review |

---

## 🎯 How to Use Both

### Scenario 1: Learning How It Works
1. **Start at Port 8502** - See what a complete security analysis looks like
2. **Review vulnerabilities** - Understand the types of issues found
3. **Check patches** - See AI-generated fixes
4. **Then go to Port 8501** - Run your own battles
5. **Compare** - See how live battles work vs static analysis

### Scenario 2: Testing Your Own App
1. **Go to Port 8501** - Start battles
2. **Watch RL learning** - See agents improve
3. **Review results** - Check attack success rates
4. **Use Port 8502** - As reference for what a full report looks like

### Scenario 3: Applying Patches to Shadow Engineer
1. **Go to Port 8502** - Review vulnerabilities
2. **Copy patch code** - From "Patches Applied" tab
3. **Apply to repository** - In your local Shadow Engineer clone
4. **Test** - Verify patches work
5. **Deploy** - Push to production

---

## 🔍 Understanding the Data Mismatch

### Why They Don't Match

**Port 8501 (Battle UI):**
- Shows battles against **Flask app**
- Attack types: `SQLI_LOGIN`, `XSS_PROFILE`, `TRAVERSAL_FILES`, `AUTH_BYPASS_ADMIN`
- Rewards: Based on actual attack success
- Q-values: Real learning from battles

**Port 8502 (Security UI):**
- Shows analysis of **Shadow Engineer (Node.js app)**
- Vulnerabilities: File upload, CORS, auth, rate limiting, etc.
- Patches: JavaScript/Node.js code
- Learning charts: Simulated to show how AI would learn

### This Is By Design!

The two dashboards demonstrate:
1. **How to run live tests** (Port 8501)
2. **What a security report looks like** (Port 8502)

---

## 💡 Pro Tips

### For Port 8501 (Battle UI)
- ✅ Start with 2-3 rounds for quick tests
- ✅ Run multiple battles to see RL improvement
- ✅ Check Q-values to see which attacks work best
- ✅ Monitor MongoDB to see persistent learning

### For Port 8502 (Security UI)
- ✅ Use as a template for your own security reports
- ✅ Copy patch code for real applications
- ✅ Study vulnerability descriptions
- ✅ Learn from exploit examples

---

## 🚀 Next Steps

### To Test Shadow Engineer Live
If you want to run **actual battles** against Shadow Engineer:

1. Build Shadow Engineer Docker image
2. Update orchestrator to use it as target
3. Configure attack types for Node.js
4. Run battles on Port 8501
5. Results will show in real-time

### To Analyze Your Own App
1. Create Dockerfile for your app
2. Add to docker-compose.yml
3. Configure vulnerabilities to test
4. Run battles on Port 8501
5. Generate security report like Port 8502

---

## 📚 Summary

**Port 8501 = LIVE BATTLES** 🎮
- Real-time AI testing
- Interactive
- Dynamic data
- Flask target app

**Port 8502 = SECURITY REPORT** 📊
- Static analysis
- Educational
- Fixed data
- Shadow Engineer target

**Both are valuable** - One shows the process, the other shows the result!

---

**Questions?**
- Port 8501 not working? Check if orchestrator is running
- Port 8502 showing old data? That's expected - it's a static report
- Want to test Shadow Engineer live? See "Next Steps" above

🥋 **Happy Security Testing!**
