# The scene the races' colours are set in (game/scripts/RaceColours.cs): one machine in all four races, its original
# behind, its HD look in front, with colour pickers. Saving writes classic/built/race-colours.json, which the HD look reads
# at its next start. -Unit GRUNT starts with the first machine whose id contains it; -Trial <folder> takes HD models from
# there first (by default the hand-built ones not in the game yet, where they are).
#   powershell -File tools/race-colours.ps1 [-Unit GRUNT] [-Trial <folder>] [-NoBuild] [-Godot <console exe>]
param(
    [string]$Unit = "",
    [string]$Trial = "",
    [switch]$NoBuild,
    [string]$Godot = "G:\Godot\Godot_v4.7.2-stable_mono_win64\Godot_v4.7.2-stable_mono_win64_console.exe"
)
$root = Split-Path $PSScriptRoot -Parent
$game = Join-Path $root "game"
if (-not $NoBuild) {
    dotnet build (Join-Path $game "Machines.csproj") -nologo -v q
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
$built = Join-Path $root "renders\hd-parts\probe-hand"
if (-not $Trial -and (Test-Path $built)) { $Trial = $built }
$env:MACHINES_COLOURS = $Unit
$env:MACHINES_HD_TRIAL = $Trial
& $Godot --path $game --resolution 1600x900 res://scenes/RaceColours.tscn
