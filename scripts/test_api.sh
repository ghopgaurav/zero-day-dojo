#!/bin/bash

echo "🧪 Testing Zero-Day Dojo APIs"
echo "=============================="

BASE_URL="http://localhost:8000"

# Test health
echo ""
echo "1️⃣  Testing Orchestrator Health:"
curl -s $BASE_URL/health | jq .

# Test RL state
echo ""
echo "2️⃣  Testing RL State:"
curl -s $BASE_URL/api/rl_state | jq .

# Start a battle
echo ""
echo "3️⃣  Starting Battle (3 rounds):"
BATTLE_RESPONSE=$(curl -s -X POST $BASE_URL/api/start_battle -H "Content-Type: application/json" -d '{"rounds": 3}')
echo $BATTLE_RESPONSE | jq .

BATTLE_ID=$(echo $BATTLE_RESPONSE | jq -r .battle_id)

if [ "$BATTLE_ID" != "null" ]; then
    echo ""
    echo "4️⃣  Getting Battle Status:"
    curl -s "$BASE_URL/api/battle_status?battle_id=$BATTLE_ID" | jq .
    
    echo ""
    echo "5️⃣  Getting Round Logs:"
    curl -s "$BASE_URL/api/round_log?battle_id=$BATTLE_ID" | jq .
fi

echo ""
echo "✅ API tests complete!"
