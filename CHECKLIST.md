# Zero-Day Dojo - Setup & Verification Checklist

Use this checklist to ensure your Zero-Day Dojo installation is complete and working correctly.

## Pre-Installation Checklist

### System Requirements
- [ ] macOS, Linux, or Windows with WSL2
- [ ] 4GB+ RAM available for Docker
- [ ] 20GB+ free disk space
- [ ] Internet connection for Docker images and Gemini API

### Software Prerequisites
- [ ] Docker Desktop installed
- [ ] Docker Desktop is running
- [ ] Docker Compose installed (usually comes with Docker Desktop)
- [ ] Git installed (if cloning from repository)
- [ ] Terminal/command line access

### API Keys
- [ ] Gemini API key obtained from https://makersuite.google.com/app/apikey
- [ ] API key saved securely (will add to .env file)

## Installation Checklist

### 1. Project Setup
- [ ] Repository cloned or files extracted
- [ ] Changed directory to project root: `cd zero-day-dojo`
- [ ] Verified project structure with: `ls -la`
- [ ] All directories present: `target_app/`, `mcp_service/`, `orchestrator/`, `ui/`, `docker/`, `scripts/`

### 2. Configuration
- [ ] Copied `.env.example` to `.env`: `cp .env.example .env`
- [ ] Edited `.env` file
- [ ] Added `GEMINI_API_KEY=your_actual_key_here`
- [ ] Saved `.env` file
- [ ] Verified `.env` is not tracked by git: `git status` (should not show .env)

### 3. Build Target Application
- [ ] Built target app image: `docker build -f docker/Dockerfile.target -t dojo-target .`
- [ ] Build completed successfully (no errors)
- [ ] Verified image exists: `docker images | grep dojo-target`

### 4. Verification Script
- [ ] Made script executable: `chmod +x verify_setup.sh`
- [ ] Ran verification: `./verify_setup.sh`
- [ ] All checks passed ✅
- [ ] No critical errors ❌

## First Run Checklist

### 5. Start Services
- [ ] Started all services: `docker-compose up -d` or `make start`
- [ ] Waited 30 seconds for services to initialize
- [ ] Checked service status: `docker-compose ps`
- [ ] All services show "Up" status:
  - [ ] dojo-mongodb
  - [ ] dojo-mcp
  - [ ] dojo-orchestrator
  - [ ] dojo-ui

### 6. Service Health Checks
- [ ] MongoDB accessible: `docker exec dojo-mongodb mongosh --eval "db.version()"`
- [ ] MCP Service healthy: `curl http://localhost:8001/health`
- [ ] Orchestrator healthy: `curl http://localhost:8000/health`
- [ ] UI accessible: `curl http://localhost:8501`

### 7. UI Access
- [ ] Opened browser to http://localhost:8501
- [ ] Streamlit UI loaded successfully
- [ ] No connection errors
- [ ] Sidebar controls visible
- [ ] "Start Battle" button present

## First Battle Checklist

### 8. Run First Battle
- [ ] Set number of rounds to 3
- [ ] Clicked "Start Battle" button
- [ ] Battle started (no errors)
- [ ] Battle ID displayed
- [ ] Status shows "running" or "complete"

### 9. Verify Battle Results
- [ ] Round timeline displayed
- [ ] Each round shows:
  - [ ] Red Team attack information
  - [ ] Attack command visible
  - [ ] Attack output shown
  - [ ] Red reward calculated
  - [ ] Blue Team defense information (if attack succeeded)
  - [ ] Patch summary (if applicable)
  - [ ] Blue reward calculated

### 10. Verify RL Learning
- [ ] RL Learning State section visible
- [ ] Red Agent Q-Values chart displayed
- [ ] Blue Agent Weights chart displayed
- [ ] Values are non-zero
- [ ] Charts update after battles

## Functionality Checklist

### 11. Test Vulnerabilities (Optional)
- [ ] Ran test script: `./test_system.sh`
- [ ] SQL Injection test succeeded
- [ ] Directory Traversal test succeeded
- [ ] XSS test succeeded
- [ ] Auth Bypass test succeeded

### 12. Test Multiple Battles
- [ ] Started second battle
- [ ] RL values changed from first battle
- [ ] MongoDB persisted data between battles
- [ ] System learned from previous battles

### 13. Test API Endpoints (Optional)
- [ ] Ran API test: `./scripts/test_api.sh`
- [ ] All endpoints responded
- [ ] Battle creation worked
- [ ] Status retrieval worked
- [ ] Round logs retrieved
- [ ] RL state retrieved

## MongoDB Verification Checklist

### 14. Database Inspection
- [ ] Connected to MongoDB: `docker exec -it dojo-mongodb mongosh`
- [ ] Switched to database: `use zeroday_dojo`
- [ ] Checked collections: `show collections`
- [ ] Verified collections exist:
  - [ ] rl_policies
  - [ ] battles
  - [ ] battle_rounds
- [ ] Viewed policies: `db.rl_policies.find().pretty()`
- [ ] Viewed battles: `db.battles.find().pretty()`
- [ ] Viewed rounds: `db.battle_rounds.find().pretty()`

