#!/bin/bash

# Docker Run Script for Presenton
# This script helps you quickly start Presenton with Docker

set -e

echo "🚀 Presenton Docker Setup"
echo "=========================="
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    echo ""
    echo "Please create a .env file with the following required variables:"
    echo "  JWT_SECRET_KEY=your-secret-key-minimum-32-characters"
    echo "  LLM=openai"
    echo "  OPENAI_API_KEY=your-openai-api-key"
    echo "  OPENAI_MODEL=gpt-4"
    echo ""
    echo "See DOCKER_COMPLETE_SETUP.md for complete configuration."
    exit 1
fi

# Check if JWT_SECRET_KEY is set
if ! grep -q "JWT_SECRET_KEY=" .env; then
    echo "⚠️  Warning: JWT_SECRET_KEY not found in .env file"
    echo "   Authentication features may not work properly."
    echo ""
fi

# Ask which service to run
echo "Select Docker service to run:"
echo "1) Production (recommended)"
echo "2) Production with GPU"
echo "3) Development (with hot reload)"
echo "4) Development with GPU"
echo ""
read -p "Enter choice [1-4]: " choice

case $choice in
    1)
        SERVICE="production"
        ;;
    2)
        SERVICE="production-gpu"
        ;;
    3)
        SERVICE="development"
        ;;
    4)
        SERVICE="development-gpu"
        ;;
    *)
        echo "Invalid choice. Using production..."
        SERVICE="production"
        ;;
esac

echo ""
echo "Building and starting $SERVICE..."
echo ""

# Build and run
docker-compose build $SERVICE
docker-compose up $SERVICE

