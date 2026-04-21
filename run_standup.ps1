# One-shot standup: run session, then open the markdown summary (default: voice console).
# Usage:
#   .\run_standup.ps1                 # voice (LiveKit Agents console / local audio)
#   .\run_standup.ps1 -Text           # text-only, no mic
#   .\run_standup.ps1 -NoOpen         # do not open markdown after exit
# Stream Deck: point a hotkey/Open action at run_standup.bat in this folder.

param(
    [switch]$Text,
    [switch]$NoOpen
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Open-StandupSummary {
    param([string]$ProjectRoot)

    $dir = Join-Path $ProjectRoot "summaries"
    if (-not (Test-Path $dir)) {
        Write-Host "No summaries folder yet — nothing to open."
        return
    }

    $today = Get-Date -Format "yyyy-MM-dd"
    $todayFile = Join-Path $dir "standup_$today.md"
    $toOpen = $null

    if (Test-Path $todayFile) {
        $toOpen = $todayFile
    } else {
        $latest = Get-ChildItem -Path $dir -Filter "standup_*.md" -File -ErrorAction SilentlyContinue |
            Sort-Object LastWriteTime -Descending |
            Select-Object -First 1
        if ($latest) {
            $toOpen = $latest.FullName
        }
    }

    if (-not $toOpen) {
        Write-Host "No standup_*.md file found in summaries — nothing to open."
        return
    }

    Write-Host "Opening: $toOpen"
    Invoke-Item -LiteralPath $toOpen
}

$Root = $PSScriptRoot
Set-Location -LiteralPath $Root

$venvActivate = Join-Path $Root ".venv\Scripts\Activate.ps1"
if (Test-Path -LiteralPath $venvActivate) {
    . $venvActivate
}

$exitCode = 0
try {
    if ($Text) {
        python agent_standup.py console
    } else {
        python agent_standup_voice.py console
    }
    if ($null -ne $LASTEXITCODE -and $LASTEXITCODE -ne 0) {
        $exitCode = $LASTEXITCODE
    }
} finally {
    if (-not $NoOpen) {
        Open-StandupSummary -ProjectRoot $Root
    }
}

exit $exitCode
