# PowerShell Development Script for Windows
# Alternative to Makefile commands

param(
    [Parameter(Position=0)]
    [string]$Command = "help"
)

function Show-Help {
    Write-Host "Students Hub - Development Commands" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Usage: .\scripts\dev.ps1 <command>" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Available commands:" -ForegroundColor Green
    Write-Host "  install       - Install Python dependencies"
    Write-Host "  up            - Start all Docker services"
    Write-Host "  down          - Stop all Docker services"
    Write-Host "  logs          - View logs from all services"
    Write-Host "  migrate       - Run database migrations"
    Write-Host "  migrate-down  - Rollback last migration"
    Write-Host "  migration     - Create new migration (use: .\scripts\dev.ps1 migration 'description')"
    Write-Host "  seed          - Load seed data"
    Write-Host "  test          - Run tests"
    Write-Host "  lint          - Run linters"
    Write-Host "  format        - Format code"
    Write-Host "  clean         - Clean up cache files"
    Write-Host "  shell         - Open Python shell"
    Write-Host "  db-shell      - Open PostgreSQL shell"
    Write-Host "  restart       - Restart app service"
    Write-Host "  rebuild       - Rebuild and restart app"
    Write-Host ""
}

function Install-Dependencies {
    Write-Host "Installing dependencies..." -ForegroundColor Green
    python -m pip install --upgrade pip
    pip install -e ".[dev]"
    pre-commit install
}

function Start-Services {
    Write-Host "Starting all services..." -ForegroundColor Green
    docker-compose up -d
}

function Stop-Services {
    Write-Host "Stopping all services..." -ForegroundColor Green
    docker-compose down
}

function Show-Logs {
    Write-Host "Showing logs..." -ForegroundColor Green
    docker-compose logs -f
}

function Run-Migrations {
    Write-Host "Running migrations..." -ForegroundColor Green
    docker-compose exec app alembic upgrade head
}

function Rollback-Migration {
    Write-Host "Rolling back migration..." -ForegroundColor Green
    docker-compose exec app alembic downgrade -1
}

function Create-Migration {
    param([string]$Message)
    if (-not $Message) {
        Write-Host "Error: Please provide migration message" -ForegroundColor Red
        Write-Host "Usage: .\scripts\dev.ps1 migration 'your message'" -ForegroundColor Yellow
        exit 1
    }
    Write-Host "Creating migration: $Message" -ForegroundColor Green
    docker-compose exec app alembic revision --autogenerate -m "$Message"
}

function Seed-Database {
    Write-Host "Seeding database..." -ForegroundColor Green
    docker-compose exec app python scripts/seed_data.py
}

function Run-Tests {
    Write-Host "Running tests..." -ForegroundColor Green
    pytest tests/ -v
}

function Run-Linters {
    Write-Host "Running linters..." -ForegroundColor Green
    ruff check app/
    mypy app/
}

function Format-Code {
    Write-Host "Formatting code..." -ForegroundColor Green
    ruff format app/
    ruff check --fix app/
}

function Clean-Project {
    Write-Host "Cleaning up..." -ForegroundColor Green
    Get-ChildItem -Path . -Include __pycache__,*.pyc,.pytest_cache,.ruff_cache,.mypy_cache -Recurse -Force | Remove-Item -Force -Recurse -ErrorAction SilentlyContinue
    if (Test-Path htmlcov) { Remove-Item htmlcov -Recurse -Force }
    if (Test-Path .coverage) { Remove-Item .coverage -Force }
}

function Open-Shell {
    Write-Host "Opening Python shell..." -ForegroundColor Green
    docker-compose exec app python
}

function Open-DbShell {
    Write-Host "Opening PostgreSQL shell..." -ForegroundColor Green
    docker-compose exec postgres psql -U students_hub -d students_hub
}

function Restart-App {
    Write-Host "Restarting app..." -ForegroundColor Green
    docker-compose restart app
}

function Rebuild-App {
    Write-Host "Rebuilding app..." -ForegroundColor Green
    docker-compose up -d --build app
}

# Command dispatcher
switch ($Command.ToLower()) {
    "help" { Show-Help }
    "install" { Install-Dependencies }
    "up" { Start-Services }
    "down" { Stop-Services }
    "logs" { Show-Logs }
    "migrate" { Run-Migrations }
    "migrate-down" { Rollback-Migration }
    "migration" { Create-Migration -Message $args[0] }
    "seed" { Seed-Database }
    "test" { Run-Tests }
    "lint" { Run-Linters }
    "format" { Format-Code }
    "clean" { Clean-Project }
    "shell" { Open-Shell }
    "db-shell" { Open-DbShell }
    "restart" { Restart-App }
    "rebuild" { Rebuild-App }
    default {
        Write-Host "Unknown command: $Command" -ForegroundColor Red
        Write-Host ""
        Show-Help
    }
}

