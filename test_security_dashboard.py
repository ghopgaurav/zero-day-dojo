#!/usr/bin/env python3
"""Test script to verify the security dashboard is showing real patches"""

import requests
import json

ORCHESTRATOR_URL = "http://localhost:8000"

def test_patch_data():
    """Test that we can fetch patch data from the orchestrator"""
    print("🔍 Testing Security Dashboard Data Flow\n")
    
    # 1. Get battles
    print("1️⃣ Fetching battles...")
    battles_response = requests.get(f"{ORCHESTRATOR_URL}/api/battles")
    battles = battles_response.json().get("battles", [])
    print(f"   Found {len(battles)} battles")
    
    if not battles:
        print("   ❌ No battles found!")
        return
    
    # 2. Get the most recent battle
    battle_id = battles[0].get("battle_id")
    print(f"   Most recent battle: {battle_id[:8]}...")
    
    # 3. Get round log for this battle
    print(f"\n2️⃣ Fetching round log for battle {battle_id[:8]}...")
    round_response = requests.get(f"{ORCHESTRATOR_URL}/api/round_log?battle_id={battle_id}")
    
    if round_response.status_code != 200:
        print(f"   ❌ Failed to fetch round log: {round_response.status_code}")
        return
    
    round_data = round_response.json()
    rounds = round_data.get("rounds", [])
    print(f"   Found {len(rounds)} rounds")
    
    # 4. Check for patches
    print(f"\n3️⃣ Checking for AI-generated patches...")
    patches_found = 0
    
    for round_info in rounds:
        round_num = round_info.get("round")
        patch_summary = round_info.get("patch_summary", "")
        blue_action = round_info.get("blue_action")
        
        if patch_summary and patch_summary != "No patch needed":
            patches_found += 1
            print(f"\n   ✅ Round {round_num}: {blue_action}")
            print(f"      Patch: {patch_summary[:100]}...")
            
            # Check if verified
            if "✅ VERIFIED" in patch_summary:
                print(f"      Status: ✅ VERIFIED - Attack blocked!")
            elif "❌ FAILED" in patch_summary:
                print(f"      Status: ❌ FAILED - Attack still works")
            else:
                print(f"      Status: ⚠️ Unknown verification status")
    
    print(f"\n📊 Summary:")
    print(f"   Total rounds: {len(rounds)}")
    print(f"   Patches generated: {patches_found}")
    
    if patches_found > 0:
        print(f"\n✅ SUCCESS: Real patches are available!")
        print(f"   The security dashboard at http://localhost:8502 should display these patches.")
    else:
        print(f"\n⚠️ WARNING: No patches found in the most recent battle.")

if __name__ == "__main__":
    try:
        test_patch_data()
    except Exception as e:
        print(f"❌ Error: {e}")
