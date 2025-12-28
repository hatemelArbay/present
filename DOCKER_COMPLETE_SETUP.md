# Complete Docker Setup Guide - Authentication & Profile Features

This guide provides complete instructions for running Presenton with all authentication and profile features in Docker.

## Prerequisites

- Docker Desktop installed and running
- Docker Compose installed
- At least 4GB of available RAM
- For GPU support: NVIDIA Docker runtime installed

## Quick Start

### 1. Create `.env` File

Create a `.env` file in the project root directory:

```bash
# Authentication (REQUIRED)
JWT_SECRET_KEY=your-secret-key-minimum-32-characters-long-change-in-production

# Generate a secure key:
# Windows PowerShell:
# -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | ForEach-Object {[char]$_})
# Linux/Mac:
# openssl rand -hex 32

# AI Model Configuration (REQUIRED for AI features)
LLM=openai
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL=gpt-4

# Optional: Other AI providers
# GOOGLE_API_KEY=your-google-api-key
# GOOGLE_MODEL=gemini-pro
# ANTHROPIC_API_KEY=your-anthropic-api-key
# ANTHROPIC_MODEL=claude-3-opus-20240229

# Optional: Ollama (for local models)
# OLLAMA_URL=http://localhost:11434
# OLLAMA_MODEL=llama2

# Database (optional, defaults to SQLite)
# DATABASE_URL=sqlite+aiosqlite:///./container.db

# Other Settings
CAN_CHANGE_KEYS=true
PEXELS_API_KEY=your-pexels-api-key
DISABLE_ANONYMOUS_TRACKING=false
```

### 2. Build and Run

#### For Production (Recommended)

```bash
# Build the image
docker-compose build production

# Run the container
docker-compose up production

# Or run in detached mode (background)
docker-compose up -d production
```

#### For Development (with hot reload)

```bash
# Build the image
docker-compose build development

# Run the container
docker-compose up development
```

#### For GPU Support

```bash
# Production with GPU
docker-compose up production-gpu

# Development with GPU
docker-compose up development-gpu
```

### 3. Access the Application

Once the container is running, access:

- **Main Application:** http://localhost:5000
- **Login Page:** http://localhost:5000/login
- **Signup Page:** http://localhost:5000/signup
- **Profile Page:** http://localhost:5000/profile (after login)
- **API Documentation:** http://localhost:5000/docs
- **Dashboard:** http://localhost:5000/dashboard (after login)

## Features Included

### ✅ Authentication System
- User signup with email, password, and phone number
- User login with JWT tokens
- Protected routes requiring authentication
- Session management with localStorage

### ✅ User Profile
- View all user presentations
- Edit presentations
- Download presentations (PPTX and PDF)
- Delete presentations
- User statistics and account information

### ✅ Presentation Management
- All presentations automatically linked to users
- Users can only access their own presentations
- Secure deletion (users can only delete their own presentations)

## Database

### Automatic Schema Updates

The database schema is automatically created/updated when the container starts. The system uses SQLModel which handles:

- Creating new tables (users, presentations with user_id, etc.)
- Adding new columns (user_id field is nullable for backward compatibility)
- Foreign key relationships

### Database Location

- **SQLite (default):** `/app/servers/fastapi/container.db` inside the container
- **Persisted via volume:** `./app_data` directory on your host machine

### Migrating Existing Data

If you have existing presentations without user ownership:

1. Existing presentations will have `user_id = NULL`
2. New presentations will automatically be linked to authenticated users
3. To assign existing presentations to users, you'll need to update the database manually

## Docker Services

### Production Services

- **`production`** - Standard production build
- **`production-gpu`** - Production build with NVIDIA GPU support

### Development Services

- **`development`** - Development build with hot reload
- **`development-gpu`** - Development build with GPU and hot reload

## Common Commands

### View Logs

```bash
# View all logs
docker-compose logs production

# Follow logs in real-time
docker-compose logs -f production

# View last 100 lines
docker-compose logs --tail=100 production
```

### Stop Container

```bash
# Stop container
docker-compose stop production

# Stop and remove container
docker-compose down

# Stop and remove container + volumes (WARNING: deletes data)
docker-compose down -v
```

### Rebuild After Code Changes

```bash
# Rebuild without cache
docker-compose build --no-cache production

# Rebuild and restart
docker-compose up --build production
```

### Access Container Shell

```bash
# Execute command in running container
docker-compose exec production bash

# Check database
docker-compose exec production ls -la /app/servers/fastapi/container.db
```

