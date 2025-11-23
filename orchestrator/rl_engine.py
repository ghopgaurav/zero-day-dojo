"""RL Engine - Bandit-style reinforcement learning"""
import random
import math

class RLEngine:
    """Lightweight RL engine using epsilon-greedy and softmax"""
    
    # Load actions from attack database
    def __init__(self, db):
        self.db = db
        self.red_policy = None
        self.blue_policy = None
        
        # Load attack IDs from database
        try:
            import json
            with open('/app/red_agent_attacks.json', 'r') as f:
                attacks = json.load(f)
                # Use top 10 most critical attacks as actions
                critical_attacks = [a for a in attacks if a.get('severity') == 'critical'][:5]
                high_attacks = [a for a in attacks if a.get('severity') == 'high'][:5]
                self.RED_ACTIONS = [a['id'] for a in (critical_attacks + high_attacks)]
                print(f"✅ Loaded {len(self.RED_ACTIONS)} attack actions from database: {self.RED_ACTIONS}")
        except Exception as e:
            print(f"⚠️  Could not load attack database, using defaults: {e}")
            self.RED_ACTIONS = ["SE-001", "SE-002", "SE-003", "SE-004", "SE-007"]
        
        # Blue actions remain the same (defense strategies)
        self.BLUE_ACTIONS = ["PARAM_SQL", "SANITIZE_PATH", "ESCAPE_HTML", "ADD_AUTH_MIDDLEWARE"]
    
    async def load_policies(self):
        """Load policies from database"""
        self.red_policy = await self.db.get_policy("red_policy")
        if not self.red_policy:
            self.red_policy = {
                "_id": "red_policy",
                "q_values": {action: 0.0 for action in self.RED_ACTIONS},
                "epsilon": 0.2,
                "alpha": 0.5
            }
            await self.db.save_policy(self.red_policy)
        
        self.blue_policy = await self.db.get_policy("blue_policy")
        if not self.blue_policy:
            self.blue_policy = {
                "_id": "blue_policy",
                "weights": {action: 1.0 for action in self.BLUE_ACTIONS},
                "temperature": 1.0,
                "alpha": 0.5
            }
            await self.db.save_policy(self.blue_policy)
    
    def select_red_action(self) -> str:
        """Epsilon-greedy action selection for Red agent"""
        if not self.red_policy:
            import asyncio
            asyncio.create_task(self.load_policies())
            return random.choice(self.RED_ACTIONS)
        
        epsilon = self.red_policy["epsilon"]
        q_values = self.red_policy["q_values"]
        
        if random.random() < epsilon:
            return random.choice(self.RED_ACTIONS)
        else:
            return max(q_values.items(), key=lambda x: x[1])[0]
    
    def select_blue_action(self) -> str:
        """Softmax action selection for Blue agent"""
        if not self.blue_policy:
            return random.choice(self.BLUE_ACTIONS)
        
        weights = self.blue_policy["weights"]
        temperature = self.blue_policy["temperature"]
        
        # Softmax
        exp_weights = {a: math.exp(w / temperature) for a, w in weights.items()}
        total = sum(exp_weights.values())
        probs = {a: w / total for a, w in exp_weights.items()}
        
        # Sample
        r = random.random()
        cumsum = 0.0
        for action, prob in probs.items():
            cumsum += prob
            if r <= cumsum:
                return action
        
        return self.BLUE_ACTIONS[-1]
    
    def update_red_policy(self, action: str, reward: float):
        """Update Red Q-values and save immediately to MongoDB"""
        if not self.red_policy:
            return
        
        # Initialize action if not in policy (handles new actions)
        if action not in self.red_policy["q_values"]:
            self.red_policy["q_values"][action] = 0.0
        
        alpha = self.red_policy["alpha"]
        q_old = self.red_policy["q_values"][action]
        q_new = q_old + alpha * (reward - q_old)
        self.red_policy["q_values"][action] = q_new
        
        print(f"📊 Red RL Update: Q({action}) = {q_old:.3f} → {q_new:.3f} (reward: {reward:.2f})")
        
        # Adaptive hyperparameter optimization
        self._optimize_red_hyperparameters(reward)
        
        # IMMEDIATE save to MongoDB
        import asyncio
        asyncio.create_task(self.db.save_policy(self.red_policy))
    
    def update_blue_policy(self, action: str, reward: float):
        """Update Blue weights and save immediately to MongoDB"""
        if not self.blue_policy:
            return
        
        # Initialize action if not in policy (handles new actions)
        if action not in self.blue_policy["weights"]:
            self.blue_policy["weights"][action] = 1.0
        
        alpha = self.blue_policy["alpha"]
        w_old = self.blue_policy["weights"][action]
        w_new = w_old + alpha * reward
        self.blue_policy["weights"][action] = max(0.1, w_new)  # Keep positive
        
        print(f"📊 Blue RL Update: W({action}) = {w_old:.3f} → {w_new:.3f} (reward: {reward:.2f})")
        
        # Adaptive hyperparameter optimization
        self._optimize_blue_hyperparameters(reward)
        
        # IMMEDIATE save to MongoDB
        import asyncio
        asyncio.create_task(self.db.save_policy(self.blue_policy))

    def _optimize_red_hyperparameters(self, reward: float):
        """Adaptive hyperparameter optimization for Red Team"""
        if not self.red_policy:
            return
        
        # Track performance history
        if "reward_history" not in self.red_policy:
            self.red_policy["reward_history"] = []
        
        self.red_policy["reward_history"].append(reward)
        
        # Keep only last 20 rewards for moving average
        if len(self.red_policy["reward_history"]) > 20:
            self.red_policy["reward_history"] = self.red_policy["reward_history"][-20:]
        
        # Only optimize after enough data
        if len(self.red_policy["reward_history"]) < 10:
            return
        
        avg_reward = sum(self.red_policy["reward_history"]) / len(self.red_policy["reward_history"])
        
        # Adaptive epsilon (exploration rate)
        # If doing well (avg_reward > 0.5), reduce exploration
        # If doing poorly (avg_reward < 0), increase exploration
        old_epsilon = self.red_policy["epsilon"]
        if avg_reward > 0.5:
            # Doing well, exploit more (reduce epsilon)
            self.red_policy["epsilon"] = max(0.05, old_epsilon * 0.95)
        elif avg_reward < 0:
            # Doing poorly, explore more (increase epsilon)
            self.red_policy["epsilon"] = min(0.4, old_epsilon * 1.05)
        
        # Adaptive learning rate (alpha)
        # Decrease alpha over time for stability (simulated annealing)
        if "update_count" not in self.red_policy:
            self.red_policy["update_count"] = 0
        self.red_policy["update_count"] += 1
        
        # Decay alpha slowly: alpha = alpha_0 / (1 + decay * updates)
        alpha_0 = 0.5
        decay = 0.001
        self.red_policy["alpha"] = alpha_0 / (1 + decay * self.red_policy["update_count"])
        self.red_policy["alpha"] = max(0.1, self.red_policy["alpha"])  # Min 0.1
        
        if old_epsilon != self.red_policy["epsilon"]:
            print(f"🎛️  Red Hyperparameter: ε = {old_epsilon:.3f} → {self.red_policy['epsilon']:.3f} (avg_reward: {avg_reward:.2f})")
    
    def _optimize_blue_hyperparameters(self, reward: float):
        """Adaptive hyperparameter optimization for Blue Team"""
        if not self.blue_policy:
            return
        
        # Track performance history
        if "reward_history" not in self.blue_policy:
            self.blue_policy["reward_history"] = []
        
        self.blue_policy["reward_history"].append(reward)
        
        # Keep only last 20 rewards
        if len(self.blue_policy["reward_history"]) > 20:
            self.blue_policy["reward_history"] = self.blue_policy["reward_history"][-20:]
        
        # Only optimize after enough data
        if len(self.blue_policy["reward_history"]) < 10:
            return
        
        avg_reward = sum(self.blue_policy["reward_history"]) / len(self.blue_policy["reward_history"])
        
        # Adaptive temperature (exploration in softmax)
        # If doing well (avg_reward > 0.7), reduce temperature (more deterministic)
        # If doing poorly (avg_reward < 0.3), increase temperature (more exploration)
        old_temp = self.blue_policy["temperature"]
        if avg_reward > 0.7:
            # Doing well, be more deterministic
            self.blue_policy["temperature"] = max(0.5, old_temp * 0.95)
        elif avg_reward < 0.3:
            # Doing poorly, explore more
            self.blue_policy["temperature"] = min(2.0, old_temp * 1.05)
        
        # Adaptive learning rate (alpha)
        if "update_count" not in self.blue_policy:
            self.blue_policy["update_count"] = 0
        self.blue_policy["update_count"] += 1
        
        # Decay alpha slowly
        alpha_0 = 0.5
        decay = 0.001
        self.blue_policy["alpha"] = alpha_0 / (1 + decay * self.blue_policy["update_count"])
        self.blue_policy["alpha"] = max(0.1, self.blue_policy["alpha"])
        
        if old_temp != self.blue_policy["temperature"]:
            print(f"🎛️  Blue Hyperparameter: T = {old_temp:.3f} → {self.blue_policy['temperature']:.3f} (avg_reward: {avg_reward:.2f})")
