# Lets a friend in another place try the system over the internet. For practice with demo students only.
#
# Run it in PowerShell, from the project folder:
#     powershell -ExecutionPolicy Bypass -File .\share-online.ps1
# Press Ctrl + C to stop sharing. The link is different every time.
#
# It uses its own database, coerr_demo. It never opens your normal database, coerr, for your friend.
#     friend -> Cloudflare (https) -> port 4173 (finished pages) -> port 8001 (Django) -> coerr_demo

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$python = "$root\backend\.venv\Scripts\python.exe"
$log = Join-Path $env:TEMP "coerr-tunnel-$PID.log"
$tunnel = $null
$django = $null

# A new install may not be in PATH until you open a new terminal, so look in its folder too.
$cloudflared = "${env:ProgramFiles(x86)}\cloudflared\cloudflared.exe"
if (-not (Test-Path $cloudflared)) {
    $found = Get-Command cloudflared -ErrorAction SilentlyContinue
    if (-not $found) { throw 'cloudflared is missing. Install it: winget install --id Cloudflare.cloudflared' }
    $cloudflared = $found.Source
}

# Another copy on these ports could be using the normal database. Do not share that one.
if (Get-NetTCPConnection -State Listen -LocalPort 4173, 8001 -ErrorAction SilentlyContinue) {
    throw 'Port 4173 or 8001 is already used. Stop share-wifi.ps1 or the other copy of this script first.'
}

# These win over backend\.env, only while this script runs. The .env file is not changed.
$names = 'DB_NAME', 'DEBUG', 'ALLOWED_HOSTS', 'CSRF_TRUSTED_ORIGINS'
$before = @{}
foreach ($name in $names) { $before[$name] = [Environment]::GetEnvironmentVariable($name) }

try {
    Write-Host 'Preparing the pages...'
    Set-Location "$root\frontend"
    npm.cmd run build
    if ($LASTEXITCODE -ne 0) { throw 'The pages could not be built. Read the error above.' }

    Write-Host 'Preparing the practice database...'
    Set-Location "$root\backend"
    & $python manage.py shell --no-imports -c "from django.db import connection; connection.cursor().execute('CREATE DATABASE IF NOT EXISTS coerr_demo CHARACTER SET utf8mb4')"
    if ($LASTEXITCODE -ne 0) { throw 'The practice database could not be created. Is MySQL running?' }

    $env:DB_NAME = 'coerr_demo'
    $env:DEBUG = '0' # hide full errors from strangers
    & $python manage.py migrate --verbosity 0
    if ($LASTEXITCODE -ne 0) { throw 'The tables could not be prepared. Read the error above.' }

    # First time only: make the login for your friend, then add the made-up students.
    & $python manage.py shell --no-imports -c "from django.contrib.auth.models import User; raise SystemExit(0 if User.objects.filter(is_staff=True).exists() else 3)"
    if ($LASTEXITCODE -eq 3) {
        Write-Host 'Make a login for your friend. Use a new, strong password, not your own.' -ForegroundColor Yellow
        & $python manage.py createsuperuser
        if ($LASTEXITCODE -ne 0) { throw 'The login was not created. Run the script again.' }
    }
    elseif ($LASTEXITCODE -ne 0) { throw 'The practice database could not be read. Read the error above.' }

    & $python manage.py shell --no-imports -c "from school.models import Intake, Student; raise SystemExit(0 if Intake.objects.exists() or Student.objects.exists() else 3)"
    if ($LASTEXITCODE -eq 3) {
        & $python manage.py seed_demo
        if ($LASTEXITCODE -ne 0) { throw 'The made-up students could not be added. Read the error above.' }
    }
    elseif ($LASTEXITCODE -ne 0) { throw 'The practice database could not be read. Read the error above.' }

    Write-Host 'Asking Cloudflare for a link...'
    $tunnel = Start-Process $cloudflared -NoNewWindow -PassThru -RedirectStandardError $log `
        -ArgumentList 'tunnel', '--no-autoupdate', '--url', 'http://127.0.0.1:4173'
    $url = $null
    for ($i = 0; $i -lt 60 -and -not $url; $i++) {
        Start-Sleep -Milliseconds 500
        if ($tunnel.HasExited) { break }
        $match = Select-String -Path $log -Pattern 'https://[a-z0-9]+(-[a-z0-9]+)+\.trycloudflare\.com' |
            Select-Object -First 1
        if ($match) { $url = $match.Matches[0].Value }
    }
    if (-not $url) {
        Get-Content $log -Tail 10 | Write-Host
        throw 'Cloudflare did not give a link. Check your internet and try again.'
    }

    # Cloudflare gives the link before it works. Wait until its address can be found on the internet.
    Write-Host 'Waiting until the link works. This can take a few minutes...'
    $ready = $false
    $stopAt = (Get-Date).AddMinutes(5)
    while (-not $ready -and (Get-Date) -lt $stopAt -and -not $tunnel.HasExited) {
        Start-Sleep -Seconds 5
        try {
            $answer = Invoke-RestMethod -TimeoutSec 10 -Headers @{ Accept = 'application/dns-json' } `
                -Uri "https://cloudflare-dns.com/dns-query?name=$(([Uri]$url).Host)&type=A"
            if ($answer -is [byte[]]) { $answer = [Text.Encoding]::UTF8.GetString($answer) }
            if ($answer -is [string]) { $answer = $answer | ConvertFrom-Json }
            $ready = [bool]$answer.Answer
        }
        catch { } # no answer this time, so ask again
    }
    if (-not $ready) { throw 'Cloudflare made a link, but it does not work. Try again later.' }

    # This copy of Django accepts only the new link.
    $env:ALLOWED_HOSTS = ([Uri]$url).Host
    $env:CSRF_TRUSTED_ORIGINS = $url
    $django = Start-Process $python -WorkingDirectory "$root\backend" `
        -ArgumentList 'manage.py', 'runserver', '--noreload', '127.0.0.1:8001' -NoNewWindow -PassThru

    Write-Host ''
    Write-Host "Send this link to your friend:  $url" -ForegroundColor Green
    Write-Host 'If it does not open, wait two minutes and try again.'
    Write-Host 'Keep this window open. Press Ctrl + C to stop.'
    Write-Host ''
    Set-Location "$root\frontend"
    node node_modules\vite\bin\vite.js preview --host 127.0.0.1
}
finally {
    # Runs also after Ctrl + C, so nothing stays shared in the background.
    $ErrorActionPreference = 'Continue'
    foreach ($process in $tunnel, $django) {
        if ($process) { taskkill.exe /PID $process.Id /T /F 2>$null | Out-Null }
    }
    foreach ($name in $names) { [Environment]::SetEnvironmentVariable($name, $before[$name]) }
    Remove-Item $log -ErrorAction SilentlyContinue
    Write-Host 'Sharing has stopped.'
    Set-Location $root
}
