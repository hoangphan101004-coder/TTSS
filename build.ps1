# Bien dich dict_attack bang g++ (MinGW/WinLibs).
# Xu ly truong hop duong dan trinh bien dich co dau cach (MinGW khong link duoc
# tu thu muc co dau cach).
# Chay:  powershell -ExecutionPolicy Bypass -File .\build.ps1
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

# 1) Tim g++
$gpp = (Get-Command g++ -ErrorAction SilentlyContinue).Source
if (-not $gpp) {
    $wl = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Directory -Filter "BrechtSanders.WinLibs*" -ErrorAction SilentlyContinue | Select-Object -First 1
    $wlgpp = if ($wl) { Join-Path $wl.FullName "mingw64\bin\g++.exe" } else { "" }
    foreach ($p in @(
        $wlgpp,
        "C:\msys64\mingw64\bin\g++.exe",
        "C:\MinGW\bin\g++.exe")) {
        if ($p -and (Test-Path $p)) { $gpp = $p; break }
    }
}
if (-not $gpp) { throw "Khong tim thay g++. Hay cai MinGW-w64 (vi du: winget install BrechtSanders.WinLibs.POSIX.UCRT) roi chay lai." }
Write-Host "g++: $gpp"

$flags = @('-O3','-std=c++17','-fopenmp','-static','-static-libgcc','-static-libstdc++')
$env:GCC_EXEC_PREFIX = $null

if ($gpp -match '\s') {
    # Duong dan co dau cach: dung ten 8.3 cho prefix va thu muc bin.
    $fso  = New-Object -ComObject Scripting.FileSystemObject
    $bin  = Split-Path $gpp
    $root = Split-Path $bin
    $binShort  = $fso.GetFolder($bin).ShortPath
    $rootShort = $fso.GetFolder($root).ShortPath
    $env:GCC_EXEC_PREFIX = ($rootShort -replace '\\','/') + '/lib/gcc/'
    $flags += "-B$($binShort -replace '\\','/')/"
    Write-Host "Phat hien duong dan co dau cach -> dung ten 8.3."
}

& $gpp @flags src\dict_attack.cpp -o dict_attack.exe
if ($LASTEXITCODE -ne 0) { throw "Bien dich that bai." }
Write-Host "OK -> dict_attack.exe"
