<#
.SYNOPSIS
  Securely register the Farman Ed25519 release key as GitHub Actions secret
  FARMAN_RELEASE_KEY -- without ever printing the key.
.DESCRIPTION
  Reads the private seed key file and pipes it to:
      gh secret set FARMAN_RELEASE_KEY --repo khosravimm/farman-rmm
  The key is never written to console, logs, or this repository.
  gh must be logged in first: gh auth login
.EXAMPLE
  pwsh -File tools/release/set-farman-secret.ps1
  pwsh -File tools/release/set-farman-secret.ps1 -KeyFile C:\secure\farman-release.key
#>
param(
    [string]$KeyFile = "$env:LOCALAPPDATA\Temp\opencode\farman-release.key",
    [string]$Repo = "khosravimm/farman-rmm"
)
$ErrorActionPreference = "Stop"
if (-not (Test-Path -LiteralPath $KeyFile)) { throw "Key file not found: $KeyFile. Generate one first: go run ./tools/relsign keygen -out <path>" }
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw "gh CLI not found in PATH" }
$secret = (Get-Content -Raw -LiteralPath $KeyFile).Trim()
if ($secret.Length -lt 40) { throw "Key file content looks invalid (expected base64 Ed25519 seed). Refusing to upload." }
try {
    $secret | gh secret set FARMAN_RELEASE_KEY --repo $Repo
    if ($LASTEXITCODE -ne 0) { throw "gh secret set failed (exit $LASTEXITCODE). Run: gh auth login" }
    Write-Host "FARMAN_RELEASE_KEY registered for $Repo (value not printed)."
    Write-Host "Next: move key file to offline secure storage, push to main, then publish-latest.sh"
} finally {
    $secret = $null
    Remove-Variable secret -ErrorAction SilentlyContinue
}