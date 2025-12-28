# Updating Existing Docker Setup with Authentication

If you already have Docker running and just need to update with the new authentication code:

## Quick Update Steps

### 1. Create/Update `.env` File

You **MUST** create a `.env` file with at least `JWT_SECRET_KEY` for authentication to work:

```bash
# Minimum required for authentication
JWT_SECRET_KEY=your-secret-key-minimum-32-characters-long

# For Ollama (included in Docker, no API keys needed)
LLM=ollama
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# Optional
CAN_CHANGE_KEYS=true
```

**Generate JWT_SECRET_KEY:**
- **Windows PowerShell:**
  ```powershell
  -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | ForEach-Object {[char]$_})
  ```
- **Linux/Mac:**
  ```bash
  openssl rand -hex 32
  ```

### 2. Stop Existing Container

```bash
# Stop and remove existing container
docker-compose down
```

### 3. Rebuild Docker Image (with new code)

```bash
# Rebuild to include new authentication code
docker-compose build --no-cache production

# Or for development
docker-compose build --no-cache development
```

### 4. Start Updated Container

```bash
# Start production
docker-compose up production

# Or start in background
docker-compose up -d production
```

## What Changed in Docker

### New Dependencies Added
- `python-jose[cryptography]` - JWT token handling
- `passlib[bcrypt]` - Password hashing
- `python-multipart` - Form data handling
- `python-dotenv` - Environment variable loading

### New Code Included
- User authentication system
- Profile management
- Presentation ownership
- Protected routes

### Database Updates
- New `users` table (auto-created)
- `user_id` field added to `presentations` table (nullable, backward compatible)
- All existing presentations remain accessible

## Minimal .env for Ollama

Since Ollama is included in Docker, you only need:

```bash
# REQUIRED: Authentication
JWT_SECRET_KEY=your-secret-key-here-minimum-32-chars

# Ollama Configuration (no API keys needed!)
LLM=ollama
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama2
```

That's it! No external API keys needed for Ollama.

## Verify Update Worked

1. **Check container is running:**
   ```bash
   docker ps
   ```

2. **Check logs for authentication:**
   ```bash
   docker-compose logs production | grep -i "auth\|user\|jwt"
   ```

3. **Access application:**
   - http://localhost:5000
   - http://localhost:5000/signup (should work)
   - http://localhost:5000/login (should work)

4. **Test authentication:**
   - Create an account at /signup
   - Login at /login
   - Access profile at /profile

## Troubleshooting

### "Authentication not working"

1. **Check JWT_SECRET_KEY is set:**
   ```bash
   docker-compose exec production env | grep JWT_SECRET_KEY
   ```

2. **Verify .env file is in project root:**
   ```bash
   ls -la .env  # Linux/Mac
   dir .env     # Windows
   ```

3. **Check database was created:**
   ```bash
   docker-compose exec production ls -la /app/servers/fastapi/container.db
   ```

### "Container won't start"

1. **Check logs:**
   ```bash
   docker-compose logs production
   ```

2. **Rebuild from scratch:**
   ```bash
   docker-compose down -v
   docker-compose build --no-cache production
   docker-compose up production
   ```

### "Ollama not working"

Ollama is included in Docker and starts automatically. Check:

```bash
# Check Ollama is running inside container
docker-compose exec production ollama list

# Check Ollama logs
docker-compose logs production | grep ollama
```

## Summary

✅ **You MUST create `.env` file** with `JWT_SECRET_KEY` (even for Ollama)  
✅ **Rebuild Docker image** to include new authentication code  
✅ **No external API keys needed** for Ollama (it's included in Docker)  
✅ **Existing data preserved** (database auto-migrates, no data loss)

## Quick Command Reference

```bash
# 1. Stop existing
docker-compose down

# 2. Create .env file (see .env.example.ollama)

# 3. Rebuild
docker-compose build --no-cache production

# 4. Start
docker-compose up production
```

That's it! Your Docker setup is now updated with authentication. 🚀

