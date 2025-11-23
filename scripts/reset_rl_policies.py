#!/usr/bin/env python3
"""Reset RL policies to use new Shadow Engineer attack IDs"""
import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient

async def reset_policies():
    """Delete old policies so they get recreated with new attack IDs"""
    
    # Get MongoDB connection
    mongo_uri = os.getenv("MONGODB_URI", "mongodb://mongodb:27017")
    client = AsyncIOMotorClient(mongo_uri)
    db = client["zerodaydojo"]
    
    print("🔄 Resetting RL policies...")
    
    # Delete old policies
    result1 = await db.policies.delete_one({"_id": "red_policy"})
    result2 = await db.policies.delete_one({"_id": "blue_policy"})
    
    print(f"✅ Deleted red_policy: {result1.deleted_count} document(s)")
    print(f"✅ Deleted blue_policy: {result2.deleted_count} document(s)")
    print("✅ Policies will be recreated with new Shadow Engineer attack IDs on next battle")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(reset_policies())
