# Docker Run Script for Presenton (PowerShell)
# This script helps you quickly start Presenton with Docker

Write-Host "🚀 Presenton Docker Setup" -ForegroundColor Cyan
Write-Host "==========================" -ForegroundColor Cyan
Write-Host ""

# Check if .env file exists
if (-not (Test-Path .env)) {
    Write-Host "❌ Error: .env file not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please create a .env file with the following required variables:"
    Write-Host "  JWT_SECRET_KEY=your-secret-key-minimum-32-characters"
    Write-Host "  LLM=openai"
    Write-Host "  OPENAI_API_KEY=your-openai-api-key"
    Write-Host "  OPENAI_MODEL=gpt-4"
    Write-Host ""
    Write-Host "See DOCKER_COMPLETE_SETUP.md for complete configuration."
    exit 1
}

# Check if JWT_SECRET_KEY is set
$envContent = Get-Content .env -Raw
if ($envContent -notmatch "JWT_SECRET_KEY=") {
    Write-Host "⚠️  Warning: JWT_SECRET_KEY not found in .env file" -ForegroundColor Yellow
    Write-Host "   Authentication features may not work properly." -ForegroundColor Yellow
    Write-Host ""
}

# Ask which service to run
Write-Host "Select Docker service to run:"
Write-Host "1) Production (recommended)"
Write-Host "2) Production with GPU"
Write-Host "3) Development (with hot reload)"
Write-Host "4) Development with GPU"
Write-Host ""
$choice = Read-Host "Enter choice [1-4]"

switch ($choice) {
    "1" { $service = "production" }
    "2" { $service = "production-gpu" }
    "3" { $service = "development" }
    "4" { $service = "development-gpu" }
    default {
        Write-Host "Invalid choice. Using production..." -ForegroundColor Yellow
        $service = "production"
    }
}

Write-Host ""
Write-Host "Building and starting $service..." -ForegroundColor Green
Write-Host ""

# Build and run
docker-compose build $service
docker-compose up $service

