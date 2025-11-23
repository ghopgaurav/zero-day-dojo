#!/bin/bash

echo "🔍 Verifying MongoDB Setup for Zero-Day Dojo"
echo "=============================================="
echo ""

# Check if MongoDB container is running
if docker ps | grep -q dojo-mongodb; then
    echo "✅ MongoDB container is running"
else
    echo "❌ MongoDB container is not running"
    echo "   Run: docker-compose up -d mongodb"
    exit 1
fi

echo ""
echo "📊 MongoDB Connection Info for Compass:"
echo "----------------------------------------"
echo "Connection String: mongodb://localhost:27017"
echo "Database Name: zeroday_dojo"
echo ""
echo "Collections:"
echo "  - battles (battle metadata)"
echo "  - battle_rounds (round-by-round results with context)"
echo "  - rl_policies (Red/Blue RL learning state)"
echo ""

# Check database contents
echo "📈 Current Database Stats:"
echo "----------------------------------------"
docker exec dojo-mongodb mongosh --quiet --eval "
use zeroday_dojo;
print('Battles: ' + db.battles.countDocuments());
print('Rounds: ' + db.battle_rounds.countDocuments());
print('Policies: ' + db.rl_policies.countDocuments());
"

echo ""
echo "🔍 Sample Battle Data:"
echo "----------------------------------------"
docker exec dojo-mongodb mongosh --quiet --eval "
use zeroday_dojo;
db.battles.find().limit(3).forEach(printjson);
"

echo ""
echo "🔍 Sample Round Data (with context):"
echo "----------------------------------------"
docker exec dojo-mongodb mongosh --quiet --eval "
use zeroday_dojo;
db.battle_rounds.find().limit(2).forEach(printjson);
"

echo ""
echo "✅ MongoDB is ready!"
echo ""
echo "To connect with MongoDB Compass:"
echo "1. Open MongoDB Compass"
echo "2. Use connection string: mongodb://localhost:27017"
echo "3. Navigate to database: zeroday_dojo"
echo "4. View collections: battles, battle_rounds, rl_policies"
