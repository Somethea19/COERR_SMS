# Lets other devices on the SAME Wi-Fi try the system. For practice with demo students only.
#
# Run it in PowerShell, from the project folder:
#     powershell -ExecutionPolicy Bypass -File .\share-wifi.ps1
# Press Ctrl + C to stop sharing.
#
# It does not change your normal system on ports 5173 and 8000. It starts a second copy:
#     other device -> port 4173 (finished pages) -> port 8001 (Django) -> the same MySQL database

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot

# The address of this computer on the Wi-Fi. It can be different on another day.
$route = Get-NetRoute -DestinationPrefix '0.0.0.0/0' |
    Sort-Object { $_.RouteMetric + $_.InterfaceMetric } | Select-Object -First 1
$ip = (Get-NetIPAddress -InterfaceIndex $route.InterfaceIndex -AddressFamily IPv4 | Select-Object -First 1).IPAddress

Write-Host 'Preparing the pages...'
Set-Location "$root\frontend"
npm.cmd run build
if ($LASTEXITCODE -ne 0) { throw 'The pages could not be built. Read the error above.' }

# Only this copy of Django accepts the Wi-Fi address. The .env file is not changed.
$env:ALLOWED_HOSTS = "localhost,127.0.0.1,$ip"
$django = Start-Process "$root\backend\.venv\Scripts\python.exe" -WorkingDirectory "$root\backend" `
    -ArgumentList 'manage.py', 'runserver', '--noreload', '127.0.0.1:8001' -NoNewWindow -PassThru

try {
    Write-Host ''
    Write-Host "Open this on the other devices:  http://${ip}:4173" -ForegroundColor Green
    Write-Host 'Keep this window open. Press Ctrl + C to stop.'
    Write-Host ''
    node node_modules\vite\bin\vite.js preview --host $ip
}
finally {
    # Runs also after Ctrl + C, so Django does not stay on in the background.
    $ErrorActionPreference = 'Continue'
    taskkill.exe /PID $django.Id /T /F 2>$null | Out-Null
    Remove-Item Env:\ALLOWED_HOSTS
    Write-Host 'Sharing has stopped.'
    Set-Location $root
}
