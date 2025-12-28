# Quick Update Guide - Deploy New Features

Since you've already deployed once, here's the fastest way to update with your new features:

## 🚀 Fastest Method (Recommended)

### Step 1: Upload Updated Code to Server

**From your Windows machine (PowerShell):**

```powershell
# Upload entire project folder
scp -r D:\dev\presentaten\presenton your-username@your-server-ip:/opt/presenton
```

**Or if you're using Git:**

```bash
# On your server
cd /opt/presenton
git pull
```

### Step 2: Run Update Script on Server

```bash
# SSH into your server
ssh your-username@your-server-ip

# Navigate to project
cd /opt/presenton

# Make update script executable
chmod +x update.sh

# Run update
./update.sh
```

**That's it!** The script will:
- Stop the old container
- Rebuild with your new code
- Start the new container
- Show you the status

---

## 📝 Manual Update (If Script Doesn't Work)

```bash
# 1. Stop existing container
docker compose stop production

# 2. Rebuild image
docker compose build production

# 3. Start new container
docker compose up -d production

# 4. Check logs
docker compose logs -f production
```

---

## 🔄 Alternative: Build Image Locally and Push

If you prefer to build on your local machine:

### On Your Windows Machine:

```powershell
cd D:\dev\presentaten\presenton

# Build image
docker build -t your-dockerhub-username/presenton:latest -f Dockerfile .

# Login to Docker Hub
docker login

# Push image
docker push your-dockerhub-username/presenton:latest
```

### On Your Server:

```bash
# Update docker-compose.yml to use image instead of build
# Then pull and restart
docker compose pull production
docker compose up -d production
```

---

## ⚡ What Changed in Your New Features

Your new deployment includes:
- ✅ User authentication (signup/login)
- ✅ JWT token system
- ✅ User profiles
- ✅ Presentation ownership
- ✅ Protected routes
- ✅ Database migration for user_id

**Important:** Make sure your `.env` file on the server has:
```bash
JWT_SECRET_KEY=your-secure-key-minimum-32-characters
```

---

## 🐛 Troubleshooting

### Container Won't Start

```bash
# Check logs
docker compose logs production

# Check if port is in use
netstat -tulpn | grep 5000
```

### Database Migration Needed

If you see database errors, run:

```bash
docker compose exec production python /app/servers/fastapi/migrate_add_user_id.py
```

### Out of Memory

```bash
# Check memory
free -h

# May need to add swap space or upgrade server
```

---

## ✅ Quick Checklist

- [ ] Upload updated code to server
- [ ] Run `./update.sh` or manual update commands
- [ ] Verify `.env` has `JWT_SECRET_KEY`
- [ ] Check container is running: `docker compose ps`
- [ ] Test at `http://your-server-ip:5000`
- [ ] Test login/signup features

---

**The fastest way: Upload code → Run `./update.sh` → Done!**

