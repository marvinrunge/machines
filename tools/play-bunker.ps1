# Starts the story in front of the old bunker on act 1's graveyard, its door still shut, to play-test it:
#   powershell -ExecutionPolicy Bypass -File tools/play-bunker.ps1 [-Bmu 60] [-Godot <exe>]
# The trio has what saves/story.json kept (but nothing of the bunker's) and -Bmu BMU, enough for the generator's 40.
# The save is copied to saves/story.before-bunker.json first; -Restore puts it back (with the game closed).
param(
    [int]$Bmu = 60,
    [string]$Godot = "C:\Godot\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64.exe",
    [switch]$Restore
)
$ErrorActionPreference = "Stop"
$repo = Split-Path $PSScriptRoot -Parent
$save = Join-Path $repo "saves\story.json"
$kept = Join-Path $repo "saves\story.before-bunker.json"
if ($Restore) {
    Copy-Item $kept $save -Force
    Write-Host "The save from before the test is back."
    return
}
$salvage = @()
if (Test-Path $save) {
    # Kept once: a second test does not overwrite the save from before the first.
    if (-not (Test-Path $kept)) { Copy-Item $save $kept }
    $salvage = @((Get-Content $kept -Raw | ConvertFrom-Json).Salvaged | Where-Object { $_ -notmatch "bunker" })
}
$env:MACHINES_STORY = "akt1,3,at=bunker"
$env:MACHINES_STORY_SALVAGE = $salvage -join ","
$env:MACHINES_SCREENSHOT_SCRAP = "$Bmu"
try {
    Start-Process -FilePath $Godot -ArgumentList "--path", "`"$(Join-Path $repo 'game')`"" -WorkingDirectory $repo
}
finally {
    Remove-Item Env:MACHINES_STORY, Env:MACHINES_STORY_SALVAGE, Env:MACHINES_SCREENSHOT_SCRAP -ErrorAction SilentlyContinue
}
