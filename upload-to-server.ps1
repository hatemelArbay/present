# PowerShell Script to Upload Presenton to Server
# Run this from your Windows machine

param(
    [Parameter(Mandatory=$true)]
    [string]$ServerIP,
    
    [Parameter(Mandatory=$true)]
    [string]$Username,
    
    [Parameter(Mandatory=$false)]
    [string]$RemotePath = "/opt/presenton",
    
    [Parameter(Mandatory=$false)]
    [string]$SSHKeyPath = $null
)

Write-Host "🚀 Uploading Presenton to Server" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check if SCP is available (usually comes with Git or OpenSSH)
$scpPath = Get-Command scp -ErrorAction SilentlyContinue
if (-not $scpPath) {
    Write-Host "❌ Error: SCP not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install one of the following:" -ForegroundColor Yellow
    Write-Host "1. Git for Windows (includes OpenSSH): https://git-scm.com/download/win"
    Write-Host "2. OpenSSH for Windows (Windows 10+): Add-WindowsCapability -Online -Name OpenSSH.Client"
    Write-Host ""
    exit 1
}

$projectPath = $PSScriptRoot
if (-not $projectPath) {
    $projectPath = Get-Location
}

Write-Host "📁 Project Path: $projectPath" -ForegroundColor Green
Write-Host "🖥️  Server: $Username@$ServerIP" -ForegroundColor Green
Write-Host "📂 Remote Path: $RemotePath" -ForegroundColor Green
Write-Host ""

# Confirm before proceeding
$confirm = Read-Host "Continue with upload? (Y/N)"
if ($confirm -ne "Y" -and $confirm -ne "y") {
    Write-Host "Upload cancelled." -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "📤 Uploading files..." -ForegroundColor Cyan
Write-Host "This may take a few minutes depending on your connection..." -ForegroundColor Yellow
Write-Host ""

# Build SCP command
$scpCommand = "scp"
$scpArgs = @()

# Add SSH key if provided
if ($SSHKeyPath) {
    $scpArgs += "-i"
    $scpArgs += $SSHKeyPath
}

# Add recursive flag
$scpArgs += "-r"

# Add source and destination
$scpArgs += "$projectPath\*"
$scpArgs += "${Username}@${ServerIP}:${RemotePath}/"

# Execute SCP
try {
    & $scpPath.Source $scpArgs
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "✅ Upload successful!" -ForegroundColor Green
        Write-Host ""
        Write-Host "📝 Next steps on your server:" -ForegroundColor Cyan
        Write-Host "   1. SSH into server: ssh $Username@$ServerIP" -ForegroundColor White
        Write-Host "   2. Navigate: cd $RemotePath" -ForegroundColor White
        Write-Host "   3. Run update: chmod +x update.sh && ./update.sh" -ForegroundColor White
        Write-Host ""
    } else {
        Write-Host ""
        Write-Host "❌ Upload failed. Check your credentials and connection." -ForegroundColor Red
        Write-Host ""
        Write-Host "Common issues:" -ForegroundColor Yellow
        Write-Host "  - Wrong username or IP address" -ForegroundColor White
        Write-Host "  - SSH key not authorized" -ForegroundColor White
        Write-Host "  - Firewall blocking connection" -ForegroundColor White
        Write-Host "  - Insufficient permissions on server" -ForegroundColor White
        exit 1
    }
} catch {
    Write-Host ""
    Write-Host "❌ Error during upload: $_" -ForegroundColor Red
    exit 1
}

