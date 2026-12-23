param(
 [Parameter(Mandatory=$true)][string]$Root,
 [Parameter(Mandatory=$true)][string]$InteractiveUser,
 [string]$TaskName='Farman-Ghost-MCP-Invoke'
)
$ErrorActionPreference='Stop'
$Root=(Resolve-Path $Root).Path
$work=Join-Path $Root 'transport'
$invoke=Join-Path $work 'invoke.ps1'
if(!(Test-Path (Join-Path $Root 'bin\ghost-mcp.exe')) -or !(Test-Path $invoke)){throw 'Ghost component files missing'}
$a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument ('-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "'+$invoke+'"') -WorkingDirectory $work
$p=New-ScheduledTaskPrincipal -UserId $InteractiveUser -LogonType Interactive -RunLevel Limited
$settings=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName $TaskName -Action $a -Principal $p -Settings $settings -Force | Out-Null
Get-ScheduledTask -TaskName $TaskName | Select-Object TaskName,State,Principal
