<#
.SYNOPSIS
    Installs Faceless Viral Studio (4 free core skills) for Claude Code, Cursor, Codex, GitHub Copilot, or Grok Bot.
.EXAMPLE
    .\install.ps1 -All
#>
param(
    [switch]$Claude,
    [switch]$Cursor,
    [switch]$Codex,
    [switch]$Copilot,
    [switch]$GrokBot,
    [switch]$All,
    [string]$HomeDir = $HOME
)

$ErrorActionPreference = "Stop"
$SkillsSrc = Join-Path $PSScriptRoot "skills"

if (-not (Test-Path -LiteralPath $SkillsSrc)) {
    Write-Error "Skills directory not found at $SkillsSrc"
    exit 1
}

if (-not ($Claude -or $Cursor -or $Codex -or $Copilot -or $GrokBot -or $All)) {
    Write-Host "Faceless Viral Studio Installer (Free Open-Source Pack)"
    Write-Host "Usage: .\install.ps1 [-Claude] [-Cursor] [-Codex] [-Copilot] [-GrokBot] [-All]"
    exit 0
}

$Targets = @()
if ($All -or $Claude)  { $Targets += (Join-Path $HomeDir ".claude\skills") }
if ($All -or $Cursor)  { $Targets += (Join-Path $HomeDir ".cursor\skills") }
if ($All -or $Codex)   { $Targets += (Join-Path $HomeDir ".codex\skills") }
if ($All -or $Copilot) { $Targets += (Join-Path (Get-Location) ".github\skills") }
if ($All -or $GrokBot) { $Targets += (Join-Path $HomeDir ".grokbot\skills") }

foreach ($Dest in $Targets) {
    if (-not (Test-Path -LiteralPath $Dest)) {
        New-Item -ItemType Directory -Force -Path $Dest | Out-Null
    }
    $Count = 0
    Get-ChildItem -LiteralPath $SkillsSrc -Directory | ForEach-Object {
        $TargetSkill = Join-Path $Dest $_.Name
        if (Test-Path -LiteralPath $TargetSkill) { Remove-Item -LiteralPath $TargetSkill -Recurse -Force }
        Copy-Item -LiteralPath $_.FullName -Destination $TargetSkill -Recurse -Force
        $Count++
    }
    Write-Host "  [OK] Installed $Count skills -> $Dest"
}

Write-Host "Done. Reload your agent session to pick up the new skills."
