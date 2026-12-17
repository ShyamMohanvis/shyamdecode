<#
.SYNOPSIS
Verify Motionmaxxing requirements and optionally link/copy the skill into a target skills directory on Windows.

.EXAMPLE
powershell -ExecutionPolicy Bypass -File install.ps1
powershell -ExecutionPolicy Bypass -File install.ps1 -Dir "$env:USERPROFILE\.codex\skills\motionmaxxing" -Copy -Force
#>
[CmdletBinding()]
param(
    [string]$Dir = '',
    [switch]$Copy,
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host 'motionmaxxing: checking Windows requirements'
$provJson = & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Here 'scripts\providers.ps1') 2>$null
$prov = $provJson | ConvertFrom-Json

function Status-Ok([string]$msg) { Write-Host "  [ok]   $msg" }
function Status-Miss([string]$msg) { Write-Host "  [miss] $msg"; $script:Missing = 1 }
function Status-Opt([string]$msg) { Write-Host "  [opt]  $msg" }

$Missing = 0

if ($prov.node -and ([int]($prov.node.TrimStart('v').Split('.')[0]) -ge 22)) {
    Status-Ok "node $($prov.node)"
} else {
    Status-Miss 'Node 22+ (https://nodejs.org)'
}

if ($prov.python) {
    Status-Ok "python $($prov.python) ($($prov.python_path))"
} else {
    Status-Miss 'Python 3.9+'
}

if ($prov.ffmpeg -and $prov.ffprobe) {
    Status-Ok "ffmpeg $($prov.ffmpeg_version) + ffprobe"
} else {
    Status-Miss 'ffmpeg and ffprobe'
}

if ($prov.chrome) {
    Status-Ok "Chrome ($($prov.chrome))"
} else {
    Status-Miss 'Google Chrome (set CHROME_PATH if installed elsewhere)'
}

if ($prov.elevenlabs.key) {
    Status-Ok "ElevenLabs key found ($($prov.elevenlabs.source))"
} else {
    Status-Opt 'no ElevenLabs key: films can still reuse local VO or run silent'
}

if ($prov.codex.available) {
    Status-Ok "Codex CLI ($($prov.codex.version))"
} else {
    Status-Opt 'Codex CLI not on PATH'
}

if ($Missing -ne 0) {
    Write-Error 'Install missing requirements above and re-run.'
    exit 1
}

if (-not $Dir) {
    Write-Host "Workspace skill verified at $Here (LICENSE and NOTICE preserved)."
    exit 0
}

$Target = [System.IO.Path]::GetFullPath($Dir)
if ($Target.TrimEnd('\') -eq $Here.TrimEnd('\')) {
    Write-Host "Already installed at $Here"
    exit 0
}

if (Test-Path $Target) {
    if (-not $Force) {
        Write-Error "$Target already exists. Re-run with -Force to replace it."
        exit 1
    }
    Remove-Item $Target -Recurse -Force
}

$Parent = Split-Path -Parent $Target
if ($Parent -and -not (Test-Path $Parent)) {
    New-Item -ItemType Directory -Path $Parent -Force | Out-Null
}

if ($Copy) {
    New-Item -ItemType Directory -Path $Target -Force | Out-Null
    Get-ChildItem $Here -Force | Where-Object { $_.Name -notin @('.git', 'docs') } | ForEach-Object {
        Copy-Item $_.FullName -Destination $Target -Recurse -Force
    }
    Write-Host "Copied skill to $Target (preserving LICENSE and NOTICE)"
} else {
    New-Item -ItemType Junction -Path $Target -Target $Here | Out-Null
    Write-Host "Linked $Target -> $Here"
}
