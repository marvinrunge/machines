# Starts the newest main: pulls origin/main into the main checkout (fast-forward only), builds the C# code, lets Godot
# import new or changed assets when the commit changed, and opens the game. The desktop shortcut "Machines (main)" runs it.
#   powershell -File tools/play-main.ps1 [-NoPull] [-Godot <exe>]
param(
    [switch]$NoPull,
    [string]$Godot = ""
)
$ErrorActionPreference = "Continue"
$repo = Split-Path $PSScriptRoot -Parent
$game = Join-Path $repo "game"
$Host.UI.RawUI.WindowTitle = "Machines (main)"

function Stop-WithMessage([string]$text) {
    Write-Host ""
    Write-Host $text -ForegroundColor Red
    Write-Host "Press a key to close." -ForegroundColor Red
    [void][System.Console]::ReadKey($true)
    exit 1
}

Set-Location $repo
$branch = (git rev-parse --abbrev-ref HEAD).Trim()
if ($branch -ne "main") {
    Stop-WithMessage "The checkout $repo is on '$branch', not main. Switch it to main first."
}

if (-not $NoPull) {
    Write-Host "Fetching origin/main ..." -ForegroundColor Cyan
    git pull --ff-only --quiet origin main
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Could not fast-forward main (offline, or local changes in the way); starting what is here." -ForegroundColor Yellow
    }
}
$commit = (git rev-parse --short HEAD).Trim()
Write-Host "main at $commit  $((git log -1 --format=%s).Trim())" -ForegroundColor Cyan

# The Godot .NET edition the project asks for (config/features in project.godot, e.g. "4.8"), newest patch first.
if (-not $Godot) {
    $features = Select-String -Path (Join-Path $game "project.godot") -Pattern 'config/features=PackedStringArray\("([0-9.]+)"'
    $version = $features.Matches[0].Groups[1].Value
    $Godot = Get-ChildItem "G:\Godot" -Directory -Filter "Godot_v$version*-stable_mono_win64" |
        Sort-Object Name -Descending |
        ForEach-Object { Join-Path $_.FullName "$($_.Name).exe" } |
        Where-Object { Test-Path $_ } |
        Select-Object -First 1
    if (-not $Godot) { Stop-WithMessage "No Godot $version .NET edition found under G:\Godot." }
}
$console = $Godot -replace '\.exe$', '_console.exe'
if (-not (Test-Path $console)) { $console = $Godot }
Write-Host "Godot: $(Split-Path $Godot -Leaf)" -ForegroundColor Cyan

Write-Host "Building ..." -ForegroundColor Cyan
dotnet build (Join-Path $game "Machines.csproj") -nologo -v q
if ($LASTEXITCODE -ne 0) { Stop-WithMessage "The build failed." }

# Import new or changed assets once per commit (the game itself cannot import; the editor does it headless).
$stamp = Join-Path $game ".godot\play-main-imported.txt"
$imported = if (Test-Path $stamp) { (Get-Content $stamp -Raw).Trim() } else { "" }
$importKey = "$commit $(Split-Path $Godot -Leaf)"
if ($imported -ne $importKey) {
    Write-Host "Importing assets (first start after an update can take a while) ..." -ForegroundColor Cyan
    & $console --headless --path $game --import 2>&1 | Out-Null
    Set-Content -Path $stamp -Value $importKey -Encoding ascii
}

Write-Host "Starting the game ..." -ForegroundColor Green
Start-Process -FilePath $Godot -ArgumentList "--path", "`"$game`"" -WorkingDirectory $game
