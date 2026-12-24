param(
  [string]$Manifest = (Join-Path $PSScriptRoot 'release.json'),
  [string]$Root = $(if ($env:FARMAN_GHOST_ROOT) { $env:FARMAN_GHOST_ROOT } else { 'C:\ProgramData\Farman\Ghost' }),
  [string]$InteractiveUser = $env:FARMAN_GHOST_INTERACTIVE_USER,
  [string]$TransportInvokePath = '',
  [switch]$Force
)
$ErrorActionPreference = 'Stop'

if ($env:OS -ne 'Windows_NT' -or -not [Environment]::Is64BitOperatingSystem -or ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64' -and $env:PROCESSOR_ARCHITEW6432 -ne 'AMD64')) {
  throw 'Unsupported platform'
}

$m = Get-Content -LiteralPath $Manifest -Raw | ConvertFrom-Json
$v = [string]$m.upstream_version
if ($v -notmatch '^\d+\.\d+\.\d+$') { throw 'Invalid version' }
$a = @($m.artifacts | Where-Object { $_.os -eq 'windows' -and $_.arch -eq 'x86_64' })
if ($a.Count -ne 1 -or $a[0].filename -ne 'ghost-windows-x64.zip' -or $a[0].sha256 -notmatch '^[a-fA-F0-9]{64}$') {
  throw 'Invalid artifact manifest'
}
$a = $a[0]
$expectedSha = $a.sha256.ToLowerInvariant()
$names = @('ghost.exe', 'ghost-mcp.exe', 'ghost-http.exe')
$verDir = Join-Path $Root $v
$bin = Join-Path $verDir 'bin'
$marker = Join-Path $verDir '.installed.json'

function Set-HardenedAcl([string]$DirPath, [string]$ReadUser = '') {
  if (-not (Test-Path -LiteralPath $DirPath)) { return }
  # Remove inheritance and restrict write/modify strictly to SYSTEM and Administrators (fixes C-F10).
  $args = @(
    $DirPath,
    '/inheritance:r',
    '/grant:r', '*S-1-5-18:(OI)(CI)F',
    '/grant:r', '*S-1-5-32-544:(OI)(CI)F'
  )
  if (-not [string]::IsNullOrWhiteSpace($ReadUser)) {
    $args += @('/grant:r', "${ReadUser}:(OI)(CI)RX")
  }
  & icacls.exe @args /C /Q | Out-Null
  if ($LASTEXITCODE -ne 0) {
    throw "Failed to harden ACL on $DirPath (icacls exit $LASTEXITCODE)"
  }
}

function Set-TransportAcl([string]$TransportDir, [string]$User) {
  if (-not (Test-Path -LiteralPath $TransportDir)) { return }
  $args = @(
    $TransportDir,
    '/inheritance:r',
    '/grant:r', '*S-1-5-18:(OI)(CI)F',
    '/grant:r', '*S-1-5-32-544:(OI)(CI)F'
  )
  if (-not [string]::IsNullOrWhiteSpace($User)) {
    # Interactive user may read request files and write result files only inside transport dir.
    $args += @('/grant:r', "${User}:(OI)(CI)M")
  }
  & icacls.exe @args /C /Q | Out-Null
  if ($LASTEXITCODE -ne 0) {
    throw "Failed to set ACL on $TransportDir (icacls exit $LASTEXITCODE)"
  }
  $invokeFile = Join-Path $TransportDir 'invoke.ps1'
  if (Test-Path -LiteralPath $invokeFile) {
    $invokeArgs = @($invokeFile, '/inheritance:r', '/grant:r', '*S-1-5-18:F', '*S-1-5-32-544:F')
    if (-not [string]::IsNullOrWhiteSpace($User)) {
      $invokeArgs += "${User}:RX"
    }
    & icacls.exe @invokeArgs | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "icacls invoke.ps1 failed ($LASTEXITCODE)" }
  }
}

New-Item -ItemType Directory -Path $Root -Force | Out-Null
Set-HardenedAcl -DirPath $Root -ReadUser $InteractiveUser

