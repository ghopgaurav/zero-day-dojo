#!/bin/bash
# Test real-time defense simulation

echo "🎯 Starting Real-Time Defense Simulation Test"
echo "=============================================="
echo ""

# Start a battle
echo "📡 Starting 5-round battle..."
BATTLE_RESPONSE=$(curl -s -X POST http://localhost:8000/api/start_battle \
  -H "Content-Type: application/json" \
  -d '{"rounds": 5}')

BATTLE_ID=$(echo $BATTLE_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['battle_id'])")

echo "✅ Battle ID: $BATTLE_ID"
echo ""

# Wait a moment for battle to complete
sleep 2

# Get battle results
echo "📊 Fetching battle results..."
curl -s "http://localhost:8000/api/round_log?battle_id=$BATTLE_ID" | python3 -m json.tool > /tmp/battle_results.json

# Analyze results
echo ""
echo "🔍 Battle Analysis:"
echo "==================="

# Count successful attacks and defenses
RED_WINS=$(cat /tmp/battle_results.json | python3 -c "
import sys, json
data = json.load(sys.stdin)
count = sum(1 for r in data['rounds'] if r['red_reward'] > 0.5)
print(count)
")

BLUE_WINS=$(cat /tmp/battle_results.json | python3 -c "
import sys, json
data = json.load(sys.stdin)
count = sum(1 for r in data['rounds'] if r['blue_reward'] > 0.5)
print(count)
")

TOTAL_ROUNDS=$(cat /tmp/battle_results.json | python3 -c "
import sys, json
data = json.load(sys.stdin)
print(len(data['rounds']))
")

echo "Total Rounds: $TOTAL_ROUNDS"
echo "Red Team Wins (Successful Attacks): $RED_WINS"
echo "Blue Team Wins (Successful Defenses): $BLUE_WINS"
echo ""

# Show detailed round-by-round
echo "📋 Round-by-Round Results:"
echo "=========================="
cat /tmp/battle_results.json | python3 -c "
import sys, json
data = json.load(sys.stdin)
for r in data['rounds']:
    round_num = r['round']
    red_action = r['red_action']
    blue_action = r.get('blue_action', 'None')
    red_reward = r['red_reward']
    blue_reward = r['blue_reward']
    
    red_status = '✅ SUCCESS' if red_reward > 0.5 else '❌ FAILED'
    blue_status = '✅ DEFENDED' if blue_reward > 0.5 else ('⚠️  ATTEMPTED' if blue_action else '⏭️  SKIPPED')
    
    print(f'Round {round_num}:')
    print(f'  Red:  {red_action:20s} {red_status} (reward: {red_reward:.2f})')
    print(f'  Blue: {blue_action or \"N/A\":20s} {blue_status} (reward: {blue_reward:.2f})')
    
    # Show if patch was verified
    if 'VERIFIED' in r.get('patch_summary', ''):
        print(f'  🎉 PATCH VERIFIED - Attack blocked!')
    elif 'FAILED' in r.get('patch_summary', '') and blue_action:
        print(f'  ⚠️  Patch applied but attack still succeeded')
    print()
"

echo ""
echo "✅ Test complete! Check /tmp/battle_results.json for full details."
