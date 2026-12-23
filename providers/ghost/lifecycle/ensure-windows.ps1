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
 Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/NORTHTEKDevs/ghost/releases/download/v$v/$($a.filename)" -OutFile $zip
 if ((Get-FileHash -Algorithm SHA256 -LiteralPath $zip).Hash -ne $a.sha256) { throw 'SHA256 mismatch' }
 Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $stage 'unpack')
 $files = @(Get-ChildItem (Join-Path $stage 'unpack') -Recurse -File -Filter 'ghost-mcp.exe')
 if ($files.Count -ne 1) { throw 'Expected one upstream executable' }
 $bin = Join-Path (Join-Path $Root $v) 'bin'
 $dest = Join-Path $bin 'ghost-mcp.exe'
 if ((Test-Path -LiteralPath $dest) -and ((Get-FileHash $dest).Hash -eq (Get-FileHash $files[0].FullName).Hash)) { Write-Output "Ghost $v already installed"; return }
 New-Item -ItemType Directory -Path $bin -Force | Out-Null
 $backup = Join-Path $stage 'previous.exe'
 $had = Test-Path -LiteralPath $dest
 if ($had) { Copy-Item -LiteralPath $dest -Destination $backup }
 try {
  Copy-Item -LiteralPath $files[0].FullName -Destination $dest -Force
  & $dest --version
  if ($LASTEXITCODE -ne 0) { throw 'Version check failed' }
 } catch {
  if ($had) { Copy-Item -LiteralPath $backup -Destination $dest -Force } else { Remove-Item -LiteralPath $dest -ErrorAction SilentlyContinue }
  throw
 }
 Write-Output "Ghost $v executable installed"
} finally {
 $lock.Dispose()
 if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
