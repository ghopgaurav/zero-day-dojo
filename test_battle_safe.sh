#!/bin/bash

echo "🚀 Starting a test battle..."

# Start battle and capture response
RESPONSE=$(curl -s -X POST http://localhost:8000/api/start_battle \
  -H "Content-Type: application/json" \
  -d '{"total_rounds": 2}')

# Check if response is valid JSON
if echo "$RESPONSE" | jq empty 2>/dev/null; then
    BATTLE_ID=$(echo "$RESPONSE" | jq -r '.battle_id')
    echo "✅ Battle started: $BATTLE_ID"
    
    # Wait a moment for battle to complete
    sleep 2
    
    # Get battle results
    echo ""
    echo "📊 Battle Results:"
    curl -s "http://localhost:8000/api/round_log?battle_id=$BATTLE_ID" | \
      jq '.rounds[] | {round, red_action, blue_action, red_reward, blue_reward}'
else
    echo "❌ Error: Invalid response from orchestrator"
    echo "Response: $RESPONSE"
    exit 1
fi
