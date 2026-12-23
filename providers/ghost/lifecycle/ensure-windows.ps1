param(
 [string]$Manifest = (Join-Path $PSScriptRoot 'release.json'),
 [string]$Root = 'D:\AI-LAB\Releases\Ghost'
)
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT' -or -not [Environment]::Is64BitOperatingSystem -or ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64' -and $env:PROCESSOR_ARCHITEW6432 -ne 'AMD64')) { throw 'Unsupported platform' }
$m = Get-Content -LiteralPath $Manifest -Raw | ConvertFrom-Json
$v = [string]$m.upstream_version
if ($v -notmatch '^\d+\.\d+\.\d+$') { throw 'Invalid version' }
$a = @($m.artifacts | Where-Object { $_.os -eq 'windows' -and $_.arch -eq 'x86_64' })
if ($a.Count -ne 1 -or $a[0].filename -ne 'ghost-windows-x64.zip' -or $a[0].sha256 -notmatch '^[a-fA-F0-9]{64}$') { throw 'Invalid artifact manifest' }
$a = $a[0]
New-Item -ItemType Directory -Path $Root -Force | Out-Null
$lock = [IO.File]::Open((Join-Path $Root '.install.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
$stage = Join-Path $Root ('.stage-' + [guid]::NewGuid())
try {
 New-Item -ItemType Directory -Path $stage | Out-Null
 $zip = Join-Path $stage $a.filename
 if ([string]::IsNullOrWhiteSpace($env:GHOST_PACKAGE_BASE_URL)) { throw "Central package bank URL required" }
 Invoke-WebRequest -UseBasicParsing -Uri "$($env:GHOST_PACKAGE_BASE_URL.TrimEnd('/'))/$v/$($a.filename)" -OutFile $zip
 if ((Get-FileHash -Algorithm SHA256 -LiteralPath $zip).Hash -ne $a.sha256) { throw 'SHA256 mismatch' }
 Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $stage 'unpack')
 $names = @('ghost.exe','ghost-mcp.exe','ghost-http.exe')
 $sources = @{}
 $bin = Join-Path (Join-Path $Root $v) 'bin'
 $same = $true
 foreach ($name in $names) {
  $files = @(Get-ChildItem (Join-Path $stage 'unpack') -Recurse -File -Filter $name)
  if ($files.Count -ne 1) { throw "Expected one upstream $name" }
  $sources[$name] = $files[0].FullName
  $dest = Join-Path $bin $name
  if (!(Test-Path -LiteralPath $dest) -or ((Get-FileHash $dest).Hash -ne (Get-FileHash $sources[$name]).Hash)) { $same = $false }
 }
 if ($same) { Write-Output "Ghost $v already installed"; return }
 New-Item -ItemType Directory -Path $bin -Force | Out-Null
 $backup = Join-Path $stage 'backup'
 New-Item -ItemType Directory -Path $backup | Out-Null
 foreach ($name in $names) {
  $dest = Join-Path $bin $name
  if (Test-Path -LiteralPath $dest) { Copy-Item -LiteralPath $dest -Destination (Join-Path $backup $name) }
 }
 $changed = @()
 try {
  foreach ($name in $names) {
   $dest = Join-Path $bin $name
   $changed += $name
   Copy-Item -LiteralPath $sources[$name] -Destination $dest -Force
  }
  & (Join-Path $bin 'ghost.exe') --version
  if ($LASTEXITCODE -ne 0) { throw 'Version check failed' }
 } catch {
  foreach ($name in $changed) {
   $dest = Join-Path $bin $name
   $old = Join-Path $backup $name
   if (Test-Path -LiteralPath $old) { Copy-Item -LiteralPath $old -Destination $dest -Force } else { Remove-Item -LiteralPath $dest -ErrorAction SilentlyContinue }
  }
  throw
 }
 Write-Output "Ghost $v installed"
} finally {
 $lock.Dispose()
 if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
