# Smart Campus Route Planner - Server Restart Script
# Run this whenever you need to restart the servers cleanly

Write-Host "🔄 Smart Campus Route Planner - Clean Restart" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan

# Step 1: Kill all Python processes
Write-Host "`n1️⃣  Stopping all Python processes..." -ForegroundColor Yellow
Get-Process | Where-Object {$_.ProcessName -eq "python"} | ForEach-Object {
    Write-Host "   Killing PID: $($_.Id)" -ForegroundColor Gray
    Stop-Process -Id $_.Id -Force -ErrorAction SilentlyContinue
}

# Step 2: Wait for cleanup
Write-Host "`n2️⃣  Waiting for cleanup..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Step 3: Verify ports are clear
Write-Host "`n3️⃣  Checking ports..." -ForegroundColor Yellow
$port5000 = netstat -ano | findstr :5000 | findstr LISTENING
$port8000 = netstat -ano | findstr :8000 | findstr LISTENING

if ($port5000 -or $port8000) {
    Write-Host "   ⚠️  Some connections still in TIME_WAIT (will auto-clear)" -ForegroundColor Yellow
} else {
    Write-Host "   ✅ Ports cleared" -ForegroundColor Green
}

# Step 4: Start Backend Server
Write-Host "`n4️⃣  Starting Backend Server (port 5000)..." -ForegroundColor Yellow
$backendPath = "E:\RVCE\IS II YEAR\RV - 3rd SEM\PROJECTS\DSA PART B\SmartCampusRoutePlanner\backend"
$pythonPath = "E:\RVCE\IS II YEAR\RV - 3rd SEM\PROJECTS\DSA PART B\.venv\Scripts\python.exe"

Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; & '$pythonPath' api.py" -WindowStyle Normal
Start-Sleep -Seconds 2

# Step 5: Start Frontend Server
Write-Host "5️⃣  Starting Frontend Server (port 8000)..." -ForegroundColor Yellow
$frontendPath = "E:\RVCE\IS II YEAR\RV - 3rd SEM\PROJECTS\DSA PART B\SmartCampusRoutePlanner"

Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$frontendPath'; & '$pythonPath' frontend_server.py" -WindowStyle Normal
Start-Sleep -Seconds 3

# Step 6: Verify servers are running
Write-Host "`n6️⃣  Verifying servers..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:5000/api/health" -TimeoutSec 5
    Write-Host "   ✅ Backend: $($health.service)" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Backend not responding" -ForegroundColor Red
}

try {
    $frontend = Invoke-WebRequest -Uri "http://localhost:8000" -TimeoutSec 5 -UseBasicParsing
    Write-Host "   ✅ Frontend: Responding" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Frontend not responding" -ForegroundColor Red
}

Write-Host "`n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "🚀 Servers Starting!" -ForegroundColor Green
Write-Host "`n📍 Open in browser:" -ForegroundColor Cyan
Write-Host "   Main App:    http://localhost:8000" -ForegroundColor White
Write-Host "   Admin Panel: http://localhost:8000/admin.html" -ForegroundColor White
Write-Host "`n💡 Tip: Press Ctrl+C in server windows to stop them" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
