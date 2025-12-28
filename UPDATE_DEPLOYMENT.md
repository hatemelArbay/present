# Updating Your Deployment with New Features

Since you've already deployed once, here are the best ways to update with your new features:

## 🎯 Option 1: Build on Server (Recommended for Testing)

This is the easiest for testing new features. Upload your updated code and build on the server.

### Steps:

#### 1. Upload Updated Code to Server

**Using SCP (from your Windows machine):**
```powershell
# Upload entire project
scp -r D:\dev\presentaten\presenton your-username@your-server-ip:/opt/presenton
```

**Or using Git (if your code is in a repository):**
```bash
# On your VPS
cd /opt/presenton
git pull  # Pull latest changes
```

#### 2. Rebuild and Restart on Server

```bash
# SSH into your server
ssh your-username@your-server-ip

# Navigate to project
cd /opt/presenton

# Stop existing container
docker compose stop production

# Rebuild with new code
docker compose build production

# Start with new image
docker compose up -d production

# Check logs
docker compose logs -f production
```

**That's it!** Your new features are now deployed.

---

## 🎯 Option 2: Build Image Locally and Push to Registry

If you want to build the image on your local machine and push it to a registry (Docker Hub, GitHub, etc.), then pull it on the server.

### Steps:

#### 1. Build Image Locally

```powershell
# On your Windows machine
cd D:\dev\presentaten\presenton

# Build the production image
docker build -t your-dockerhub-username/presenton:latest -f Dockerfile .

# Or using docker-compose
docker compose build production
```

#### 2. Tag and Push to Docker Hub

```powershell
# Login to Docker Hub
docker login

# Tag the image
docker tag presenton-production:latest your-dockerhub-username/presenton:latest

# Push to Docker Hub
docker push your-dockerhub-username/presenton:latest
```

#### 3. Update docker-compose.yml on Server

Edit `docker-compose.yml` on your server:

```yaml
services:
  production:
    image: your-dockerhub-username/presenton:latest  # Use image instead of build
    # build:  # Comment out build section
    #   context: .
    #   dockerfile: Dockerfile
    ports:
      - "5000:80"
    volumes:
      - ./app_data:/app_data
    environment:
      # ... rest of config
```

#### 4. Pull and Run on Server

```bash
# On your VPS
cd /opt/presenton

# Pull latest image
docker compose pull production

# Stop and restart
docker compose down production
docker compose up -d production
```

---

## 🎯 Option 3: Use Development Mode with Hot Reload

For active development, you can use the development setup which allows code changes without rebuilding.

### On Server:

```bash
cd /opt/presenton

# Use development service (mounts code as volume)
docker compose up -d development

# Now code changes are live without rebuild!
```

**Note:** This requires uploading code changes, but no rebuild needed.

---

## 📋 Quick Update Script

Create this script on your server for easy updates:

```bash
nano /opt/presenton/update.sh
```

Add:

```bash
#!/bin/bash
set -e

echo "🔄 Updating Presenton..."

cd /opt/presenton

# Stop container
echo "Stopping container..."
docker compose stop production

# Pull latest code (if using Git)
# git pull

# Rebuild image
echo "Building new image..."
docker compose build production

# Start container
echo "Starting container..."
docker compose up -d production

# Show status
echo ""
echo "✅ Update complete!"
echo ""
docker compose ps
echo ""
echo "📊 View logs: docker compose logs -f production"
```

Make executable:

```bash
chmod +x /opt/presenton/update.sh
```

Use it:

```bash
./update.sh
```

---

## 🔄 Recommended Workflow

### For Testing New Features (What You Need Now):

1. **Upload updated code to server**
2. **Rebuild on server** (Option 1 above)
3. **Test your new features**

### For Production:

1. **Build image locally**
2. **Push to Docker Hub/GitHub Container Registry**
3. **Update server to pull from registry** (Option 2 above)

---

## ⚡ Fastest Method Right Now

Since you just want to test your new features:

```bash
# 1. Upload code (from Windows PowerShell)
scp -r D:\dev\presentaten\presenton your-username@your-server-ip:/opt/presenton

# 2. On server, rebuild and restart
ssh your-username@your-server-ip
cd /opt/presenton
docker compose stop production
docker compose build production
docker compose up -d production
docker compose logs -f production
```

**Done!** Your new authentication features are now live.

---

## 🐛 If Something Goes Wrong

### Rollback to Previous Version

```bash
# Stop current
docker compose stop production

# Remove new image (optional)
docker rmi presenton-production:latest

# If you have the old image tagged, use it
docker compose up -d production
```

### Check What Changed

```bash
# Compare images
docker images | grep presenton

# Check container logs
docker compose logs production | tail -100
```

---

## 💡 Pro Tips

1. **Keep backups** before updating:
   ```bash
   docker compose exec production sqlite3 /app/app_data/fastapi.db ".backup /tmp/backup.db"
   docker compose cp production:/tmp/backup.db ./backup_$(date +%Y%m%d).db
   ```

2. **Test in development mode first:**
   ```bash
   docker compose up development  # Test here first
   ```

3. **Use version tags** for production:
   ```bash
   docker compose build production
   docker tag presenton-production:latest presenton-production:v1.1.0
   ```

---

## ✅ Quick Checklist

- [ ] Upload updated code to server
- [ ] Stop existing container
- [ ] Rebuild Docker image
- [ ] Start new container
- [ ] Check logs for errors
- [ ] Test new features
- [ ] Verify authentication works

---

**For your current situation, use Option 1 (build on server) - it's the fastest!**

