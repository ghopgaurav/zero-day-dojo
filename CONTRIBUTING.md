# Contributing to Zero-Day Dojo

Thanks for your interest in contributing! This guide will help you add new features.

## Adding New Vulnerabilities

### 1. Add Vulnerability to Target App

Edit `target_app/app.py`:

```python
@app.route('/new-endpoint', methods=['GET'])
def new_vulnerability():
    # Add your vulnerable code here
    user_input = request.args.get('param')
    # VULNERABLE: Some security issue
    return dangerous_operation(user_input)
```

### 2. Add Attack Type to RL Engine

Edit `orchestrator/rl_engine.py`:

```python
class RLEngine:
    RED_ACTIONS = [
        "SQLI_LOGIN",
        "TRAVERSAL_FILES",
        "XSS_PROFILE",
        "AUTH_BYPASS_ADMIN",
        "NEW_ATTACK_TYPE"  # Add here
    ]
```

### 3. Add Attack Template to Red Agent

Edit `orchestrator/gemini_agents.py`:

```python
templates = {
    # ... existing templates ...
    "NEW_ATTACK_TYPE": {
        "description": "Description of the attack",
        "command": f"curl -s '{base_url}/new-endpoint?param=malicious'",
        "success_indicator": "success_string"
    }
}
```

### 4. Add Patch Strategy to Blue Agent

Edit `orchestrator/rl_engine.py`:

```python
class RLEngine:
    BLUE_ACTIONS = [
        "PARAM_SQL",
        "SANITIZE_PATH",
        "ESCAPE_HTML",
        "ADD_AUTH_MIDDLEWARE",
        "NEW_PATCH_STRATEGY"  # Add here
    ]
```

Edit `orchestrator/gemini_agents.py`:

```python
def _fallback_patch(self, strategy: str, file_content: str) -> dict:
    # ... existing patches ...
    elif strategy == "NEW_PATCH_STRATEGY":
        patched = file_content.replace(
            'vulnerable_code',
            'secure_code'
        )
        summary = "Description of patch"
```

### 5. Rebuild and Test

```bash
# Rebuild target app
docker build -f docker/Dockerfile.target -t dojo-target .

# Restart services
docker-compose restart orchestrator

# Run a battle to test
```

## Improving RL Algorithms

### Adjusting Parameters

Edit `orchestrator/rl_engine.py`:

```python
# Red Agent
"epsilon": 0.2,  # Exploration rate (0-1)
"alpha": 0.5,    # Learning rate (0-1)

# Blue Agent
"temperature": 1.0,  # Softmax temperature
"alpha": 0.5,        # Learning rate (0-1)
```

### Implementing Advanced RL

Replace bandit algorithms with:
- Deep Q-Networks (DQN)
- Proximal Policy Optimization (PPO)
- Actor-Critic methods

## Enhancing Gemini Prompts

### Red Agent Prompts

Edit `orchestrator/gemini_agents.py` in `RedAgent.generate_attack()`:

```python
prompt = f"""You are an expert Red Team security researcher...

[Add more context, examples, or constraints]

Return JSON with:
- description: detailed attack explanation
- command: executable command
- success_indicator: what to look for
"""
```

### Blue Agent Prompts

Edit `orchestrator/gemini_agents.py` in `BlueAgent.generate_patch()`:

```python
prompt = f"""You are an expert Blue Team security engineer...

[Add more context about secure coding practices]

Return JSON with:
- strategy: patch strategy name
- patched_content: full fixed code
- summary: explanation of changes
"""
```

## Adding GitHub Integration

### 1. Create Webhook Endpoint

Edit `orchestrator/main.py`:

```python
@app.post("/api/github_webhook")
async def github_webhook(payload: dict):
    """Handle GitHub PR webhook"""
    repo_url = payload["repository"]["clone_url"]
    branch = payload["pull_request"]["head"]["ref"]
    
    # Clone repo
    battle_id = str(uuid.uuid4())
    workspace = f"/workspaces/battles/{battle_id}/repo"
    subprocess.run(["git", "clone", "--depth=1", "--branch", branch, repo_url, workspace])
    
    # Build and run battle
    # ...
```

### 2. Configure GitHub Webhook

In your GitHub repo:
1. Settings → Webhooks → Add webhook
2. Payload URL: `http://your-server:8000/api/github_webhook`
3. Content type: `application/json`
4. Events: Pull requests

### 3. Post Results Back

```python
async def post_pr_comment(repo, pr_number, comment):
    """Post battle results to PR"""
    # Use GitHub API to post comment
    pass
```

## Testing

### Unit Tests

Create `tests/test_rl_engine.py`:

```python
import pytest
from orchestrator.rl_engine import RLEngine

def test_red_action_selection():
    engine = RLEngine(mock_db)
    action = engine.select_red_action()
    assert action in engine.RED_ACTIONS
```

### Integration Tests

Create `tests/test_battle.py`:

```python
import pytest
import httpx

@pytest.mark.asyncio
async def test_full_battle():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/start_battle",
            json={"rounds": 1}
        )
        assert response.status_code == 200
```

## Code Style

- Use Black for Python formatting: `black .`
- Use type hints where possible
- Add docstrings to functions
- Keep functions small and focused

## Documentation

When adding features:
1. Update README.md with new capabilities
2. Update ARCHITECTURE.md with design changes
3. Add examples to QUICKSTART.md
4. Update this CONTRIBUTING.md

## Pull Request Process

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-attack`
3. Make your changes
4. Test thoroughly
5. Commit with clear messages
6. Push and create PR
7. Describe changes and testing done

## Questions?

Open an issue or discussion on GitHub!
