#Requires -Version 5.1
# Installs Claude agents, skills, and commands from the repo into ~/.claude/

$ErrorActionPreference = 'Stop'

$RepoRoot    = Split-Path -Parent $PSScriptRoot
$ClaudeDir   = Join-Path $HOME '.claude'
$AgentsDir   = Join-Path $ClaudeDir 'agents'
$SkillsDir   = Join-Path $ClaudeDir 'skills'
$CommandsDir = Join-Path $ClaudeDir 'commands'

Write-Host "Installing Claude agents, skills, and commands from: $RepoRoot"

New-Item -ItemType Directory -Force -Path $AgentsDir   | Out-Null
New-Item -ItemType Directory -Force -Path $SkillsDir   | Out-Null
New-Item -ItemType Directory -Force -Path $CommandsDir | Out-Null

# Agents and commands are copied flat, so the same prune applies: without it a
# removed agent lingers and stays spawnable. These two dirs are wholly repo-owned.
Remove-Item -Path (Join-Path $AgentsDir '*.md')   -Force -ErrorAction SilentlyContinue
Remove-Item -Path (Join-Path $CommandsDir '*.md') -Force -ErrorAction SilentlyContinue

Get-ChildItem -Path (Join-Path $RepoRoot 'claude\agents') -Filter '*.md' -Recurse |
    Copy-Item -Destination $AgentsDir -Verbose

# <AI-Generated START>
# Full resync, same as install-agents.ps1. Copy-Item never deletes, so remove
# (a) every skill the repo ships now and (b) every skill the last run installed,
# per the manifest -- (b) is what drops a skill that was deleted from the repo.
# Skills you added by hand are in neither list and are left untouched. Also
# clears stale team\ and professional\ subtrees from a pre-flatten install.
$Manifest   = Join-Path $SkillsDir '.ai-toolkit-installed'
$RepoSkills = Get-ChildItem -Path (Join-Path $RepoRoot 'skills') -Directory | ForEach-Object Name
$Previous   = if (Test-Path $Manifest) { Get-Content $Manifest } else { @() }
$ToRemove   = @('team', 'professional') + $Previous + $RepoSkills |
    Where-Object { $_ -and $_ -notmatch '[\\/]' -and -not $_.StartsWith('.') } |
    Sort-Object -Unique
foreach ($Name in $ToRemove) {
    $Dest = Join-Path $SkillsDir $Name
    if (Test-Path $Dest) { Remove-Item -Path $Dest -Recurse -Force }
}

Copy-Item -Path (Join-Path $RepoRoot 'skills\*') -Destination $SkillsDir -Recurse -Force -Verbose
Set-Content -Path $Manifest -Value $RepoSkills
# <AI-Generated END>

Get-ChildItem -Path (Join-Path $RepoRoot 'claude\commands') -Filter '*.md' -Recurse |
    Copy-Item -Destination $CommandsDir -Verbose

Write-Host "Done."
Write-Host "  Agents   → $AgentsDir"
Write-Host "  Skills   → $SkillsDir"
Write-Host "  Commands → $CommandsDir"
