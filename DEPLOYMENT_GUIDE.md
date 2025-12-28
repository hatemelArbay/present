# Deployment Guide - Hosting Presenton on WHM Server

This guide explains how to deploy the Presenton Docker application on a WHM/cPanel server or any Linux server.

## ⚠️ Important Considerations

### WHM/cPanel Limitations

**Most WHM/cPanel shared hosting does NOT support Docker** because:
- Docker requires root access
- Shared hosting environments don't allow Docker
- cPanel is typically for shared hosting, not VPS/dedicated servers

### Options

1. **VPS/Dedicated Server with WHM** - If you have root access, you can install Docker
2. **Cloud VPS** (Recommended) - DigitalOcean, Linode, AWS EC2, etc.
3. **Docker Hosting Services** - Railway, Render, Fly.io, etc.

## 📋 Prerequisites

- **Server with root/SSH access** (VPS or dedicated server)
- **Linux OS** (Ubuntu 20.04+ recommended)
- **Minimum 4GB RAM** (8GB+ recommended for AI models)
- **50GB+ disk space** (for Docker images and models)
- **Docker and Docker Compose installed**

## 🚀 Step-by-Step Deployment

### Step 1: Prepare Your Server

#### Connect to Your Server

```bash
ssh root@your-server-ip
# or
ssh your-username@your-server-ip
```

#### Update System

```bash
apt update && apt upgrade -y
```

### Step 2: Install Docker

#### Install Docker Engine

```bash
# Remove old versions
apt remove docker docker-engine docker.io containerd runc

# Install prerequisites
apt install -y \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# Add Docker's official GPG key
mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Set up repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker
apt update
apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Start Docker
systemctl start docker
systemctl enable docker

# Verify installation
docker --version
docker compose version
```

### Step 3: Upload Your Project

#### Option A: Using Git (Recommended)

```bash
# Install Git if not installed
apt install -y git

# Clone your repository
cd /opt  # or /var/www or your preferred directory
git clone https://github.com/your-username/presenton.git
cd presenton
```

#### Option B: Using SCP/SFTP

```bash
# From your local machine
scp -r /path/to/presenton root@your-server-ip:/opt/presenton
```

### Step 4: Configure Environment Variables

#### Create `.env` File

```bash
cd /opt/presenton
nano .env
```

#### Add Required Variables

```bash
# Authentication (REQUIRED)
JWT_SECRET_KEY=your-very-secure-secret-key-minimum-32-characters-long

# Generate a secure key:
# openssl rand -hex 32

# AI Model Configuration
# Option 1: Use Ollama (included in Docker, no API keys needed)
LLM=ollama
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# Option 2: Use OpenAI
# LLM=openai
# OPENAI_API_KEY=your-openai-api-key
# OPENAI_MODEL=gpt-4

# Option 3: Use Google
# LLM=google
# GOOGLE_API_KEY=your-google-api-key
# GOOGLE_MODEL=gemini-pro

# Database (optional, defaults to SQLite)
# DATABASE_URL=sqlite+aiosqlite:///./container.db

# Other Settings
CAN_CHANGE_KEYS=true
PEXELS_API_KEY=your-pexels-api-key-optional
DISABLE_ANONYMOUS_TRACKING=false
```

#### Set Proper Permissions

```bash
chmod 600 .env  # Only owner can read/write
```

### Step 5: Build and Run Docker Container

#### Build Production Image

```bash
docker compose build production
```

#### Start Container

```bash
# Run in foreground (for testing)
docker compose up production

# Or run in background (recommended)
docker compose up -d production
```

#### Check Status

```bash
docker compose ps
docker compose logs -f production
```

### Step 6: Configure Firewall

#### Allow Required Ports

```bash
# If using UFW
ufw allow 5000/tcp
ufw allow 22/tcp  # SSH
ufw enable

# If using iptables
iptables -A INPUT -p tcp --dport 5000 -j ACCEPT
iptables -A INPUT -p tcp --dport 22 -j ACCEPT
```

### Step 7: Set Up Domain/Subdomain (Optional)

#### If Using WHM/cPanel

1. **Create Subdomain in cPanel:**
   - Go to cPanel → Subdomains
   - Create subdomain: `presenton.yourdomain.com`
   - Point to: `/opt/presenton` (or your installation path)

2. **Configure Reverse Proxy:**
   - In cPanel, go to Apache Configuration
   - Add reverse proxy rules to forward requests to `http://localhost:5000`

#### If Using Nginx (Standalone)

Create nginx configuration:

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
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 30m;
        proxy_connect_timeout 30m;
    }
}
```

Enable site:

```bash
ln -s /etc/nginx/sites-available/presenton /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx
```

### Step 8: Set Up SSL Certificate (Recommended)

#### Using Let's Encrypt

```bash
apt install -y certbot python3-certbot-nginx

# For Nginx
certbot --nginx -d presenton.yourdomain.com

