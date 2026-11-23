<#
.SYNOPSIS
Validates all skills under skills/<skill-name>/SKILL.md.
#>
[CmdletBinding()]
param(
    [string]$SkillsRoot
)

$ErrorActionPreference = "Stop"

if (-not $SkillsRoot) {
    $SkillsRoot = Join-Path (Split-Path -Parent $PSScriptRoot) "skills"
}

if (-not (Test-Path $SkillsRoot)) {
    Write-Error "Skills directory not found: $SkillsRoot"
    exit 1
}

$skillDirs = Get-ChildItem -Path $SkillsRoot -Directory | Sort-Object Name
if ($skillDirs.Count -eq 0) {
    Write-Warning "No skill directories found in $SkillsRoot"
    exit 0
}

$errors = [System.Collections.Generic.List[string]]::new()

foreach ($dir in $skillDirs) {
    $dirName = $dir.Name
    $skillFile = Join-Path $dir.FullName "SKILL.md"

    if ($dirName -notmatch '^[a-z0-9]+(-[a-z0-9]+)*$') {
        $errors.Add("[$dirName] Folder name must be kebab-case (lowercase letters, digits, hyphens).")
    }

    if (-not (Test-Path $skillFile)) {
        $errors.Add("[$dirName] Missing SKILL.md.")
        continue
    }

    $raw = Get-Content -Path $skillFile -Raw -Encoding UTF8
    if ($raw -notmatch '(?s)^---\r?\n(.*?)\r?\n---') {
        $errors.Add("[$dirName] Missing or malformed YAML frontmatter (--- ... ---) at top of SKILL.md.")
        continue
    }

    $frontmatter = $Matches[1]

    if ($frontmatter -match '(?m)^name:\s*(.+?)\s*$') {
        $declaredName = $Matches[1].Trim('"', "'")
        if ($declaredName -ne $dirName) {
            $errors.Add("[$dirName] Frontmatter 'name' ('$declaredName') does not match folder name ('$dirName').")
        }
    } else {
        $errors.Add("[$dirName] Frontmatter missing 'name' field.")
    }

    if ($frontmatter -notmatch '(?m)^description:\s*\S+') {
        $errors.Add("[$dirName] Frontmatter missing 'description' field.")
    }

    if ($raw -match 'C:\\Users\\|/Users/[^/\s]+/') {
        $errors.Add("[$dirName] Avoid hardcoding user-specific home paths in SKILL.md.")
    }
}

if ($errors.Count -gt 0) {
    Write-Host "Skill validation failed with $($errors.Count) error(s):" -ForegroundColor Red
    foreach ($err in $errors) {
        Write-Host "  - $err" -ForegroundColor Red
    }
    exit 1
}

Write-Host "Validated $($skillDirs.Count) skill(s) successfully." -ForegroundColor Green
exit 0
