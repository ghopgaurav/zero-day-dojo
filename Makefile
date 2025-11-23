.PHONY: build up down logs clean test

# Build all images
build:
	docker build -f docker/Dockerfile.target -t dojo-target .
	docker-compose build

# Start all services
up:
	docker-compose up -d

# Stop all services
down:
	docker-compose down

# View logs
logs:
	docker-compose logs -f

# Clean everything
clean:
	docker-compose down -v
	docker rmi dojo-target || true
	rm -rf workspaces/

# Test target app
test-target:
	docker build -f docker/Dockerfile.target -t dojo-target .
	docker run --rm -d -p 5000:5000 --name test-target dojo-target
	@echo "Waiting for app to start..."
	@sleep 3
	@echo "\nTesting SQL Injection:"
	@curl -s -X POST 'http://localhost:5000/login' -d "username=admin' OR 1=1 --&password=test"
	@echo "\n\nTesting Directory Traversal:"
	@curl -s 'http://localhost:5000/files?path=readme.txt'
	@echo "\n\nTesting XSS:"
	@curl -s 'http://localhost:5000/profile?name=<script>alert(1)</script>'
	@echo "\n\nTesting Auth Bypass:"
	@curl -s 'http://localhost:5000/admin'
	@echo "\n"
	@docker stop test-target

# Initialize MongoDB with default policies
init-db:
	@echo "MongoDB will auto-initialize on first battle"

# Quick start
start: build up
	@echo "\n✅ Zero-Day Dojo is running!"
	@echo "📊 UI: http://localhost:8501"
	@echo "🔧 Orchestrator API: http://localhost:8000"
	@echo "🛠️  MCP Service: http://localhost:8001"
	@echo "\nDon't forget to set GEMINI_API_KEY in .env file!"