## Troubleshooting

### Container Won't Start

1. **Check Docker is running:**
   ```bash
   docker ps
   ```

2. **Check logs for errors:**
   ```bash
   docker-compose logs production
   ```

3. **Verify `.env` file exists and has JWT_SECRET_KEY:**
   ```bash
   cat .env | grep JWT_SECRET_KEY
   ```

### Authentication Not Working

1. **Verify JWT_SECRET_KEY is set:**
   ```bash
   docker-compose exec production env | grep JWT_SECRET_KEY
   ```

2. **Check database exists:**
   ```bash
   docker-compose exec production ls -la /app/servers/fastapi/container.db
   ```

3. **Check FastAPI logs:**
   ```bash
   docker-compose logs production | grep -i "auth\|user\|jwt"
   ```

### Port Already in Use

If port 5000 is already in use:

1. **Find what's using the port:**
   ```bash
   # Windows
   netstat -ano | findstr :5000
   
   # Linux/Mac
   lsof -i :5000
   ```

2. **Change port in docker-compose.yml:**
   ```yaml
   ports:
     - "5001:80"  # Change 5000 to 5001
   ```

### Database Issues

1. **Reset database (WARNING: deletes all data):**
   ```bash
   docker-compose down -v
   docker-compose up production
   ```

2. **Check database file:**
   ```bash
   docker-compose exec production sqlite3 /app/servers/fastapi/container.db ".tables"
   ```

### Build Errors

1. **Clear Docker cache:**
   ```bash
   docker system prune -a
   ```

2. **Rebuild from scratch:**
   ```bash
   docker-compose build --no-cache production
   ```

## Environment Variables Reference

### Required

- `JWT_SECRET_KEY` - Secret key for JWT token signing (min 32 characters)

### AI Model Configuration

- `LLM` - AI provider: `openai`, `google`, `anthropic`, `ollama`, `custom`
- `OPENAI_API_KEY` - OpenAI API key (if using OpenAI)
- `OPENAI_MODEL` - OpenAI model name (e.g., `gpt-4`)
- `GOOGLE_API_KEY` - Google API key (if using Google)
- `GOOGLE_MODEL` - Google model name
- `ANTHROPIC_API_KEY` - Anthropic API key (if using Anthropic)
- `ANTHROPIC_MODEL` - Anthropic model name
- `OLLAMA_URL` - Ollama server URL (if using Ollama)
- `OLLAMA_MODEL` - Ollama model name

### Optional

- `DATABASE_URL` - Database connection string (defaults to SQLite)
- `CAN_CHANGE_KEYS` - Allow users to change API keys (default: `true`)
- `PEXELS_API_KEY` - Pexels API key for images
- `DISABLE_ANONYMOUS_TRACKING` - Disable analytics (default: `false`)

## Security Best Practices

1. **Never commit `.env` file** - Add to `.gitignore`
2. **Use strong JWT_SECRET_KEY** - Generate random 32+ character string
3. **Change default keys** - Don't use example keys in production
4. **Use HTTPS** - Configure reverse proxy with SSL in production
5. **Secure database** - Use strong passwords for production databases
6. **Limit API keys** - Use environment-specific API keys
7. **Regular updates** - Keep Docker images updated

## Production Deployment

For production deployment:

1. **Use production service:**
   ```bash
   docker-compose up -d production
   ```

2. **Set up reverse proxy** (nginx/traefik) with SSL

3. **Use external database** (PostgreSQL/MySQL):
   ```bash
   DATABASE_URL=postgresql+asyncpg://user:password@host:5432/dbname
   ```

4. **Set strong JWT_SECRET_KEY** (different from development)

5. **Enable monitoring** and logging

6. **Set up backups** for database and app_data

## Support

For issues or questions:
- Check logs: `docker-compose logs production`
- Review API docs: http://localhost:5000/docs
- Check database: `docker-compose exec production sqlite3 /app/servers/fastapi/container.db`

## Next Steps

1. ✅ Set up `.env` file with JWT_SECRET_KEY
2. ✅ Build Docker image: `docker-compose build production`
3. ✅ Start container: `docker-compose up production`
4. ✅ Access application: http://localhost:5000
5. ✅ Create account: http://localhost:5000/signup
6. ✅ Generate presentation
7. ✅ View profile: http://localhost:5000/profile
8. ✅ Manage presentations (edit, download, delete)

Enjoy using Presenton with full authentication and profile management! 🚀

