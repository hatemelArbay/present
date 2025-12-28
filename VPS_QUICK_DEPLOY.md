# Quick VPS Deployment Guide

Since you already have a VPS with terminal access, follow these steps:

## 🚀 Quick Deployment Steps

### Step 1: Connect to Your VPS

```bash
ssh your-username@your-server-ip
# or
ssh root@your-server-ip
```

### Step 2: Upload Your Project

**Option A: Using Git (Recommended)**
```bash
cd /opt  # or /var/www or wherever you prefer
git clone https://github.com/your-username/presenton.git
cd presenton
```

**Option B: Using SCP from Your Local Machine**
```bash
# From your Windows machine (PowerShell)
scp -r D:\dev\presentaten\presenton your-username@your-server-ip:/opt/presenton
```

**Option C: Using FileZilla/WinSCP**
- Connect via SFTP
- Upload the entire `presenton` folder to `/opt/presenton` (or your preferred location)

### Step 3: Install Docker (If Not Already Installed)

```bash
# Check if Docker is installed
docker --version

# If not installed, run:
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
systemctl start docker
systemctl enable docker

# Install Docker Compose plugin
apt install -y docker-compose-plugin
# or if that doesn't work:
pip install docker-compose
```

### Step 4: Create .env File

```bash
cd /opt/presenton  # or wherever you uploaded the project
nano .env
```

Paste this (or use the deploy script to auto-generate):

```bash
# Authentication (REQUIRED)
JWT_SECRET_KEY=your-secure-secret-key-minimum-32-characters-long

# Generate a secure key with:
# openssl rand -hex 32

# AI Model Configuration
# Use Ollama (included in Docker, no API keys needed)
LLM=ollama
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# Other Settings
CAN_CHANGE_KEYS=true
DISABLE_ANONYMOUS_TRACKING=false
```

Save and exit (Ctrl+X, then Y, then Enter)

### Step 5: Run Deployment Script

```bash
chmod +x deploy.sh
./deploy.sh
```

**OR manually:**

```bash
# Build the image
docker compose build production

# Start the container
docker compose up -d production

# Check status
docker compose ps
docker compose logs -f production
```

### Step 6: Access Your Application

Once the container is running, access it at:
- `http://your-server-ip:5000`
- Or configure a domain/subdomain to point to it

## 🔧 Configure Firewall

```bash
# If using UFW
ufw allow 5000/tcp
ufw status

# If using iptables
iptables -A INPUT -p tcp --dport 5000 -j ACCEPT
```

## 🌐 Set Up Domain (Optional)

If you want to use a domain instead of IP:

### Using cPanel (If Available)

1. Create subdomain: `presenton.yourdomain.com`
2. In cPanel → Apache Configuration → Include Editor
3. Add reverse proxy configuration

### Using Nginx

```bash
nano /etc/nginx/sites-available/presenton
```

Add:
```nginx
server {
    listen 80;
    server_name presenton.yourdomain.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Enable:
```bash
ln -s /etc/nginx/sites-available/presenton /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx
```

## 📊 Useful Commands

```bash
# View logs
docker compose logs -f production

# Restart container
docker compose restart production

# Stop container
docker compose stop production

# Check resource usage
docker stats

# Update application
cd /opt/presenton
git pull  # if using Git
docker compose build production
docker compose up -d production
```

## 🐛 Troubleshooting

### Container Won't Start
```bash
docker compose logs production
docker compose ps
```

### Port Already in Use
```bash
# Check what's using port 5000
netstat -tulpn | grep 5000

# Change port in docker-compose.yml
# Edit: ports: - "8080:80" (use 8080 instead)
```

### Out of Memory
```bash
# Check memory
free -h

# Check Docker usage
docker stats
```

## ✅ Quick Checklist

- [ ] Connected to VPS via SSH
- [ ] Project files uploaded
- [ ] Docker installed
- [ ] .env file created with JWT_SECRET_KEY
- [ ] Container built and running
- [ ] Firewall allows port 5000
- [ ] Can access http://your-server-ip:5000

---

**That's it!** Your application should be running. The first startup may take a few minutes as Next.js compiles.

