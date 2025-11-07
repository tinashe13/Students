# Fix .env file encoding issue on Windows
# Docker Compose requires UTF-8 encoding, but PowerShell sometimes creates UTF-16

Write-Host "Fixing .env file encoding..." -ForegroundColor Yellow

if (Test-Path .env) {
    # Backup existing .env
    Copy-Item .env .env.backup -ErrorAction SilentlyContinue
    Write-Host "Backed up existing .env to .env.backup" -ForegroundColor Gray
}

if (Test-Path .env.example) {
    # Copy with UTF-8 encoding (no BOM)
    Get-Content .env.example -Raw | Set-Content .env -Encoding UTF8 -NoNewline
    Write-Host "✓ Created .env with UTF-8 encoding" -ForegroundColor Green
} else {
    Write-Host "Error: .env.example not found!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Done! You can now run: docker-compose up -d" -ForegroundColor Cyan

