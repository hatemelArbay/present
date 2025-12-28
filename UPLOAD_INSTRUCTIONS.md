# Upload Project to Server - Instructions

## 📤 Quick Upload Methods

### Method 1: Using PowerShell Script (Easiest)

I've created a PowerShell script for you. Run it from PowerShell:

```powershell
cd D:\dev\presentaten\presenton

# Run the upload script
.\upload-to-server.ps1 -ServerIP "your-server-ip" -Username "your-username"
```

**Example:**
```powershell
.\upload-to-server.ps1 -ServerIP "192.168.1.100" -Username "root"
```

**With SSH key:**
```powershell
.\upload-to-server.ps1 -ServerIP "your-server-ip" -Username "your-username" -SSHKeyPath "C:\Users\YourName\.ssh\id_rsa"
```

---

### Method 2: Using SCP Command (Manual)

**From PowerShell or Command Prompt:**

```powershell
# Basic upload
scp -r D:\dev\presentaten\presenton your-username@your-server-ip:/opt/presenton

# With SSH key
scp -r -i C:\Users\YourName\.ssh\id_rsa D:\dev\presentaten\presenton your-username@your-server-ip:/opt/presenton
```

**Example:**
```powershell
scp -r D:\dev\presentaten\presenton root@192.168.1.100:/opt/presenton
```

---

### Method 3: Using FileZilla/WinSCP (GUI)

1. **Download FileZilla** (https://filezilla-project.org/) or **WinSCP** (https://winscp.net/)

2. **Connect to your server:**
   - Protocol: SFTP
   - Host: your-server-ip
   - Username: your-username
   - Password: your-password (or use SSH key)

3. **Upload:**
   - Navigate to `/opt/presenton` (or create it)
   - Upload entire `presenton` folder from `D:\dev\presentaten\presenton`

---

### Method 4: Using Git (If Your Code is in a Repository)

**On your server:**

```bash
# If project doesn't exist
cd /opt
git clone https://github.com/your-username/presenton.git
cd presenton

# If project already exists
cd /opt/presenton
git pull
```

---

## 🔑 What Information Do I Need?

To help you upload, I need:

1. **Server IP address** - e.g., `192.168.1.100` or `yourdomain.com`
2. **Username** - e.g., `root` or `your-username`
3. **Remote path** - Where to upload (usually `/opt/presenton` or `/var/www/presenton`)
4. **SSH key** (optional) - If you use key-based authentication

---

## 📝 Step-by-Step (If You Provide Details)

Once you provide your server details, I can give you the exact command to run.

**Please provide:**
- Server IP: `?`
- Username: `?`
- Remote path (optional, default: `/opt/presenton`): `?`

---

## ✅ After Upload

Once uploaded, SSH into your server and run:

```bash
cd /opt/presenton  # or your upload path
chmod +x update.sh
./update.sh
```

Or manually:

```bash
docker compose stop production
docker compose build production
docker compose up -d production
docker compose logs -f production
```

---

## 🐛 Troubleshooting

### "SCP not found" Error

Install OpenSSH:
```powershell
# Windows 10/11
Add-WindowsCapability -Online -Name OpenSSH.Client
```

Or install Git for Windows (includes OpenSSH).

### "Permission denied" Error

- Check username is correct
- Try using `root` user
- Check SSH key permissions
- Verify server allows SSH connections

### "Connection refused" Error

- Check server IP is correct
- Verify SSH service is running on server
- Check firewall allows SSH (port 22)

---

**Please provide your server details and I'll give you the exact command!**

