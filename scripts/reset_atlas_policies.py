#!/usr/bin/env python3
"""Reset RL policies in MongoDB Atlas"""
import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient

async def reset_policies():
    """Delete old policies from Atlas so they get recreated with new attack IDs"""
    
    # Get MongoDB Atlas connection
    mongo_uri = os.getenv("MONGO_URL")
    if not mongo_uri:
        print("❌ MONGO_URL not set in environment")
        return
    
    client = AsyncIOMotorClient(mongo_uri)
    db = client["zeroday_dojo"]
    
    print("🔄 Resetting RL policies in MongoDB Atlas...")
    
    # Delete old policies
    result1 = await db.policies.delete_one({"_id": "red_policy"})
    result2 = await db.policies.delete_one({"_id": "blue_policy"})
    
    print(f"✅ Deleted red_policy: {result1.deleted_count} document(s)")
    print(f"✅ Deleted blue_policy: {result2.deleted_count} document(s)")
    print("✅ Policies will be recreated with Shadow Engineer attack IDs (SE-001, SE-002, etc.) on next battle")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(reset_policies())
