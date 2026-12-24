$ErrorActionPreference = 'Stop'
$work = $PSScriptRoot
$root = Split-Path -Parent $work

# Resolve active ghost-mcp.exe dynamically so upgrades do not require re-registering the task.
$mcpExe = Join-Path $root 'bin\ghost-mcp.exe'
$activeFile = Join-Path $root 'active-version.txt'
if (!(Test-Path -LiteralPath $mcpExe) -and (Test-Path -LiteralPath $activeFile)) {
  $ver = (Get-Content -LiteralPath $activeFile -Raw).Trim()
  if ($ver -notmatch '^\d+\.\d+\.\d+$') {
    throw "Invalid active-version.txt content: '$ver'"
  }
  $mcpExe = Join-Path $root "$ver\bin\ghost-mcp.exe"
}

# Process correlated request-*.json files first; fall back to legacy request.json for compatibility.
$requests = @(Get-ChildItem -LiteralPath $work -Filter 'request-*.json' -File -ErrorAction SilentlyContinue | Sort-Object LastWriteTimeUtc)
if ($requests.Count -eq 0 -and (Test-Path -LiteralPath (Join-Path $work 'request.json'))) {
  $requests = @(Get-Item -LiteralPath (Join-Path $work 'request.json'))
}

foreach ($reqItem in $requests) {
  $id = ''
  if ($reqItem.Name -match '^request-(.+)\.json$') {
    $id = $Matches[1]
    $callOut = Join-Path $work "call-$id.json"
    $errOut = Join-Path $work "error-$id.txt"
  } else {
    $callOut = Join-Path $work 'call.json'
    $errOut = Join-Path $work 'error.txt'
  }
  $tmpOut = "$callOut.tmp"
  $p = $null
  try {
    if (!(Test-Path -LiteralPath $mcpExe)) {
      throw "ghost-mcp.exe not found at $mcpExe"
    }
    $reqBody = Get-Content -LiteralPath $reqItem.FullName -Raw -Encoding UTF8
    $p = New-Object System.Diagnostics.Process
    $p.StartInfo.FileName = $mcpExe
    $p.StartInfo.UseShellExecute = $false
    $p.StartInfo.RedirectStandardInput = $true
    $p.StartInfo.RedirectStandardOutput = $true
    $p.StartInfo.CreateNoWindow = $true
    $p.StartInfo.StandardOutputEncoding = [Text.Encoding]::UTF8
    [void]$p.Start()
    $p.StandardInput.WriteLine('{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"farman","version":"1.2"}}}')
    $p.StandardInput.Flush()
    $a = $p.StandardOutput.ReadLine()
    $p.StandardInput.WriteLine('{"jsonrpc":"2.0","method":"notifications/initialized"}')
    $p.StandardInput.WriteLine($reqBody)
    $p.StandardInput.Flush()
    $b = $p.StandardOutput.ReadLine()
    if ([string]::IsNullOrWhiteSpace($b)) {
      throw 'ghost-mcp.exe closed stdout without responding'
    }
    @{
      session = (Get-Process -Id $PID).SessionId
      initialize = ($a | ConvertFrom-Json)
      tools = ($b | ConvertFrom-Json)
    } | ConvertTo-Json -Depth 50 | Set-Content -LiteralPath $tmpOut -Encoding UTF8
    Move-Item -LiteralPath $tmpOut -Destination $callOut -Force
    Remove-Item -LiteralPath $reqItem.FullName -ErrorAction SilentlyContinue
  } catch {
    $_.ToString() | Set-Content -LiteralPath $errOut -Encoding UTF8
    Remove-Item -LiteralPath $tmpOut -ErrorAction SilentlyContinue
  } finally {
    if ($null -ne $p) {
      try { $p.StandardInput.Close() } catch {}
      if (!$p.HasExited) {
        if (!$p.WaitForExit(3000)) { try { $p.Kill() } catch {} }
      }
      $p.Dispose()
    }
  }
}
