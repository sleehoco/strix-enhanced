# Strix Enhanced - Production Local Startup Script
# This script starts the full production stack locally

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "🦉 Strix Enhanced - Production Stack Startup" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

# Check if Docker is running
Write-Host "Checking Docker status..." -ForegroundColor Yellow
try {
    docker ps | Out-Null
    Write-Host "✓ Docker is running`n" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker is not running. Starting Docker Desktop..." -ForegroundColor Red
    Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    Write-Host "Waiting for Docker to start (30 seconds)..." -ForegroundColor Yellow
    Start-Sleep -Seconds 30
}

# Check if .env exists
if (-Not (Test-Path ".env")) {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env file created`n" -ForegroundColor Green
    Write-Host "⚠️  Please edit .env and add your LLM_API_KEY`n" -ForegroundColor Yellow
}

# Stop any existing containers
Write-Host "Stopping existing containers..." -ForegroundColor Yellow
docker-compose down 2>$null

# Build and start services
Write-Host "`nBuilding and starting services..." -ForegroundColor Yellow
Write-Host "This may take a few minutes on first run...`n" -ForegroundColor Cyan

docker-compose up -d --build

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n============================================================" -ForegroundColor Green
    Write-Host "✅ Strix Enhanced is running!" -ForegroundColor Green
    Write-Host "============================================================`n" -ForegroundColor Green
    
    Write-Host "Services:" -ForegroundColor Cyan
    Write-Host "  📊 Dashboard:  http://localhost:8080" -ForegroundColor White
    Write-Host "  🗄️  PostgreSQL: localhost:5432" -ForegroundColor White
    Write-Host "  📦 Redis:      localhost:6379" -ForegroundColor White
    
    Write-Host "`nUseful commands:" -ForegroundColor Cyan
    Write-Host "  View logs:     docker-compose logs -f" -ForegroundColor White
    Write-Host "  Stop services: docker-compose down" -ForegroundColor White
    Write-Host "  Restart:       docker-compose restart" -ForegroundColor White
    
    Write-Host "`n============================================================`n" -ForegroundColor Green
    
    # Open browser
    Start-Sleep -Seconds 5
    Write-Host "Opening dashboard in browser..." -ForegroundColor Yellow
    Start-Process "http://localhost:8080"
    
} else {
    Write-Host "`n✗ Failed to start services. Check logs with:" -ForegroundColor Red
    Write-Host "  docker-compose logs`n" -ForegroundColor White
}
