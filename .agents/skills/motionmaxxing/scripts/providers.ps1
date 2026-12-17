<#
.SYNOPSIS
Detect which tools and providers are available for the Motionmaxxing pipeline on Windows PowerShell.

.DESCRIPTION
Outputs a JSON report matching providers.sh schema (ready, chrome, ffmpeg, ffprobe, node, python, python_modules, hyperframes, elevenlabs, codex, disk).
Never installs anything. Exit code 0 if ready, 1 if Chrome/FFmpeg/FFprobe/Node are missing.
#>
[CmdletBinding()]
param()

$ErrorActionPreference = 'SilentlyContinue'

function Find-ChromePath {
    $candidates = @(
        $env:CHROME_PATH,
        (Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe'),
        (Join-Path ${env:ProgramFiles(x86)} 'Google\Chrome\Application\chrome.exe'),
        (Join-Path $env:LOCALAPPDATA 'Google\Chrome\Application\chrome.exe'),
        (Join-Path ${env:ProgramFiles(x86)} 'Microsoft\Edge\Application\msedge.exe'),
        (Join-Path $env:ProgramFiles 'Microsoft\Edge\Application\msedge.exe')
    )
    $pwRoot = Join-Path $env:LOCALAPPDATA 'ms-playwright'
    if ($pwRoot -and (Test-Path $pwRoot)) {
        Get-ChildItem $pwRoot -Directory | Where-Object { $_.Name -match '^chromium-\d+' } | Sort-Object Name -Descending | ForEach-Object {
            $candidates += (Join-Path $_.FullName 'chrome-win64\chrome.exe')
            $candidates += (Join-Path $_.FullName 'chrome-win\chrome.exe')
        }
    }
    foreach ($p in $candidates) {
        if ($p -and (Test-Path $p -PathType Leaf)) {
            return (Resolve-Path $p).Path
        }
    }
    return $null
}

$chrome = Find-ChromePath

$ffCmd = Get-Command ffmpeg -ErrorAction SilentlyContinue
$fpCmd = Get-Command ffprobe -ErrorAction SilentlyContinue
$ffmpeg = if ($ffCmd) { $ffCmd.Source } else { $null }
$ffprobe = if ($fpCmd) { $fpCmd.Source } else { $null }
$ffVer = $null
$missingFilters = @()

if ($ffmpeg) {
    $vLine = (& $ffmpeg -version 2>$null | Select-Object -First 1)
    if ($vLine -match 'ffmpeg version (\S+)') { $ffVer = $Matches[1] }
    $filtersOut = (& $ffmpeg -hide_banner -filters 2>$null) -join "`n"
    foreach ($flt in @('loudnorm', 'sidechaincompress', 'freezedetect', 'ebur128', 'tile')) {
        if ($filtersOut -notmatch "\b$flt\b") {
            $missingFilters += $flt
        }
    }
}

$nodeCmd = Get-Command node -ErrorAction SilentlyContinue
$nodeVer = if ($nodeCmd) { (& $nodeCmd.Source -v 2>$null).Trim() } else { $null }

$pyCmd = $null
foreach ($name in @('python', 'py', 'python3')) {
    $c = Get-Command $name -ErrorAction SilentlyContinue
    if ($c -and $c.Source -notmatch 'WindowsApps\\python3?\.exe$') {
        $pyCmd = $c.Source
        break
    }
}
$pyVer = $null
$numpyVer = $null
$pilVer = $null
if ($pyCmd) {
    $pyOut = (& $pyCmd -c "import sys; print(sys.version.split()[0])" 2>$null)
    if ($LASTEXITCODE -eq 0) { $pyVer = ($pyOut | Select-Object -First 1).Trim() }
    $npOut = (& $pyCmd -c "import numpy; print(getattr(numpy, '__version__', 'ok'))" 2>$null)
    if ($LASTEXITCODE -eq 0) { $numpyVer = ($npOut | Select-Object -First 1).Trim() }
    $pilOut = (& $pyCmd -c "import PIL; print(getattr(PIL, '__version__', 'ok'))" 2>$null)
    if ($LASTEXITCODE -eq 0) { $pilVer = ($pilOut | Select-Object -First 1).Trim() }
}

$hfVer = $null
$hfHow = $null
$hfCmd = Get-Command hyperframes -ErrorAction SilentlyContinue
if ($hfCmd) {
    $hfVer = (& $hfCmd.Source --version 2>$null | Select-Object -First 1)
    $hfHow = 'global binary'
}

$elKey = $false
$elSrc = $null
if ($env:ELEVENLABS_API_KEY) {
    $elKey = $true
    $elSrc = 'env ELEVENLABS_API_KEY'
} else {
    $envFiles = @(
        (Join-Path (Get-Location) '.env'),
        (Join-Path $env:USERPROFILE '.elevenlabs'),
        (Join-Path $env:USERPROFILE '.config\elevenlabs')
    )
    foreach ($ef in $envFiles) {
        if (Test-Path $ef -PathType Leaf) {
            $content = Get-Content $ef -Raw -ErrorAction SilentlyContinue
            if ($content -match 'ELEVEN(LABS)?_API_KEY|xi[-_]api[-_]key') {
                $elKey = $true
                $elSrc = $ef
                break
            }
        }
    }
}

$codexCmd = Get-Command codex -ErrorAction SilentlyContinue
$codexAvail = $false
$codexPath = $null
$codexVer = $null
$codexImg = $null
$codexImgNote = ''
if ($codexCmd) {
    $codexAvail = $true
    $codexPath = $codexCmd.Source
    $codexVer = (& $codexPath --version 2>$null | Select-Object -First 1)
    $featOut = (& $codexPath features list 2>$null) -join "`n"
    if ($featOut -match 'image_generation\s+.*\b(true|false)\b') {
        if ($Matches[1] -eq 'true') {
            $codexImg = $true
            $codexImgNote = 'image_generation feature is on: scripts/imagegen.py can make surface plates'
        } else {
            $codexImg = $false
            $codexImgNote = 'image_generation feature is OFF: plan code/captured surfaces only'
        }
    } else {
        $codexImgNote = 'could not read codex features list: treat image generation as unavailable'
    }
}

$driveName = (Get-Location).Drive.Name
$drive = Get-PSDrive -Name $driveName -ErrorAction SilentlyContinue
$freeGb = if ($drive -and $null -ne $drive.Free) { [math]::Round($drive.Free / 1GB, 1) } else { 0.0 }
$lowDisk = $freeGb -lt 3.0
if ($lowDisk) {
    [Console]::Error.WriteLine("WARNING: only $freeGb GB free (< 3 GB). Keep renders short/low-res.")
}

$ready = [bool]($chrome -and $ffmpeg -and $ffprobe -and $nodeVer -and $pyVer)

$report = [ordered]@{
    ready = $ready
    platform = 'windows'
    chrome = $chrome
    ffmpeg = $ffmpeg
    ffmpeg_version = $ffVer
    ffmpeg_missing_filters = ($missingFilters -join ' ')
    ffprobe = $ffprobe
    node = $nodeVer
    python = $pyVer
    python_path = $pyCmd
    python_modules = [ordered]@{
        numpy = $numpyVer
        PIL = $pilVer
    }
    hyperframes = [ordered]@{
        available = [bool]$hfVer
        version = $hfVer
        how = $hfHow
    }
    elevenlabs = [ordered]@{
        key = $elKey
        source = $elSrc
        mcp_server_may_exist = $false
        hint = $null
    }
    codex = [ordered]@{
        available = $codexAvail
        path = $codexPath
        version = $codexVer
        image_generation = $codexImg
        image_note = $codexImgNote
    }
    macos_say = $false
    disk_free_gb = $freeGb
    disk_low = $lowDisk
}

$report | ConvertTo-Json -Depth 4
if (-not $ready) {
    [Console]::Error.WriteLine('MISSING hard requirement (chrome/ffmpeg/ffprobe/node/python) - see report')
    exit 1
}
exit 0
