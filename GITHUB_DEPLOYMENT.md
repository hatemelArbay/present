# GitHub Deployment Guide - Recommended Method

Using GitHub is the **best approach** for deployment! Here's how to set it up:

## 🎯 Why GitHub is Better

✅ **Version control** - Track all changes  
✅ **Easy updates** - Just `git pull` on server  
✅ **Backup** - Your code is safe in the cloud  
✅ **No file transfer** - No need to upload files manually  
✅ **Clean workflow** - Standard development practice  

---

## 📤 Step 1: Push Your Project to GitHub

### Option A: Create New Repository

1. **Go to GitHub** (https://github.com)
2. **Create new repository:**
   - Click "New repository"
   - Name: `presenton` (or your preferred name)
   - **Don't** initialize with README (you already have code)
   - Click "Create repository"

3. **Push your code:**

```powershell
# In your project directory
cd D:\dev\presentaten\presenton

# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit with authentication features"

# Add remote repository
git remote add origin https://github.com/YOUR-USERNAME/presenton.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Option B: If You Already Have a Repository

```powershell
cd D:\dev\presentaten\presenton

# Check if git is initialized
git status

# If not initialized:
git init
git add .
git commit -m "Add authentication and user features"

# Add remote (if not already added)
git remote add origin https://github.com/YOUR-USERNAME/presenton.git

# Push
git push -u origin main
```

---

## 📥 Step 2: Pull and Deploy on Server

### First Time Setup on Server

```bash
# SSH into your server
ssh your-username@your-server-ip

# Navigate to where you want to install
cd /opt  # or /var/www

# Clone the repository
git clone https://github.com/YOUR-USERNAME/presenton.git
cd presenton

# Create .env file
nano .env
```

**Add to .env:**
```bash
JWT_SECRET_KEY=your-secure-secret-key-minimum-32-characters
LLM=ollama
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama2
CAN_CHANGE_KEYS=true
```

**Save and exit (Ctrl+X, Y, Enter)**

```bash
# Make scripts executable
chmod +x deploy.sh update.sh

# Deploy
./deploy.sh
```

### Update Existing Deployment

If you already have the project on the server:

```bash
# SSH into server
ssh your-username@your-server-ip

# Navigate to project
cd /opt/presenton  # or wherever you deployed it

# Pull latest changes
git pull

# Update deployment
./update.sh
# or manually:
docker compose stop production
docker compose build production
docker compose up -d production
```

---

## 🔄 Workflow for Future Updates

### 1. Make Changes Locally

```powershell
# Make your code changes
# Test locally in Docker development mode
```

### 2. Commit and Push

```powershell
cd D:\dev\presentaten\presenton

# Check what changed
git status

# Add changes
git add .

# Commit
git commit -m "Description of your changes"

# Push to GitHub
git push
```

### 3. Update on Server

```bash
# On your server
cd /opt/presenton
git pull
./update.sh
```

**That's it!** Your changes are live.

---

## 🔐 Security: Don't Commit Sensitive Files

### Create .gitignore

Make sure you have a `.gitignore` file:

```bash
# .env files (contain secrets)
.env
*.env

# Docker volumes
app_data/
*.db

# Node modules
node_modules/
.next/

# Python cache
__pycache__/
*.pyc
*.pyo

# IDE files
.vscode/
.idea/

# OS files
.DS_Store
Thumbs.db
```

### Your .env File

**Never commit `.env` to GitHub!** It contains:
- JWT_SECRET_KEY
- API keys
- Database passwords

**On the server**, create `.env` manually or use environment variables.

---

## 📋 Quick Setup Checklist

### On Your Local Machine:

- [ ] Create GitHub repository
- [ ] Initialize git in project
- [ ] Add `.gitignore` (exclude `.env`, `app_data/`, etc.)
- [ ] Commit and push code
- [ ] Verify code is on GitHub

### On Your Server:

- [ ] Install Git: `apt install -y git`
- [ ] Clone repository: `git clone https://github.com/YOUR-USERNAME/presenton.git`
- [ ] Create `.env` file with secrets
- [ ] Run `./deploy.sh` or manual deployment
- [ ] Test application

---

## 🚀 Complete Example

### Local (Windows):

```powershell
cd D:\dev\presentaten\presenton

# Initialize git
git init
git add .
git commit -m "Initial commit with authentication"

# Create GitHub repo first, then:
git remote add origin https://github.com/YOUR-USERNAME/presenton.git
git push -u origin main
```

### Server (Linux):

```bash
# Install git if needed
apt install -y git

# Clone
cd /opt
git clone https://github.com/YOUR-USERNAME/presenton.git
cd presenton

# Create .env
nano .env
# Add: JWT_SECRET_KEY=your-key-here
# Add: LLM=ollama
# etc.

# Deploy
chmod +x deploy.sh
./deploy.sh
```

### Future Updates:

```powershell
# Local: Make changes, commit, push
git add .
git commit -m "New feature"
git push
```

```bash
# Server: Pull and update
cd /opt/presenton
git pull
./update.sh
```

---

## 💡 Pro Tips

1. **Use branches** for testing:
   ```bash
   git checkout -b feature/new-feature
   # Make changes
   git push origin feature/new-feature
   ```

2. **Tag releases**:
   ```bash
   git tag -a v1.0.0 -m "Release with authentication"
   git push origin v1.0.0
   ```

3. **Keep .env.example** in repo:
   ```bash
   # Create .env.example (without secrets)
   cp .env .env.example
   # Edit .env.example to remove actual secrets
   git add .env.example
   ```

4. **Use GitHub Actions** for automated deployment (advanced)

---

## ✅ Advantages of GitHub Method

- ✅ **No file upload needed** - Just git pull
- ✅ **Version history** - See all changes
- ✅ **Easy rollback** - `git checkout previous-commit`
- ✅ **Collaboration** - Multiple developers can work
- ✅ **Backup** - Code is safe in the cloud
- ✅ **Professional** - Industry standard workflow

---

**This is definitely the recommended approach!** Much cleaner than manual file uploads.

