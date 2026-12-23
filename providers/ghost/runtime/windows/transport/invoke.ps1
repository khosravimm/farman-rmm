$ErrorActionPreference='Stop'
$d=Split-Path -Parent $PSScriptRoot
$work=Join-Path $d 'transport'
try {
$p=New-Object System.Diagnostics.Process
$p.StartInfo.FileName=Join-Path $d 'bin\ghost-mcp.exe'
$p.StartInfo.UseShellExecute=$false
$p.StartInfo.RedirectStandardInput=$true
$p.StartInfo.RedirectStandardOutput=$true
$p.StartInfo.CreateNoWindow=$true
$p.StartInfo.StandardOutputEncoding=[Text.Encoding]::UTF8
[void]$p.Start()
$p.StandardInput.WriteLine('{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"farman","version":"0.2.0"}}}')
$p.StandardInput.Flush()
$a=$p.StandardOutput.ReadLine()
$p.StandardInput.WriteLine('{"jsonrpc":"2.0","method":"notifications/initialized"}')
$p.StandardInput.WriteLine((Get-Content (Join-Path $work 'request.json') -Raw -Encoding UTF8))
$p.StandardInput.Flush()
$b=$p.StandardOutput.ReadLine()
@{session=(Get-Process -Id $PID).SessionId;initialize=($a|ConvertFrom-Json);tools=($b|ConvertFrom-Json)}|ConvertTo-Json -Depth 50|Set-Content (Join-Path $work 'call.tmp') -Encoding UTF8
Move-Item (Join-Path $work 'call.tmp') (Join-Path $work 'call.json') -Force
$p.StandardInput.Close()
if(!$p.WaitForExit(3000)){$p.Kill()}
} catch { $_.ToString()|Set-Content (Join-Path $work 'error.txt') }


