#!/bin/bash

echo "🥋 Testing Zero-Day Dojo Battle"
echo "================================"

echo ""
echo "1️⃣  Checking services health..."
echo "Orchestrator: $(curl -s http://localhost:8000/health)"
echo "MCP Service: $(curl -s http://localhost:8001/health)"
echo "UI: Running on http://localhost:8501"

echo ""
echo "2️⃣  Starting a battle with 2 rounds..."
RESPONSE=$(curl -s -X POST http://localhost:8000/api/start_battle \
  -H "Content-Type: application/json" \
  -d '{"rounds": 2}')

echo "$RESPONSE" | python3 -m json.tool

BATTLE_ID=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('battle_id', ''))" 2>/dev/null)

if [ -n "$BATTLE_ID" ] && [ "$BATTLE_ID" != "null" ]; then
    echo ""
    echo "3️⃣  Battle ID: $BATTLE_ID"
    
    echo ""
    echo "4️⃣  Getting battle status..."
    curl -s "http://localhost:8000/api/battle_status?battle_id=$BATTLE_ID" | python3 -m json.tool
    
    echo ""
    echo "5️⃣  Getting round logs..."
    curl -s "http://localhost:8000/api/round_log?battle_id=$BATTLE_ID" | python3 -m json.tool
    
    echo ""
    echo "6️⃣  Getting RL state..."
    curl -s "http://localhost:8000/api/rl_state" | python3 -m json.tool
else
    echo ""
    echo "❌ Battle failed to start. Check logs with: docker-compose logs orchestrator"
fi

echo ""
echo "================================"
echo "✅ Test complete!"
echo ""
echo "🌐 Open the UI at: http://localhost:8501"
