#!/bin/bash

# Presenton Quick Deployment Script
# This script helps you quickly deploy Presenton to a Linux server

set -e

echo "🚀 Presenton Deployment Script"
echo "=============================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "⚠️  Please run as root or with sudo"
    exit 1
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed"
    echo "Installing Docker..."
    
    # Install Docker
    apt-get update
    apt-get install -y \
        ca-certificates \
        curl \
        gnupg \
        lsb-release
    
    mkdir -p /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
    
    echo \
      "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
      $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null
    
    apt-get update
    apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
    
    systemctl start docker
    systemctl enable docker
    
    echo "✅ Docker installed successfully"
else
    echo "✅ Docker is already installed"
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo ""
    echo "Creating .env file template..."
    
    # Generate a secure JWT secret
    JWT_SECRET=$(openssl rand -hex 32)
    
    cat > .env << EOF
# Authentication (REQUIRED)
JWT_SECRET_KEY=$JWT_SECRET

# AI Model Configuration
# Option 1: Use Ollama (included in Docker, no API keys needed)
LLM=ollama
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# Option 2: Use OpenAI (uncomment and fill in)
# LLM=openai
# OPENAI_API_KEY=your-openai-api-key
# OPENAI_MODEL=gpt-4

# Other Settings
CAN_CHANGE_KEYS=true
DISABLE_ANONYMOUS_TRACKING=false
EOF
    
    chmod 600 .env
    echo "✅ .env file created with generated JWT_SECRET_KEY"
    echo "⚠️  Please review and update .env file if needed"
    echo ""
else
    echo "✅ .env file found"
fi

# Check if JWT_SECRET_KEY is set
if ! grep -q "JWT_SECRET_KEY=" .env || grep -q "JWT_SECRET_KEY=$" .env; then
    echo "⚠️  JWT_SECRET_KEY not set in .env file"
    echo "Generating secure key..."
    JWT_SECRET=$(openssl rand -hex 32)
    if grep -q "JWT_SECRET_KEY=" .env; then
        sed -i "s/JWT_SECRET_KEY=.*/JWT_SECRET_KEY=$JWT_SECRET/" .env
    else
        echo "JWT_SECRET_KEY=$JWT_SECRET" >> .env
    fi
    echo "✅ JWT_SECRET_KEY generated and added to .env"
fi

# Build Docker image
echo ""
echo "📦 Building Docker image..."
echo "This may take 10-15 minutes on first build..."
docker compose build production

# Start container
echo ""
echo "🚀 Starting container..."
docker compose up -d production

# Wait for services to start
echo ""
echo "⏳ Waiting for services to start (30 seconds)..."
sleep 30

# Check container status
echo ""
echo "📊 Container Status:"
docker compose ps

# Check if container is running
if docker compose ps | grep -q "Up"; then
    echo ""
    echo "✅ Deployment successful!"
    echo ""
    echo "🌐 Access your application at:"
    echo "   http://$(hostname -I | awk '{print $1}'):5000"
    echo "   or"
    echo "   http://localhost:5000"
    echo ""
    echo "📝 View logs with:"
    echo "   docker compose logs -f production"
    echo ""
    echo "🔄 Restart with:"
    echo "   docker compose restart production"
    echo ""
    echo "🛑 Stop with:"
    echo "   docker compose stop production"
else
    echo ""
    echo "❌ Container failed to start"
    echo "Check logs with: docker compose logs production"
    exit 1
fi