## Troubleshooting Checklist

### If Services Won't Start
- [ ] Checked Docker is running: `docker info`
- [ ] Checked ports not in use: `lsof -i :8501` (and :8000, :8001, :27017)
- [ ] Viewed logs: `docker-compose logs`
- [ ] Restarted services: `docker-compose restart`
- [ ] Rebuilt if needed: `docker-compose build`

### If Battle Fails
- [ ] Checked orchestrator logs: `docker-compose logs orchestrator`
- [ ] Checked MCP service logs: `docker-compose logs mcp_service`
- [ ] Verified Gemini API key is correct
- [ ] Checked API key has quota remaining
- [ ] Verified target image exists: `docker images | grep dojo-target`

### If UI Not Loading
- [ ] Checked UI logs: `docker-compose logs ui`
- [ ] Verified orchestrator is running: `curl http://localhost:8000/health`
- [ ] Cleared browser cache
- [ ] Tried different browser
- [ ] Checked firewall settings

### If MongoDB Issues
- [ ] Checked MongoDB logs: `docker-compose logs mongodb`
- [ ] Verified MongoDB is running: `docker-compose ps mongodb`
- [ ] Restarted MongoDB: `docker-compose restart mongodb`
- [ ] Checked disk space: `df -h`

## Performance Checklist

### 15. Resource Usage
- [ ] Checked Docker stats: `docker stats`
- [ ] Memory usage reasonable (<4GB total)
- [ ] CPU usage reasonable (<50% average)
- [ ] No containers constantly restarting
- [ ] Disk space sufficient

### 16. Battle Performance
- [ ] Battle completes in reasonable time (~1-2 minutes for 3 rounds)
- [ ] No timeouts
- [ ] No hanging processes
- [ ] Containers clean up properly

## Security Checklist

### 17. Security Verification
- [ ] `.env` file not committed to git
- [ ] API keys not exposed in logs
- [ ] Containers run as non-root (where applicable)
- [ ] No privileged containers
- [ ] Ports only exposed to localhost (not 0.0.0.0 in production)
- [ ] MongoDB not exposed externally

## Documentation Checklist

### 18. Documentation Review
- [ ] Read START_HERE.md
- [ ] Read QUICKSTART.md
- [ ] Reviewed README.md
- [ ] Understand architecture from ARCHITECTURE.md
- [ ] Know how to extend from CONTRIBUTING.md
- [ ] Understand deployment from DEPLOYMENT.md

## Advanced Checklist (Optional)

### 19. Customization
- [ ] Added new vulnerability (if desired)
- [ ] Modified RL parameters (if desired)
- [ ] Improved Gemini prompts (if desired)
- [ ] Added custom attack types (if desired)

### 20. Production Preparation (If Deploying)
- [ ] Reviewed DEPLOYMENT.md
- [ ] Configured MongoDB authentication
- [ ] Set up HTTPS/TLS
- [ ] Configured firewall rules
- [ ] Set up monitoring
- [ ] Configured backups
- [ ] Set resource limits
- [ ] Tested disaster recovery

## Final Verification

### 21. Complete System Test
- [ ] All services running
- [ ] Can start battles successfully
- [ ] Battles complete without errors
- [ ] RL learning visible
- [ ] Data persists in MongoDB
- [ ] UI responsive and functional
- [ ] Logs show no critical errors
- [ ] System stable over multiple battles

## Success Criteria

You can consider your installation successful if:

✅ All services start without errors
✅ UI loads at http://localhost:8501
✅ Battles complete successfully
✅ Red attacks execute and get rewards
✅ Blue patches generate and get rewards
✅ RL charts show changing values
✅ MongoDB stores battle history
✅ System is stable over multiple battles

## Next Steps After Successful Setup

1. [ ] Run multiple battles to see RL learning
2. [ ] Experiment with different round counts
3. [ ] Review battle logs in MongoDB
4. [ ] Try adding new vulnerabilities
5. [ ] Tune RL parameters
6. [ ] Share results with team
7. [ ] Consider production deployment

## Getting Help

If you encounter issues:

1. **Check logs**: `docker-compose logs -f`
2. **Run verification**: `./verify_setup.sh`
3. **Test system**: `./test_system.sh`
4. **Review documentation**: See START_HERE.md
5. **Check GitHub issues**: Search for similar problems
6. **Open new issue**: Provide logs and error messages

## Maintenance Checklist

### Regular Maintenance
- [ ] Update Docker images: `docker-compose pull`
- [ ] Clean old containers: `docker system prune`
- [ ] Backup MongoDB: See DEPLOYMENT.md
- [ ] Check disk space: `df -h`
- [ ] Review logs for errors
- [ ] Update Gemini API key if expired

---

## Checklist Summary

**Total Items**: 100+
**Critical Items**: ~30
**Optional Items**: ~20

**Estimated Time**:
- Initial setup: 10-15 minutes
- First battle: 2-3 minutes
- Full verification: 30-45 minutes

**Status Tracking**:
- [ ] Not started
- [x] Completed
- [~] In progress
- [!] Issue found

Good luck with your Zero-Day Dojo setup! 🥋
