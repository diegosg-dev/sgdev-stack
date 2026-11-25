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

$topDirs = Get-ChildItem -Path $SkillsRoot -Directory | Sort-Object Name
$skillEntries = [System.Collections.Generic.List[object]]::new()
$errors = [System.Collections.Generic.List[string]]::new()

foreach ($topDir in $topDirs) {
    if (Test-Path (Join-Path $topDir.FullName "SKILL.md")) {
        $skillEntries.Add([pscustomobject]@{
            Stack = $null
            Dir   = $topDir
        })
        continue
    }

    if ($topDir.Name -notmatch '^[a-z0-9]+(-[a-z0-9]+)*$') {
        $errors.Add("[$($topDir.Name)] Stack folder name must be kebab-case (lowercase letters, digits, hyphens).")
    }

    $nestedDirs = Get-ChildItem -Path $topDir.FullName -Directory | Sort-Object Name
    foreach ($nestedDir in $nestedDirs) {
        $skillEntries.Add([pscustomobject]@{
            Stack = $topDir.Name
            Dir   = $nestedDir
        })
    }
}

if ($skillEntries.Count -eq 0 -and $errors.Count -eq 0) {
    Write-Warning "No skill directories found in $SkillsRoot"
    exit 0
}

$seenSkillNames = @{}

foreach ($entry in $skillEntries) {
    $dir = $entry.Dir
    $dirName = $dir.Name
    $label = if ($entry.Stack) { "$($entry.Stack)/$dirName" } else { $dirName }
    $skillFile = Join-Path $dir.FullName "SKILL.md"

    if ($seenSkillNames.ContainsKey($dirName)) {
        $errors.Add("[$label] Duplicate skill name '$dirName' (also in '$($seenSkillNames[$dirName])'). Syncing requires unique skill folder names.")
    } else {
        $seenSkillNames[$dirName] = $label
    }

    if ($dirName -notmatch '^[a-z0-9]+(-[a-z0-9]+)*$') {
        $errors.Add("[$label] Folder name must be kebab-case (lowercase letters, digits, hyphens).")
    }

    if (-not (Test-Path $skillFile)) {
        $errors.Add("[$label] Missing SKILL.md.")
        continue
    }

    $raw = Get-Content -Path $skillFile -Raw -Encoding UTF8
    if ($raw -notmatch '(?s)^---\r?\n(.*?)\r?\n---') {
        $errors.Add("[$label] Missing or malformed YAML frontmatter (--- ... ---) at top of SKILL.md.")
        continue
    }

    $frontmatter = $Matches[1]

    if ($frontmatter -match '(?m)^name:\s*(.+?)\s*$') {
        $declaredName = $Matches[1].Trim('"', "'")
        if ($declaredName -ne $dirName) {
            $errors.Add("[$label] Frontmatter 'name' ('$declaredName') does not match folder name ('$dirName').")
        }
    } else {
        $errors.Add("[$label] Frontmatter missing 'name' field.")
    }

    if ($frontmatter -notmatch '(?m)^description:\s*\S+') {
        $errors.Add("[$label] Frontmatter missing 'description' field.")
    }

    if ($raw -match 'C:\\Users\\|/Users/[^/\s]+/') {
        $errors.Add("[$label] Avoid hardcoding user-specific home paths in SKILL.md.")
    }
}

if ($errors.Count -gt 0) {
    Write-Host "Skill validation failed with $($errors.Count) error(s):" -ForegroundColor Red
    foreach ($err in $errors) {
        Write-Host "  - $err" -ForegroundColor Red
    }
    exit 1
}

Write-Host "Validated $($skillEntries.Count) skill(s) successfully." -ForegroundColor Green
exit 0
