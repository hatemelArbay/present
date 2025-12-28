# Quick GitHub Setup Steps

## 🚀 Step-by-Step: Push to GitHub and Deploy

### Step 1: Check Git Status

First, let's see if your project is already a git repository:

```powershell
cd D:\dev\presentaten\presenton
git status
```

### Step 2: Initialize Git (If Needed)

If not a git repo yet:

```powershell
git init
git add .
git commit -m "Initial commit with authentication features"
```

### Step 3: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `presenton` (or your choice)
3. **Don't** check "Initialize with README"
4. Click "Create repository"

### Step 4: Push to GitHub

```powershell
# Add remote (replace YOUR-USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR-USERNAME/presenton.git

# Push code
git branch -M main
git push -u origin main
```

### Step 5: Deploy on Server

```bash
# SSH into your server
ssh your-username@your-server-ip

# Clone repository
cd /opt
git clone https://github.com/YOUR-USERNAME/presenton.git
cd presenton

# Create .env file
nano .env
```

**Add to .env:**
```bash
JWT_SECRET_KEY=your-secure-key-minimum-32-characters
LLM=ollama
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama2
CAN_CHANGE_KEYS=true
```

```bash
# Deploy
chmod +x deploy.sh
./deploy.sh
```

### Step 6: Future Updates

**Local:**
```powershell
git add .
git commit -m "Your changes"
git push
```

**Server:**
```bash
cd /opt/presenton
git pull
./update.sh
```

---

## ✅ That's It!

This is the **cleanest and easiest** method for deployment and updates!

