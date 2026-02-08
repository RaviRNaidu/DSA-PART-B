# Smart Campus Route Planner - Stop All Servers

Write-Host "🛑 Stopping Smart Campus Route Planner Servers" -ForegroundColor Red
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Red

# Kill all Python processes
Get-Process | Where-Object {$_.ProcessName -eq "python"} | ForEach-Object {
    Write-Host "Killing PID: $($_.Id)" -ForegroundColor Gray
    Stop-Process -Id $_.Id -Force -ErrorAction SilentlyContinue
}

Write-Host "`n✅ All servers stopped" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Red
