# Measures how fast act 1 is drawn on this PC (play test 2026-12-12, G-03): at three places of the crash planet, with the
# whole look and with each part of it switched off in turn, the game runs for 18 s, measures the last 10 and quits
# (MACHINES_FPS_LOG, game/scripts/Game.FpsProbe.cs). The table says which switch costs what. About 25 s a run:
# 3 places x 7 looks x the qualities asked for, some 18 minutes for two qualities. Leave the PC alone while it runs.
#   powershell -File tools/bench/story-fps.ps1 [-Quality ultra,high] [-Godot <exe>] [-Size 1920x1080] [-Out <file.csv>]
param(
    [string[]]$Quality = @("ultra", "high"),
    [string]$Godot = "",
    [string]$Size = "1920x1080",
    [string]$Out = ""
)
$repo = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$game = Join-Path $repo "game"
if (-not $Godot) {
    $version = ((Get-Content (Join-Path $game "project.godot") | Select-String 'config/features').ToString() -replace '.*"(\d+\.\d+)".*', '$1')
    $Godot = Get-ChildItem "G:\Godot", "C:\Godot" -Directory -Filter "Godot_v$version*-stable_mono_win64" -ErrorAction SilentlyContinue |
        Sort-Object Name -Descending | ForEach-Object { Join-Path $_.FullName "$($_.Name)_console.exe" } |
        Where-Object { Test-Path $_ } | Select-Object -First 1
    if (-not $Godot) { Write-Host "No Godot $version .NET edition found; pass -Godot <exe>." -ForegroundColor Red; exit 1 }
}
if (-not $Out) { $Out = Join-Path $repo "build\story-fps.csv" }
New-Item -ItemType Directory -Force (Split-Path $Out -Parent) | Out-Null
if (Test-Path $Out) { Remove-Item $Out }

# Where the trio is set down (metres, facing in degrees: 0 east, 90 north) and what is switched off.
$places = @(
    @{ Name = "pod"; At = "640,2490,135" },
    @{ Name = "graveyard"; At = "1094,1581,90" },
    @{ Name = "rim"; At = "2298,1248,270" }
)
$looks = @(
    @{ Name = "all on"; Look = "Hd" },
    @{ Name = "lighting off"; Look = "Hd,lighting=off" },
    @{ Name = "effects off"; Look = "Hd,effects=off" },
    @{ Name = "weather off"; Look = "Hd,weather=off" },
    @{ Name = "scenery off"; Look = "Hd,scenery=off" },
    @{ Name = "models overhauled"; Look = "Hd,models=overhauled" },
    @{ Name = "terrain sharpened"; Look = "Hd,terrain=sharpened" }
)
$total = $Quality.Count * $places.Count * $looks.Count
$run = 0
foreach ($q in $Quality) {
    foreach ($place in $places) {
        foreach ($look in $looks) {
            $run++
            Write-Host ("[{0}/{1}] {2}, {3}, {4}" -f $run, $total, $q, $place.Name, $look.Name) -ForegroundColor Cyan
            $env:MACHINES_MAP = "akt1"
            $env:MACHINES_STORY = "akt1,3"
            $env:MACHINES_SCREENSHOT_STORY = $place.At
            $env:MACHINES_QUALITY = $q
            $env:MACHINES_LOOK = $look.Look
            $env:MACHINES_FPS_LOG = "$Out,$q;$($place.Name);$($look.Name)"
            & $Godot --path $game --resolution $Size --disable-vsync *> $null
        }
    }
}
Remove-Item Env:MACHINES_MAP, Env:MACHINES_STORY, Env:MACHINES_SCREENSHOT_STORY, Env:MACHINES_QUALITY, Env:MACHINES_LOOK, Env:MACHINES_FPS_LOG -ErrorAction SilentlyContinue

Write-Host ""
$rows = Import-Csv $Out -Delimiter ";" -Header Quality, Place, Look, Frames, MeanMs, Fps, LowFps, Window
$rows | Format-Table Quality, Place, Look, Fps, LowFps, MeanMs, Window -AutoSize
Write-Host "Saved to $Out. Fps is the mean, LowFps the slowest hundredth of the frames." -ForegroundColor Green
