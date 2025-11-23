#!/bin/bash

echo "🧪 Testing Zero-Day Dojo System"
echo "================================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

echo "✅ Docker is running"

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from example..."
    cp .env.example .env
    echo "📝 Please edit .env and add your GEMINI_API_KEY"
fi

# Build target app
echo ""
echo "🏗️  Building target app..."
docker build -f docker/Dockerfile.target -t dojo-target . || exit 1
echo "✅ Target app built"

# Test target app vulnerabilities
echo ""
echo "🎯 Testing vulnerabilities..."
docker run --rm -d -p 5555:5000 --name test-dojo dojo-target
sleep 3

echo ""
echo "1️⃣  Testing SQL Injection:"
RESPONSE=$(curl -s -X POST 'http://localhost:5555/login' -d "username=admin' OR 1=1 --&password=test")
if echo "$RESPONSE" | jq empty 2>/dev/null; then
    echo "$RESPONSE" | jq .
else
    echo "$RESPONSE"
fi

echo ""
echo "2️⃣  Testing Directory Traversal:"
RESPONSE=$(curl -s 'http://localhost:5555/files?path=readme.txt')
if echo "$RESPONSE" | jq empty 2>/dev/null; then
    echo "$RESPONSE" | jq .
else
    echo "$RESPONSE"
fi

echo ""
echo "3️⃣  Testing XSS:"
curl -s 'http://localhost:5555/profile?name=<script>alert(1)</script>' | head -n 10

echo ""
echo "4️⃣  Testing Auth Bypass:"
RESPONSE=$(curl -s 'http://localhost:5555/admin')
if echo "$RESPONSE" | jq empty 2>/dev/null; then
    echo "$RESPONSE" | jq .
else
    echo "$RESPONSE"
fi

docker stop test-dojo > /dev/null 2>&1

echo ""
echo "✅ All vulnerability tests complete!"
echo ""
echo "🚀 Ready to start the full system with: make start"
