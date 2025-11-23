"""MongoDB database interface"""
from motor.motor_asyncio import AsyncIOMotorClient
import os
from typing import Optional

MONGO_URL = os.getenv("MONGO_URL", "mongodb://mongodb:27017")
DB_NAME = "zeroday_dojo"

class Database:
    """Database interface for RL policies and battle logs"""
    
    def __init__(self):
        self.client = AsyncIOMotorClient(MONGO_URL)
        self.db = self.client[DB_NAME]
        self.policies = self.db.rl_policies
        self.rounds = self.db.battle_rounds
        self.battles = self.db.battles
    
    async def get_policy(self, policy_id: str) -> Optional[dict]:
        """Get RL policy by ID"""
        policy = await self.policies.find_one({"_id": policy_id})
        if policy:
            # Convert _id to string or just use the policy_id we already have
            policy['_id'] = policy_id
        return policy
    
    async def save_policy(self, policy: dict):
        """Save or update RL policy"""
        await self.policies.replace_one(
            {"_id": policy["_id"]},
            policy,
            upsert=True
        )
    
    async def init_battle(self, battle_id: str, total_rounds: int):
        """Initialize a new battle"""
        await self.battles.insert_one({
            "_id": battle_id,
            "status": "running",
            "current_round": 0,
            "total_rounds": total_rounds
        })
    
    async def get_battle(self, battle_id: str) -> Optional[dict]:
        """Get battle by ID"""
        return await self.battles.find_one({"_id": battle_id})
    
    async def save_round(self, round_data: dict):
        """Save battle round data"""
        result = await self.rounds.insert_one(round_data)
        
        # Update battle status
        await self.battles.update_one(
            {"_id": round_data["battle_id"]},
            {"$set": {"current_round": round_data["round"]}}
        )
        
        return str(result.inserted_id)
    
    async def get_rounds(self, battle_id: str) -> list:
        """Get all rounds for a battle"""
        cursor = self.rounds.find({"battle_id": battle_id}, {"_id": 0}).sort("round", 1)
        rounds = await cursor.to_list(length=100)
        return rounds
    
    async def get_previous_rounds_context(self, battle_id: str, current_round: int) -> list:
        """Get context from previous rounds for the current battle"""
        cursor = self.rounds.find(
            {"battle_id": battle_id, "round": {"$lt": current_round}},
            {"_id": 0}
        ).sort("round", 1)
        previous_rounds = await cursor.to_list(length=100)
        return previous_rounds
    
    async def get_all_battles(self) -> list:
        """Get all battles"""
        cursor = self.battles.find({}, {"_id": 1, "status": 1, "total_rounds": 1, "current_round": 1})
        battles = await cursor.to_list(length=100)
        # Convert _id to battle_id for easier handling
        for battle in battles:
            battle['battle_id'] = battle.pop('_id')
        return battles
