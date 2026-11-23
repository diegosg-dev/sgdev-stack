<#
.SYNOPSIS
Syncs skills from this repository to local Antigravity, Codex, and/or Devin skill folders.
#>
[CmdletBinding()]
param(
    [ValidateSet("all", "antigravity", "codex", "devin")]
    [string]$Target = "all",
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$skillsRoot = Join-Path $repoRoot "skills"

if (-not (Test-Path $skillsRoot)) {
    Write-Error "Skills directory not found: $skillsRoot"
    exit 1
}

$targets = [System.Collections.Generic.List[string]]::new()

if ($Target -in @("all", "codex")) {
    $targets.Add((Join-Path $env:USERPROFILE ".codex\skills"))
}

if ($Target -in @("all", "antigravity")) {
    $agRoot = Join-Path $env:USERPROFILE ".t3\userdata\providers\antigravity"
    if (Test-Path $agRoot) {
        Get-ChildItem -Path $agRoot -Directory | ForEach-Object {
            $cfgSkills = Join-Path $_.FullName "config\skills"
            $targets.Add($cfgSkills)
        }
    }
}

if ($Target -in @("all", "devin")) {
    # Devin CLI / Devin Desktop (Devin Local) global skills directory on Windows.
    $targets.Add((Join-Path $env:APPDATA "devin\skills"))
}

if ($targets.Count -eq 0) {
    Write-Warning "No target skill directories found."
    exit 0
}

$skillDirs = Get-ChildItem -Path $skillsRoot -Directory | Sort-Object Name

foreach ($destRoot in $targets) {
    Write-Host "Target: $destRoot" -ForegroundColor Cyan
    if (-not $DryRun -and -not (Test-Path $destRoot)) {
        New-Item -ItemType Directory -Force -Path $destRoot | Out-Null
    }

    foreach ($skill in $skillDirs) {
        $destSkill = Join-Path $destRoot $skill.Name
        if ($DryRun) {
            Write-Host "  [DryRun] Would sync $($skill.Name) -> $destSkill"
        } else {
            if (Test-Path $destSkill) {
                Remove-Item -Path $destSkill -Recurse -Force
            }
            Copy-Item -Path $skill.FullName -Destination $destSkill -Recurse -Force
            Write-Host "  Synced $($skill.Name)" -ForegroundColor Green
        }
    }
}
