# The showroom (game/scripts/Showroom.cs): every machine in a hall, its original, overhauled and HD look side by side,
# to fly through with a free camera; no map to load. -Only GRUNT keeps the machines whose name or id contains it;
# -Buildings shows the buildings instead; -Trial <folder> takes HD models from there first (ones not in the game yet).
#   powershell -File tools/showroom.ps1 [-Only GRUNT] [-Buildings] [-Trial <folder>] [-NoBuild] [-Godot <console exe>]
param(
    [string]$Only = "",
    [switch]$Buildings,
    [string]$Trial = "",
    [switch]$NoBuild,
    [string]$Godot = "G:\Godot\Godot_v4.7.2-stable_mono_win64\Godot_v4.7.2-stable_mono_win64_console.exe"
)
$game = Join-Path (Split-Path $PSScriptRoot -Parent) "game"
if (-not $NoBuild) {
    dotnet build (Join-Path $game "Machines.csproj") -nologo -v q
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
$env:MACHINES_SHOWROOM = $Only
$env:MACHINES_HD_TRIAL = $Trial
$env:MACHINES_SHOWROOM_BUILDINGS = $(if ($Buildings) { "1" } else { "" })
& $Godot --path $game --resolution 1600x900 res://scenes/Showroom.tscn
