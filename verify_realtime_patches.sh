#!/bin/bash

echo "🔍 VERIFYING REAL-TIME PATCH SYSTEM"
echo "===================================="
echo ""

# 1. Start a new battle
echo "1️⃣ Starting a fresh battle..."
BATTLE_RESPONSE=$(curl -s -X POST http://localhost:8000/api/start_battle \
  -H "Content-Type: application/json" \
  -d '{"total_rounds": 2}')

# Check if response is valid JSON
if echo "$BATTLE_RESPONSE" | jq empty 2>/dev/null; then
    BATTLE_ID=$(echo $BATTLE_RESPONSE | jq -r '.battle_id')
    echo "   ✅ Battle started: $BATTLE_ID"
else
    echo "   ❌ Failed to start battle"
    echo "   Response: $BATTLE_RESPONSE"
    exit 1
fi
echo ""

# 2. Check for patches in the battle
echo "2️⃣ Checking for AI-generated patches..."
PATCHES=$(curl -s "http://localhost:8000/api/round_log?battle_id=$BATTLE_ID" | \
  jq '.rounds[] | select(.patch_summary != "No patch needed")')

PATCH_COUNT=$(echo "$PATCHES" | jq -s 'length')
echo "   Found $PATCH_COUNT patches"
echo ""

# 3. Display patch details
echo "3️⃣ Patch Details:"
echo "$PATCHES" | jq -r '. | "
   Round \(.round): \(.blue_action)
   Attack: \(.red_action)
   Reward: \(.blue_reward)
   Summary: \(.patch_summary[:200])...
"'
echo ""

# 4. Verify security dashboard can access the data
echo "4️⃣ Verifying Security Dashboard..."
DASHBOARD_STATUS=$(curl -s http://localhost:8502/_stcore/health)
if [ "$DASHBOARD_STATUS" = "ok" ]; then
    echo "   ✅ Security Dashboard is running"
    echo "   📊 URL: http://localhost:8502"
else
    echo "   ❌ Security Dashboard is not responding"
fi
echo ""

# 5. Summary
echo "📊 VERIFICATION SUMMARY"
echo "======================"
echo "Battle ID: $BATTLE_ID"
echo "Patches Generated: $PATCH_COUNT"
echo "Dashboard Status: $DASHBOARD_STATUS"
echo ""
echo "🎯 Next Steps:"
echo "   1. Open http://localhost:8502"
echo "   2. Click the '🔵 Patches Applied' tab"
echo "   3. You should see $PATCH_COUNT real patches from battle $BATTLE_ID"
echo ""
echo "✅ Verification complete!"
