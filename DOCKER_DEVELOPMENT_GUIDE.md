# Docker Development Guide - Hot Reload Without Rebuilding

This guide shows you how to develop and test new features with Docker without rebuilding the image every time.

## 🚀 Quick Start for Development

### Use Development Service (Hot Reload)

The `development` service in `docker-compose.yml` is configured for hot reload:

```bash
# Build once (only needed first time or when dependencies change)
docker-compose build development

# Start development container
docker-compose up development
```

**Key Features:**
- ✅ **Code changes are live** - Your local code is mounted as a volume
- ✅ **FastAPI auto-reloads** - Backend changes apply immediately
- ✅ **Next.js hot reload** - Frontend changes apply immediately
- ✅ **AI models in Docker** - Ollama and all AI features work
- ✅ **No rebuild needed** - Just save your files!

## 📁 How It Works

### Volume Mounting

The development service mounts your entire project:

```yaml
volumes:
  - .:/app              # Your code is mounted here - changes are instant!
  - ./app_data:/app_data
```

This means:
- **Backend changes** (`servers/fastapi/`) → Auto-reload via FastAPI's `--reload` flag
- **Frontend changes** (`servers/nextjs/`) → Hot reload via Next.js dev mode
- **No rebuild needed** → Changes are immediately available in the container

### Development Mode Features

1. **FastAPI** runs with `--reload true` (auto-restarts on code changes)
2. **Next.js** runs with `npm run dev` (hot module replacement)
3. **Ollama** runs inside Docker (AI models available)
4. **Database** auto-creates/updates on startup

## 🔧 Development Workflow

### 1. Start Development Container

```bash
# First time: Build the image
docker-compose build development

# Start development (runs in foreground, shows logs)
docker-compose up development

# Or run in background
docker-compose up -d development
```

### 2. Make Code Changes

Just edit your files normally:

- **Backend:** Edit files in `servers/fastapi/`
  - FastAPI will auto-reload when you save
  - Check logs: `docker-compose logs -f development`

- **Frontend:** Edit files in `servers/nextjs/`
  - Next.js will hot reload in browser
  - Changes appear instantly

### 3. Test Your Changes

- **Application:** http://localhost:5000
- **API Docs:** http://localhost:5000/docs
- **Check logs:** `docker-compose logs -f development`

### 4. When to Rebuild

Only rebuild when:
- ✅ Adding new Python dependencies (update `Dockerfile.dev`, then rebuild)
- ✅ Adding new Node.js dependencies (run `npm install` inside container or locally)
- ✅ Changing Docker configuration
- ✅ First time setup

**For code changes:** No rebuild needed! Just save and test.

## 📝 Common Development Tasks

### Add Python Dependency

1. **Option A: Install in running container**
   ```bash
   docker-compose exec development pip install new-package
   ```

2. **Option B: Update Dockerfile.dev and rebuild**
   ```dockerfile
   RUN pip install ... new-package
   ```
   ```bash
   docker-compose build development
   docker-compose restart development
   ```

### Add Node.js Dependency

1. **Option A: Install in running container**
   ```bash
   docker-compose exec development bash
   cd /app/servers/nextjs
   npm install new-package
   ```

2. **Option B: Install locally** (since code is mounted)
   ```bash
   cd servers/nextjs
   npm install new-package
   ```

### View Logs

```bash
# All logs
docker-compose logs development

# Follow logs (real-time)
docker-compose logs -f development

# Just FastAPI logs
docker-compose logs development | grep -i fastapi

# Just Next.js logs
docker-compose logs development | grep -i next
```

### Restart Services

```bash
# Restart entire container
docker-compose restart development

# Stop and start
docker-compose stop development
docker-compose start development
```

### Access Container Shell

```bash
# Get bash shell in container
docker-compose exec development bash

# Run Python commands
docker-compose exec development python -c "print('Hello')"

# Check installed packages
docker-compose exec development pip list
```

## 🎯 Development vs Production

| Feature | Development | Production |
|---------|------------|------------|
| Code Changes | Instant (hot reload) | Requires rebuild |
| Build Time | Fast (once) | Slower (every change) |
| Volume Mount | Yes (`.:/app`) | No (code baked in) |
| Hot Reload | ✅ Yes | ❌ No |
| AI Models | ✅ Yes (Ollama in Docker) | ✅ Yes (Ollama in Docker) |
| Use Case | Development & Testing | Deployment |

## 🐛 Troubleshooting

### Changes Not Reflecting

1. **Check volume is mounted:**
   ```bash
   docker-compose exec development ls -la /app
   ```

2. **Check file permissions:**
   ```bash
   # Files should be readable
   docker-compose exec development cat /app/servers/fastapi/server.py
   ```

3. **Restart container:**
   ```bash
   docker-compose restart development
   ```

### FastAPI Not Reloading

1. **Check reload is enabled:**
   ```bash
   docker-compose logs development | grep reload
   ```

2. **Check file is being watched:**
   - Make sure you're editing files in `servers/fastapi/`
   - Save the file (trigger reload)

### Next.js Not Hot Reloading

1. **Check dev mode:**
   ```bash
   docker-compose logs development | grep "next dev"
   ```

2. **Check browser console** for HMR errors

3. **Hard refresh:** Ctrl+Shift+R (or Cmd+Shift+R on Mac)

### Port Already in Use

```bash
# Find what's using port 5000
netstat -ano | findstr :5000  # Windows
lsof -i :5000                 # Linux/Mac

# Change port in docker-compose.yml
ports:
  - "5001:80"  # Use 5001 instead
```

## 💡 Pro Tips

1. **Keep container running** - Start once, develop all day
   ```bash
   docker-compose up -d development  # Background mode
   ```

2. **Watch logs in separate terminal:**
   ```bash
   docker-compose logs -f development
   ```

3. **Use VS Code Remote Containers** - Develop inside Docker with full IDE support

4. **Test AI features** - Ollama runs in Docker, so all AI features work during development

5. **Database persists** - Your database in `app_data` persists between restarts

## 📋 Quick Reference

```bash
# Start development
docker-compose up development

# Start in background
docker-compose up -d development

# View logs
docker-compose logs -f development

# Restart
docker-compose restart development

# Stop
docker-compose stop development

# Access shell
docker-compose exec development bash

# Rebuild (only when needed)
docker-compose build development
```

## ✅ Summary

**For Development:**
- ✅ Use `development` service
- ✅ Code changes are instant (no rebuild)
- ✅ AI models work (Ollama in Docker)
- ✅ Hot reload for both frontend and backend

**For Production:**
- Use `production` service
- Rebuild when deploying
- Optimized build

**Best Practice:** Develop with `development` service, deploy with `production` service!

