# Next.js Dev Server Stuck - Troubleshooting Guide

## Issue: Server stuck at "✓ Starting..."

### Solution 1: Kill All Node Processes and Restart
```powershell
# Kill all Node processes
Get-Process -Name node -ErrorAction SilentlyContinue | Stop-Process -Force

# Then restart
cd servers\nextjs
npm run dev
```

### Solution 2: Clear Next.js Cache
```powershell
cd servers\nextjs
# Remove build cache
Remove-Item -Recurse -Force .next-build -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force .next -ErrorAction SilentlyContinue

# Restart
npm run dev
```

### Solution 3: Check for TypeScript Errors
```powershell
cd servers\nextjs
# Check for TypeScript errors
npx tsc --noEmit
```

### Solution 4: Check Port Availability
```powershell
# Check if port 3000 is in use
netstat -ano | findstr :3000

# If port is in use, kill the process or use a different port
# Use different port:
npm run dev -- -p 3001
```

### Solution 5: Reinstall Dependencies
```powershell
cd servers\nextjs
# Remove node_modules and reinstall
Remove-Item -Recurse -Force node_modules
Remove-Item -Force package-lock.json
npm install
npm run dev
```

### Solution 6: Check for Syntax Errors
Look for any recent file changes that might have syntax errors, especially:
- `app/(presentation-generator)/layout.tsx`
- `components/ProtectedRoute.tsx`
- `components/AuthInitializer.tsx`

### Quick Fix (Most Common)
```powershell
# 1. Stop all Node processes
Get-Process -Name node -ErrorAction SilentlyContinue | Stop-Process -Force

# 2. Clear cache
cd servers\nextjs
Remove-Item -Recurse -Force .next-build -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force .next -ErrorAction SilentlyContinue

# 3. Restart
npm run dev
```


