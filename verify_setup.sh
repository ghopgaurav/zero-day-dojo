#!/bin/bash

echo "🔍 Zero-Day Dojo Setup Verification"
echo "===================================="
echo ""

ERRORS=0

# Check Docker
echo -n "Checking Docker... "
if docker info > /dev/null 2>&1; then
    echo "✅"
else
    echo "❌ Docker is not running"
    ERRORS=$((ERRORS + 1))
fi

# Check Docker Compose
echo -n "Checking Docker Compose... "
if docker-compose version > /dev/null 2>&1; then
    echo "✅"
else
    echo "❌ Docker Compose not found"
    ERRORS=$((ERRORS + 1))
fi

# Check .env file
echo -n "Checking .env file... "
if [ -f .env ]; then
    echo "✅"
    
    # Check for API key
    echo -n "Checking GEMINI_API_KEY... "
    if grep -q "GEMINI_API_KEY=.*[a-zA-Z0-9]" .env; then
        echo "✅"
    else
        echo "⚠️  Not set (will use fallback templates)"
    fi
else
    echo "⚠️  Not found (creating from example)"
    cp .env.example .env
    echo "   📝 Please edit .env and add your GEMINI_API_KEY"
fi

# Check required directories
echo -n "Checking project structure... "
REQUIRED_DIRS=("target_app" "mcp_service" "orchestrator" "ui" "docker" "scripts")
MISSING_DIRS=0

for dir in "${REQUIRED_DIRS[@]}"; do
    if [ ! -d "$dir" ]; then
        echo "❌ Missing directory: $dir"
        MISSING_DIRS=$((MISSING_DIRS + 1))
    fi
done

if [ $MISSING_DIRS -eq 0 ]; then
    echo "✅"
else
    ERRORS=$((ERRORS + 1))
fi

# Check key files
echo -n "Checking key files... "
REQUIRED_FILES=(
    "target_app/app.py"
    "mcp_service/main.py"
    "orchestrator/main.py"
    "ui/app.py"
    "docker-compose.yml"
    "Makefile"
)
MISSING_FILES=0

for file in "${REQUIRED_FILES[@]}"; do
    if [ ! -f "$file" ]; then
        echo "❌ Missing file: $file"
        MISSING_FILES=$((MISSING_FILES + 1))
    fi
done

if [ $MISSING_FILES -eq 0 ]; then
    echo "✅"
else
    ERRORS=$((ERRORS + 1))
fi

# Check Dockerfiles
echo -n "Checking Dockerfiles... "
DOCKERFILES=(
    "docker/Dockerfile.target"
    "docker/Dockerfile.mcp"
    "docker/Dockerfile.orchestrator"
    "docker/Dockerfile.ui"
)
MISSING_DOCKERFILES=0

for dockerfile in "${DOCKERFILES[@]}"; do
    if [ ! -f "$dockerfile" ]; then
        echo "❌ Missing: $dockerfile"
        MISSING_DOCKERFILES=$((MISSING_DOCKERFILES + 1))
    fi
done

if [ $MISSING_DOCKERFILES -eq 0 ]; then
    echo "✅"
else
    ERRORS=$((ERRORS + 1))
fi

# Check if target image exists
echo -n "Checking target app image... "
if docker images | grep -q "dojo-target"; then
    echo "✅"
else
    echo "⚠️  Not built yet"
    echo "   Run: docker build -f docker/Dockerfile.target -t dojo-target ."
fi

# Check if services are running
echo -n "Checking running services... "
if docker-compose ps | grep -q "Up"; then
    echo "✅ Some services running"
    docker-compose ps
else
    echo "⚠️  No services running"
    echo "   Run: docker-compose up -d"
fi

echo ""
echo "===================================="

if [ $ERRORS -eq 0 ]; then
    echo "✅ Setup verification passed!"
    echo ""
    echo "Next steps:"
    echo "1. Build target app: docker build -f docker/Dockerfile.target -t dojo-target ."
    echo "2. Start services: docker-compose up -d"
    echo "3. Open UI: http://localhost:8501"
    echo ""
    echo "Or use: make start"
else
    echo "❌ Found $ERRORS error(s)"
    echo ""
    echo "Please fix the issues above and run again."
    exit 1
fi
