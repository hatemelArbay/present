#!/bin/bash

# Quick Update Script for Presenton
# Use this to update your deployment with new features

set -e

echo "🔄 Updating Presenton Deployment"
echo "================================"
echo ""

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if docker-compose.yml exists
if [ ! -f "docker-compose.yml" ]; then
    echo "❌ Error: docker-compose.yml not found in current directory"
    echo "Please run this script from the project root directory"
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found"
    echo "Make sure JWT_SECRET_KEY is set in your environment"
fi

# Stop existing container
echo "🛑 Stopping existing container..."
docker compose stop production 2>/dev/null || true

# Rebuild image with new code
echo ""
echo "📦 Building new Docker image..."
echo "This may take 10-15 minutes..."
docker compose build production

# Start new container
echo ""
echo "🚀 Starting updated container..."
docker compose up -d production

# Wait a bit for services to start
echo ""
echo "⏳ Waiting for services to start (20 seconds)..."
sleep 20

# Show status
echo ""
echo "📊 Container Status:"
docker compose ps

# Check if container is running
if docker compose ps | grep -q "Up"; then
    echo ""
    echo "✅ Update successful!"
    echo ""
    echo "🌐 Your application should be available at:"
    echo "   http://$(hostname -I | awk '{print $1}'):5000"
    echo ""
    echo "📝 View logs with:"
    echo "   docker compose logs -f production"
    echo ""
    echo "🔍 Check for errors:"
    echo "   docker compose logs production | grep -i error"
else
    echo ""
    echo "❌ Container failed to start"
    echo "Check logs with: docker compose logs production"
    exit 1
fi

