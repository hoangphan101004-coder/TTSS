$ErrorActionPreference = 'Stop'
Push-Location (Join-Path $PSScriptRoot '..')
try {
    $portable = Join-Path (Get-Location) '../.tools/a1-gcc/mingw64/bin'
    if (Test-Path (Join-Path $portable 'g++.exe')) {
        $env:Path = (Resolve-Path $portable).Path + ';' + $env:Path
    }
    if (Get-Command cl.exe -ErrorAction SilentlyContinue) {
        $version = (Get-Item (Get-Command cl.exe).Source).VersionInfo.FileVersion
        $flags = "MSVC /O2 /fp:precise /openmp /LD"
        & cl.exe /nologo /O2 /fp:precise /openmp /LD native/dot.cpp /Fe:dot.dll
    } elseif (Get-Command g++.exe -ErrorAction SilentlyContinue) {
        $version = (& g++.exe -dumpfullversion)
        $flags = "g++ -O3 -fno-fast-math -ffp-contract=off -fopenmp -shared"
        & g++.exe -O3 -fno-fast-math '-ffp-contract=off' -fopenmp -shared native/dot.cpp -o dot.dll
    } else { throw 'Use x64 Developer PowerShell or add MinGW-w64 g++ to PATH.' }
    if ($LASTEXITCODE -ne 0) { throw 'OpenMP build failed' }
    "$version $flags" | Set-Content -Encoding utf8 build-info.txt
} finally { Pop-Location }

