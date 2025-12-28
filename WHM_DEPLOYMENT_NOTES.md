# WHM Server Deployment - Quick Notes

## ⚠️ Important: WHM/cPanel Limitations

**Most WHM/cPanel shared hosting does NOT support Docker!**

Docker requires:
- Root/administrator access
- Ability to install system packages
- Direct server access (SSH)

### What You Need

1. **VPS (Virtual Private Server)** with root access
   - DigitalOcean Droplet ($6-12/month)
   - Linode ($5-10/month)
   - Vultr ($6-12/month)
   - AWS EC2 (pay-as-you-go)

2. **Dedicated Server** with WHM/cPanel
   - If you have this, you can install Docker

3. **Cloud Platform** (Easiest)
   - Railway.app
   - Render.com
   - Fly.io
   - These handle Docker automatically

## 🚀 Quick Start (If You Have Root Access)

### 1. Connect to Your Server

```bash
ssh root@your-server-ip
```

### 2. Upload Your Project

```bash
# Option A: Using Git
cd /opt
git clone https://github.com/your-username/presenton.git
cd presenton

# Option B: Using SCP (from your local machine)
scp -r ./presenton root@your-server-ip:/opt/presenton
```

### 3. Run Deployment Script

```bash
cd /opt/presenton
chmod +x deploy.sh
./deploy.sh
```

### 4. Access Your Application

Open in browser: `http://your-server-ip:5000`

## 📋 Manual Deployment Steps

If the script doesn't work, follow these steps:

### Step 1: Install Docker

```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
systemctl start docker
systemctl enable docker
```

### Step 2: Install Docker Compose

```bash
apt install -y docker-compose-plugin
# or
pip install docker-compose
```

### Step 3: Create .env File

```bash
nano .env
```

Add:
```bash
JWT_SECRET_KEY=$(openssl rand -hex 32)
LLM=ollama
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama2
CAN_CHANGE_KEYS=true
```

### Step 4: Build and Run

```bash
docker compose build production
docker compose up -d production
```

### Step 5: Check Status

```bash
docker compose ps
docker compose logs -f production
```

## 🔧 Configure Domain (Optional)

### Using cPanel Subdomain

1. Create subdomain: `presenton.yourdomain.com`
2. In cPanel → Apache Configuration
3. Add reverse proxy:

```apache
<VirtualHost *:80>
    ServerName presenton.yourdomain.com
    ProxyPreserveHost On
    ProxyPass / http://localhost:5000/
    ProxyPassReverse / http://localhost:5000/
</VirtualHost>
```

### Using Nginx (If Available)

```nginx
server {
    listen 80;
    server_name presenton.yourdomain.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 🔒 Security Checklist

- [ ] Firewall configured (only port 5000 open)
- [ ] Strong JWT_SECRET_KEY set
- [ ] SSH key-based authentication enabled
- [ ] Regular system updates scheduled
- [ ] SSL certificate installed (Let's Encrypt)

## 💾 Backup

```bash
# Backup database
docker compose exec production sqlite3 /app/app_data/fastapi.db ".backup /tmp/backup.db"
docker compose cp production:/tmp/backup.db ./backup_$(date +%Y%m%d).db

# Backup app_data
tar -czf app_data_backup_$(date +%Y%m%d).tar.gz ./app_data
```

## 🐛 Common Issues

### Port Already in Use

```bash
# Change port in docker-compose.yml
ports:
  - "8080:80"  # Use 8080 instead of 5000
```

### Out of Memory

```bash
# Check memory
free -h

# Add swap space
fallocate -l 4G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
```

### Can't Access from Browser

1. Check firewall: `ufw status`
2. Check if running: `docker compose ps`
3. Test locally: `curl http://localhost:5000`

## 📞 Need Help?

1. Check logs: `docker compose logs production`
2. Check system: `systemctl status docker`
3. Verify .env: `cat .env | grep JWT_SECRET_KEY`

---

**See DEPLOYMENT_GUIDE.md for detailed instructions.**

