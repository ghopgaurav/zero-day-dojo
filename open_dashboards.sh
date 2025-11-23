#!/bin/bash

echo "🥋 Opening Zero-Day Dojo Dashboards..."
echo ""

# Check if services are running
if ! docker-compose ps | grep -q "Up"; then
    echo "⚠️  Services not running. Starting them now..."
    docker-compose up -d
    echo "⏳ Waiting for services to start (30 seconds)..."
    sleep 30
fi

echo "✅ Services are running!"
echo ""
echo "Opening dashboards in your browser..."
echo ""

# Open both UIs
echo "📊 Original Zero-Day Dojo UI: http://localhost:8501"
open http://localhost:8501 2>/dev/null || xdg-open http://localhost:8501 2>/dev/null || echo "   Please open manually: http://localhost:8501"

sleep 2

echo "🔒 Shadow Engineer Security Test UI: http://localhost:8502"
open http://localhost:8502 2>/dev/null || xdg-open http://localhost:8502 2>/dev/null || echo "   Please open manually: http://localhost:8502"

echo ""
echo "✅ Dashboards opened!"
echo ""
echo "📋 Quick Guide:"
echo "   • Port 8501: General battle management & RL visualization"
echo "   • Port 8502: Shadow Engineer security analysis"
echo ""
echo "🎯 To start a battle:"
echo "   1. Go to http://localhost:8501"
echo "   2. Set number of rounds (3-5 recommended)"
echo "   3. Click '🚀 Start Battle'"
echo ""
echo "🔍 To view security analysis:"
echo "   1. Go to http://localhost:8502"
echo "   2. Explore vulnerabilities, patches, and learning progress"
echo ""
echo "📊 Service Status:"
docker-compose ps
echo ""
echo "🛑 To stop all services: docker-compose down"
echo "📝 To view logs: docker-compose logs -f"
