#!/bin/bash

# Cognitiva Docker Setup Script
set -e

echo "🚀 Cognitiva Docker Setup"
echo "========================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Error: Docker is not installed"
    echo "Please install Docker from https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! docker compose version &> /dev/null; then
    echo "❌ Error: Docker Compose is not installed"
    echo "Please install Docker Compose from https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✓ Docker is installed: $(docker --version)"
echo "✓ Docker Compose is installed: $(docker compose version)"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and add your API keys!"
    echo "   At minimum, set one of:"
    echo "   - OPENAI_API_KEY (for OpenAI)"
    echo "   - GROQ_API_KEY (for Groq)"
    echo "   - Or use Ollama (see below)"
    echo ""
    read -p "Press Enter to continue after editing .env, or Ctrl+C to exit..."
else
    echo "✓ .env file already exists"
fi

echo ""
echo "🔧 Select LLM Provider:"
echo "1) OpenAI (requires OPENAI_API_KEY)"
echo "2) Groq (requires GROQ_API_KEY)"  
echo "3) Ollama (local, no API key needed)"
read -p "Enter choice [1-3]: " provider_choice

case $provider_choice in
    1)
        echo "Using OpenAI provider"
        sed -i 's/^LLM_PROVIDER=.*/LLM_PROVIDER=openai/' .env
        ;;
    2)
        echo "Using Groq provider"
        sed -i 's/^LLM_PROVIDER=.*/LLM_PROVIDER=groq/' .env
        ;;
    3)
        echo "Using Ollama provider (will start Ollama container)"
        sed -i 's/^LLM_PROVIDER=.*/LLM_PROVIDER=ollama/' .env
        sed -i 's|^OLLAMA_BASE_URL=.*|OLLAMA_BASE_URL=http://ollama:11434|' .env
        OLLAMA_PROFILE="--profile ollama"
        ;;
    *)
        echo "Invalid choice, defaulting to OpenAI"
        ;;
esac

echo ""
echo "🏗️  Building Docker images..."
docker compose build

echo ""
echo "🚀 Starting services..."
docker compose ${OLLAMA_PROFILE:-} up -d

echo ""
echo "⏳ Waiting for services to be healthy..."
sleep 5

# Check backend health
if docker compose ps | grep -q "backend.*healthy"; then
    echo "✓ Backend is healthy"
else
    echo "⚠️  Backend may still be starting..."
fi

# Check frontend health  
if docker compose ps | grep -q "frontend.*healthy"; then
    echo "✓ Frontend is healthy"
else
    echo "⚠️  Frontend may still be starting..."
fi

# Check nginx health
if docker compose ps | grep -q "nginx.*healthy"; then
    echo "✓ Nginx reverse proxy is healthy"
else
    echo "⚠️  Nginx may still be starting..."
fi

# If Ollama is selected, pull a model
if [ "$provider_choice" == "3" ]; then
    echo ""
    echo "📦 Pulling Ollama model (this may take a few minutes)..."
    docker compose exec ollama ollama pull llama3.2
    echo "✓ Ollama model llama3.2 ready"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "🌐 Access the application (single URL):"
echo "   Application:  http://localhost"
echo "   Frontend:     http://localhost/"
echo "   Backend API:  http://localhost/api/"
echo "   API Docs:     http://localhost/docs"
echo "   ReDoc:        http://localhost/redoc"
echo ""
echo "ℹ️  All services are accessible through port 80 via Nginx reverse proxy"
echo ""
echo "📋 Useful commands:"
echo "   View logs:        docker compose logs -f"
echo "   View nginx logs:  docker compose logs -f nginx"
echo "   Stop services:    docker compose down"
echo "   Restart:          docker compose restart"
echo "   Run tests:        docker compose exec backend pytest"
echo ""
echo "📖 Documentation:"
echo "   See README.docker.md for more details"
echo ""
