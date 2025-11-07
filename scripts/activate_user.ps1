# PowerShell script to activate a user account
# Usage: .\scripts\activate_user.ps1 -Email "user@example.com"

param(
    [Parameter(Mandatory=$true)]
    [string]$Email
)

Write-Host "Activating user: $Email" -ForegroundColor Yellow

$query = "UPDATE users.users SET status = 'ACTIVE', email_verified = true WHERE email = '$Email'; SELECT email, status, email_verified FROM users.users WHERE email = '$Email';"

docker-compose exec postgres psql -U students_hub -d students_hub -c $query

Write-Host "`n✅ User activated! They can now log in." -ForegroundColor Green

