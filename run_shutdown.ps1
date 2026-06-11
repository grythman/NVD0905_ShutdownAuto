$logDir = "C:\Users\Administrator\automation\logs"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$log = Join-Path $logDir ("shutdown_{0:yyyyMMdd_HHmmss}.log" -f (Get-Date))

$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"
$env:HEADLESS = "1"
Set-Location "C:\Users\Administrator\automation"

$utf8 = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::AppendAllText($log, "=== $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') START ===`n", $utf8)
$output = & C:\Windows\py.exe SHUTDOWN.py 2>&1 | ForEach-Object { $_.ToString() }
foreach ($line in $output) { [System.IO.File]::AppendAllText($log, "$line`n", $utf8) }
$code = $LASTEXITCODE
[System.IO.File]::AppendAllText($log, "=== $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') END exit=$code ===`n", $utf8)
exit $code