$lock = [IO.File]::Open((Join-Path $Root '.install.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
$stage = Join-Path $Root ('.stage-' + [guid]::NewGuid())
try {
  # Fast-path idempotency check BEFORE downloading (fixes C-F11 repeated downloads).
  $needInstall = $Force.IsPresent
  if (-not $needInstall -and (Test-Path -LiteralPath $marker)) {
    try {
      $rec = Get-Content -LiteralPath $marker -Raw | ConvertFrom-Json
      if ($rec.archive_sha256 -ne $expectedSha -or $rec.version -ne $v) {
        $needInstall = $true
      } else {
        foreach ($name in $names) {
          $dest = Join-Path $bin $name
          $wantHash = [string]$rec.binaries.$name
          if (!(Test-Path -LiteralPath $dest) -or ((Get-FileHash -Algorithm SHA256 -LiteralPath $dest).Hash.ToLowerInvariant() -ne $wantHash.ToLowerInvariant())) {
            $needInstall = $true
            break
          }
        }
        if (-not $needInstall) {
          & (Join-Path $bin 'ghost.exe') --version *> $null
          if ($LASTEXITCODE -ne 0) { $needInstall = $true }
        }
      }
    } catch {
      $needInstall = $true
    }
  } else {
    $needInstall = $true
  }

  if (-not $needInstall) {
    Set-HardenedAcl -DirPath $verDir -ReadUser $InteractiveUser
    Set-HardenedAcl -DirPath $bin -ReadUser $InteractiveUser
    Write-Output "Ghost $v already installed and verified"
  } else {
    New-Item -ItemType Directory -Path $stage | Out-Null
    $zip = Join-Path $stage $a.filename
    if ([string]::IsNullOrWhiteSpace($env:GHOST_PACKAGE_BASE_URL)) { throw 'Central package bank URL required' }
    if (-not $env:GHOST_PACKAGE_BASE_URL.StartsWith('https://')) { throw 'GHOST_PACKAGE_BASE_URL must be an HTTPS URL' }
    $curl = Get-Command curl.exe -ErrorAction Stop
    & $curl.Source -4 --silent --show-error --fail --location --retry 2 --output $zip "$($env:GHOST_PACKAGE_BASE_URL.TrimEnd('/'))/$v/$($a.filename)"
    if ($LASTEXITCODE -ne 0) { throw "Ghost package download failed (curl exit $LASTEXITCODE)" }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $zip).Hash.ToLowerInvariant() -ne $expectedSha) { throw 'SHA256 mismatch' }
    Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $stage 'unpack')

    $sources = @{}
    $same = $true
    foreach ($name in $names) {
      $files = @(Get-ChildItem (Join-Path $stage 'unpack') -Recurse -File -Filter $name)
      if ($files.Count -ne 1) { throw "Expected one upstream $name" }
      $sources[$name] = $files[0].FullName
      $dest = Join-Path $bin $name
      if (!(Test-Path -LiteralPath $dest) -or ((Get-FileHash -Algorithm SHA256 -LiteralPath $dest).Hash -ne (Get-FileHash -Algorithm SHA256 -LiteralPath $sources[$name]).Hash)) {
        $same = $false
      }
    }

    if (-not $same -or $Force.IsPresent) {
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
    }

    Set-HardenedAcl -DirPath $verDir -ReadUser $InteractiveUser
    Set-HardenedAcl -DirPath $bin -ReadUser $InteractiveUser

    $binHashes = @{}
    foreach ($name in $names) {
      $binHashes[$name] = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $bin $name)).Hash.ToLowerInvariant()
    }
    $record = @{
      version = $v
      archive_sha256 = $expectedSha
      binaries = $binHashes
      verified_at = (Get-Date).ToUniversalTime().ToString('o')
    }
    $tmpMarker = "$marker.tmp"
    $record | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $tmpMarker -Encoding UTF8
    Move-Item -LiteralPath $tmpMarker -Destination $marker -Force
    Write-Output "Ghost $v installed"
  }

  # Provision version-independent transport directory & invoke.ps1 when supplied (fixes C-F08/D-F05).
  $transportDir = Join-Path $Root 'transport'
  if (-not [string]::IsNullOrWhiteSpace($TransportInvokePath) -and (Test-Path -LiteralPath $TransportInvokePath)) {
    New-Item -ItemType Directory -Path $transportDir -Force | Out-Null
    Copy-Item -LiteralPath $TransportInvokePath -Destination (Join-Path $transportDir 'invoke.ps1') -Force
    Set-TransportAcl -TransportDir $transportDir -User $InteractiveUser
    Write-Output "Ghost transport updated at $transportDir"
  }
  $activeFile = Join-Path $Root 'active-version.txt'
  $activeTmp = "$activeFile.tmp"
  Set-Content -LiteralPath $activeTmp -Value $v -Encoding UTF8
  Move-Item -LiteralPath $activeTmp -Destination $activeFile -Force
  Write-Output "Ghost active version updated at $activeFile (active=$v)"
} finally {
  $lock.Dispose()
  if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
