#!/bin/bash

echo "🔧 MongoDB Atlas Setup for Zero-Day Dojo"
echo "========================================"
echo ""

# Check if password is provided
if [ -z "$1" ]; then
    echo "❌ Error: Database password not provided"
    echo ""
    echo "Usage: ./setup_atlas.sh YOUR_DATABASE_PASSWORD"
    echo ""
    echo "Example: ./setup_atlas.sh MySecurePass123"
    echo ""
    echo "⚠️  Make sure you've:"
    echo "   1. Created a database user in MongoDB Atlas"
    echo "   2. Added your IP to Network Access (or allow 0.0.0.0/0)"
    echo "   3. Have your database password ready"
    exit 1
fi

DB_PASSWORD="$1"

# URL encode the password
ENCODED_PASSWORD=$(python3 -c "import urllib.parse; print(urllib.parse.quote('$DB_PASSWORD', safe=''))")

echo "✅ Password encoded for URL"
echo ""

# Update .env file
cat > .env << EOF
# Gemini API Key (required for AI agents)
GEMINI_API_KEY=AIzaSyC9xpXkOuUmSuP-WPoohTlUskCKnJ8XewE

# MongoDB Atlas connection
MONGO_URL=mongodb+srv://gauravghop_db_user:${ENCODED_PASSWORD}@rlcyber.swqupqy.mongodb.net/zeroday_dojo?retryWrites=true&w=majority&appName=RLCyber

# MCP Service URL (default works with docker-compose)
MCP_SERVICE_URL=http://mcp_service:8001
EOF

echo "✅ .env file updated with Atlas connection"
echo ""

# Rebuild orchestrator
echo "🔨 Rebuilding orchestrator with Atlas support..."
docker-compose build orchestrator

echo ""
echo "🚀 Restarting services..."
docker-compose down
docker-compose up -d

echo ""
echo "⏳ Waiting for services to start..."
sleep 5

echo ""
echo "🧪 Testing connection..."
docker logs dojo-orchestrator --tail 20

echo ""
echo "✅ Setup complete!"
echo ""
echo "📊 To verify Atlas connection:"
echo "   1. Check logs: docker logs dojo-orchestrator"
echo "   2. Run test battle: curl -X POST http://localhost:8000/api/start_battle -H 'Content-Type: application/json' -d '{\"rounds\": 2}'"
echo "   3. View in Atlas: https://cloud.mongodb.com/"
echo ""
echo "🔍 MongoDB Compass connection string:"
echo "   mongodb+srv://gauravghop_db_user:${DB_PASSWORD}@rlcyber.swqupqy.mongodb.net/zeroday_dojo"
