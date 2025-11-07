# Windows Setup Guide

## Quick Start for Windows Users

Since `make` is not available on Windows by default, use the PowerShell script or direct commands below.

### Option 1: Use PowerShell Script (Recommended)

```powershell
# View available commands
.\scripts\dev.ps1 help

# Start services
.\scripts\dev.ps1 up

# Install dependencies
.\scripts\dev.ps1 install

# Run migrations
.\scripts\dev.ps1 migrate

# Seed database
.\scripts\dev.ps1 seed

# Run tests
.\scripts\dev.ps1 test
```

### Option 2: Direct Commands

If you prefer to run commands directly:

#### 1. Start Infrastructure

```powershell
docker-compose up -d
```

#### 2. Install Dependencies

```powershell
# Create virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install --upgrade pip
pip install -e ".[dev]"
```

#### 3. Run Migrations

```powershell
# Local (if app is not in Docker yet)
alembic upgrade head

# Or in Docker
docker-compose exec app alembic upgrade head
```

#### 4. Seed Database

```powershell
# Local
python scripts/seed_data.py

# Or in Docker
docker-compose exec app python scripts/seed_data.py
```

#### 5. Start Application

```powershell
# Local with hot reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or use Docker
docker-compose up app
```

## Common Commands Reference

### Docker Operations

```powershell
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f app

# Restart app
docker-compose restart app

# Rebuild app
docker-compose up -d --build app
```

### Database Operations

```powershell
# Run migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "description"

# Rollback migration
alembic downgrade -1

# Access database shell
docker-compose exec postgres psql -U students_hub -d students_hub

# Seed database
python scripts/seed_data.py
```

### Testing

```powershell
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html --cov-report=term-missing

# Run specific test file
pytest tests/unit/test_users.py -v
```

### Code Quality

```powershell
# Format code
ruff format app/

# Fix linting issues
ruff check --fix app/

# Check types
mypy app/

# Run pre-commit hooks
pre-commit run --all-files
```

### Cleanup

```powershell
# Remove Python cache
Get-ChildItem -Path . -Include __pycache__ -Recurse -Force | Remove-Item -Force -Recurse

# Remove pytest cache
Get-ChildItem -Path . -Include .pytest_cache -Recurse -Force | Remove-Item -Force -Recurse

# Clean all
.\scripts\dev.ps1 clean
```

## Installing Make on Windows (Optional)

If you want to use the Makefile commands, you can install `make`:

### Option 1: Using Chocolatey

```powershell
# Install Chocolatey (if not installed)
Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# Install make
choco install make
```

### Option 2: Using Scoop

```powershell
# Install Scoop (if not installed)
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
irm get.scoop.sh | iex

# Install make
scoop install make
```

### Option 3: WSL (Windows Subsystem for Linux)

```powershell
# Install WSL
wsl --install

# Then use Linux commands inside WSL
wsl
make up
```

## Quick Start Summary

```powershell
# 1. Clone repository
git clone <repo-url>
cd students-hub

# 2. Copy environment file
Copy-Item .env.example .env

# 3. Start services
docker-compose up -d

# 4. Wait for services (about 30 seconds)
Start-Sleep -Seconds 30

# 5. Check services are running
docker-compose ps

# 6. Create virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 7. Install dependencies
pip install -e ".[dev]"

# 8. Run migrations
alembic upgrade head

# 9. Seed database
python scripts/seed_data.py

# 10. Start application
uvicorn app.main:app --reload

# 11. Open browser
Start-Process "http://localhost:8000/docs"
```

## Troubleshooting

### .env File Encoding Error

If you see an error like:
```
failed to read .env: unexpected character "�" in variable name
```

**Cause**: The `.env` file was saved with UTF-16 encoding instead of UTF-8.

**Solution**:
```powershell
# Option 1: Use the fix script
.\scripts\fix-env-encoding.ps1

# Option 2: Manually fix
Remove-Item .env
Get-Content .env.example | Set-Content .env -Encoding UTF8
```

**Prevention**: Always copy `.env.example` using `Get-Content` and `Set-Content` with `-Encoding UTF8` flag, not PowerShell's `>` or `>>` operators.

### Python Virtual Environment

If activation fails, you may need to change execution policy:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Docker Issues

```powershell
# Restart Docker Desktop
Restart-Service docker

# Check Docker is running
docker ps

# Remove all containers and volumes
docker-compose down -v
```

### Port Already in Use

```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID with actual process ID)
taskkill /PID <PID> /F
```

### Database Connection Issues

```powershell
# Ensure PostgreSQL container is running
docker-compose ps postgres

# Check PostgreSQL logs
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres
```

## IDE Setup (VS Code)

Recommended extensions:
- Python
- Pylance
- Docker
- SQLTools
- Thunder Client (for API testing)

### VS Code Settings

Create `.vscode/settings.json`:

```json
{
    "python.defaultInterpreterPath": ".venv\\Scripts\\python.exe",
    "python.linting.enabled": true,
    "python.linting.ruffEnabled": true,
    "python.formatting.provider": "black",
    "[python]": {
        "editor.formatOnSave": true,
        "editor.codeActionsOnSave": {
            "source.organizeImports": true
        }
    }
}
```

## Access Points

After setup, access:

- **API Documentation**: http://localhost:8000/docs
- **Grafana**: http://localhost:3000 (admin/admin)
- **Jaeger UI**: http://localhost:16686
- **MinIO Console**: http://localhost:9001 (minioadmin/minioadmin)
- **Keycloak**: http://localhost:8080 (admin/admin)

## Test Accounts

After seeding:

- **Admin**: admin@studentshub.com / admin123
- **Landlord**: landlord@example.com / password123
- **Students**: student1-5@university.edu / student123

