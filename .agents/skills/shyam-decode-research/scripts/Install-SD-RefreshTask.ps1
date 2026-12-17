<#
.SYNOPSIS
Register or update the Shyam Decode unattended Google Sheets snapshot refresh task.
Runs sd_sync.py --existing-oauth --refresh-local on a 6-hour schedule (anchored at 19:15 IST).
#>
param(
    [string]$Workspace = "D:\AI Reel",
    [string]$PythonExe = "python"
)

$ErrorActionPreference = "Stop"
$scriptPath = Join-Path $Workspace ".agents\skills\shyam-decode-research\scripts\sd_sync.py"
if (-not (Test-Path $scriptPath)) {
    throw "Missing sd_sync.py at $scriptPath"
}

$resolvedPython = (Get-Command $PythonExe -ErrorAction Stop).Source
$action = New-ScheduledTaskAction -Execute $resolvedPython -Argument "`"$scriptPath`" --existing-oauth --refresh-local" -WorkingDirectory $Workspace
$triggerDaily = New-ScheduledTaskTrigger -Once -At "19:15" -RepetitionInterval (New-TimeSpan -Hours 6)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

Register-ScheduledTask -TaskName "RefreshResearchSnapshot" -TaskPath "\ShyamDecode\" -Action $action -Trigger $triggerDaily -Settings $settings -Description "Shyam Decode (@shyam.decode) read-only Google Sheets + Meta Insights snapshot refresh" -Force | Out-Null
Write-Output "Registered \ShyamDecode\RefreshResearchSnapshot -> $resolvedPython `"$scriptPath`" --existing-oauth --refresh-local"