# For Apache (if using cPanel)
certbot --apache -d presenton.yourdomain.com
```

### Step 9: Set Up Auto-Start on Reboot

#### Create Systemd Service

```bash
nano /etc/systemd/system/presenton.service
```

Add:

```ini
[Unit]
Description=Presenton Docker Compose
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/presenton
ExecStart=/usr/bin/docker compose up -d production
ExecStop=/usr/bin/docker compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

Enable service:

```bash
systemctl daemon-reload
systemctl enable presenton.service
systemctl start presenton.service
```

## 🔧 Management Commands

### View Logs

```bash
docker compose logs -f production
```

### Restart Container

```bash
docker compose restart production
```

### Stop Container

```bash
docker compose stop production
```

### Update Application

```bash
cd /opt/presenton
git pull  # If using Git
docker compose build production
docker compose up -d production
```

### Check Resource Usage

```bash
docker stats
df -h  # Check disk space
free -h  # Check memory
```

## 🌐 Access Your Application

Once deployed, access your application at:

- **Direct IP:** `http://your-server-ip:5000`
- **Domain:** `http://presenton.yourdomain.com` (if configured)
- **HTTPS:** `https://presenton.yourdomain.com` (if SSL configured)

## 🐛 Troubleshooting

### Container Won't Start

```bash
# Check logs
docker compose logs production

# Check if port is in use
netstat -tulpn | grep 5000

# Check Docker status
systemctl status docker
```

### Out of Memory

```bash
# Check memory usage
free -h
docker stats

# If needed, add swap space
fallocate -l 4G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
echo '/swapfile none swap sw 0 0' | tee -a /etc/fstab
```

### Database Issues

```bash
# Check database file
ls -lh /opt/presenton/app_data/fastapi.db

# Run migration if needed
docker compose exec production python /app/servers/fastapi/migrate_add_user_id.py
```

### Can't Access from Browser

1. **Check firewall:**
   ```bash
   ufw status
   iptables -L -n
   ```

2. **Check if container is running:**
   ```bash
   docker compose ps
   ```

3. **Check if port is listening:**
   ```bash
   netstat -tulpn | grep 5000
   ```

4. **Test locally on server:**
   ```bash
   curl http://localhost:5000
   ```

## 📊 Monitoring

### Set Up Basic Monitoring

```bash
# Install monitoring tools
apt install -y htop iotop

# Monitor in real-time
htop
```

### Check Application Health

```bash
# Health check endpoint (if available)
curl http://localhost:5000/api/health

# Check container health
docker ps --format "table {{.Names}}\t{{.Status}}"
```

## 🔒 Security Best Practices

1. **Use strong JWT_SECRET_KEY**
2. **Keep Docker updated:** `apt update && apt upgrade`
3. **Use firewall:** Only open necessary ports
4. **Regular backups:** Backup database and app_data
5. **Monitor logs:** Check for suspicious activity
6. **Use HTTPS:** Always use SSL certificates
7. **Limit SSH access:** Use key-based authentication

## 💾 Backup Strategy

### Backup Database

```bash
# Create backup script
nano /opt/presenton/backup.sh
```

Add:

```bash
#!/bin/bash
BACKUP_DIR="/opt/backups/presenton"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

# Backup database
docker compose exec -T production sqlite3 /app/app_data/fastapi.db ".backup '/tmp/db_backup.db'"
docker compose cp production:/tmp/db_backup.db $BACKUP_DIR/db_$DATE.db

# Backup app_data
tar -czf $BACKUP_DIR/app_data_$DATE.tar.gz /opt/presenton/app_data

# Keep only last 7 days
find $BACKUP_DIR -type f -mtime +7 -delete

echo "Backup completed: $DATE"
```

Make executable:

```bash
chmod +x /opt/presenton/backup.sh
```

### Schedule Daily Backups

```bash
crontab -e
```

Add:

```
0 2 * * * /opt/presenton/backup.sh >> /var/log/presenton-backup.log 2>&1
```

## 📝 Notes

- **First-time startup** may take 5-10 minutes as Next.js compiles
- **AI models** (Ollama) will download on first use
- **Disk space** will increase as models are downloaded
- **Memory usage** will be high when AI models are active

## 🆘 Getting Help

If you encounter issues:

1. Check Docker logs: `docker compose logs production`
2. Check system logs: `journalctl -u docker`
3. Verify environment variables: `docker compose exec production env | grep JWT`
4. Check resource usage: `docker stats`

## ✅ Deployment Checklist

- [ ] Docker and Docker Compose installed
- [ ] Project files uploaded to server
- [ ] `.env` file created with all required variables
- [ ] JWT_SECRET_KEY set (minimum 32 characters)
- [ ] Container built successfully
- [ ] Container running and accessible
- [ ] Firewall configured
- [ ] Domain/subdomain configured (optional)
- [ ] SSL certificate installed (recommended)
- [ ] Auto-start service configured
- [ ] Backup strategy in place

---

**Need help?** Check the logs first, then review the troubleshooting section above.

