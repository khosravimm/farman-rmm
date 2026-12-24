param(
  [string]$Root = $(if ($env:FARMAN_GHOST_ROOT) { $env:FARMAN_GHOST_ROOT } else { 'C:\ProgramData\Farman\Ghost' }),
  [Parameter(Mandatory=$true)][string]$InteractiveUser,
  [string]$TaskName = 'Farman-Ghost-MCP-Invoke'
)
$ErrorActionPreference = 'Stop'

$Root = (Resolve-Path -LiteralPath $Root).Path
$work = Join-Path $Root 'transport'
$invoke = Join-Path $work 'invoke.ps1'
if (!(Test-Path -LiteralPath $invoke)) {
  throw "Ghost transport invoke.ps1 missing at $invoke"
}

# Validate at least one installed Ghost binary exists (version-independent layout or explicit version root).
$activeFile = Join-Path $Root 'active-version.txt'
$hasBin = Test-Path -LiteralPath (Join-Path $Root 'bin\ghost-mcp.exe')
if (-not $hasBin -and (Test-Path -LiteralPath $activeFile)) {
  $ver = (Get-Content -LiteralPath $activeFile -Raw).Trim()
  $hasBin = Test-Path -LiteralPath (Join-Path $Root "$ver\bin\ghost-mcp.exe")
}
if (-not $hasBin) {
  throw "Ghost ghost-mcp.exe not found under $Root"
}

# Harden ACLs: SYSTEM and Administrators own transport scripts; interactive user gets Modify for IPC files only.
& icacls.exe $work /inheritance:r '/grant:r' '*S-1-5-18:(OI)(CI)F' '/grant:r' '*S-1-5-32-544:(OI)(CI)F' '/grant:r' "${InteractiveUser}:(OI)(CI)M" /C /Q | Out-Null
if ($LASTEXITCODE -ne 0) {
  throw "Failed to harden ACL on $work (icacls exit $LASTEXITCODE)"
}
# Protect invoke.ps1 itself from modification by the interactive user.
& icacls.exe $invoke /inheritance:r '/grant:r' '*S-1-5-18:F' '/grant:r' '*S-1-5-32-544:F' '/grant:r' "${InteractiveUser}:RX" /C /Q | Out-Null
if ($LASTEXITCODE -ne 0) {
  throw "Failed to protect ACL on $invoke (icacls exit $LASTEXITCODE)"
}

$a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument ('-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' + $invoke + '"') -WorkingDirectory $work
$p = New-ScheduledTaskPrincipal -UserId $InteractiveUser -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances Parallel
Register-ScheduledTask -TaskName $TaskName -Action $a -Principal $p -Settings $settings -Force | Out-Null

# Warn (do not fail) when no active interactive desktop session is currently logged on.
$sessions = (& query.exe session 2>$null) -join "`n"
if ($sessions -and ($sessions -notmatch 'Active')) {
  Write-Warning "No active interactive session detected; desktop Ghost calls require $InteractiveUser to be logged on interactively."
}

Get-ScheduledTask -TaskName $TaskName | Select-Object TaskName, State, Principal
