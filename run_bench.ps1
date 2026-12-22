# Kiem tra tinh dung + benchmark cho dict_attack (OpenMP).
# Ket qua ghi ra results\raw_bench.txt.
# Chay:  powershell -ExecutionPolicy Bypass -File .\run_bench.ps1
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
# dict_attack in UTF-8; bao PowerShell giai ma UTF-8.
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$exe = '.\dict_attack.exe'
if (-not (Test-Path $exe)) { throw "Khong thay dict_attack.exe. Chay build.ps1 truoc." }
New-Item -ItemType Directory -Force -Path results | Out-Null
$out = 'results\raw_bench.txt'
"OpenMP dictionary attack - $(Get-Date -Format s)" | Set-Content $out -Encoding utf8

function Get-Target($genOutput) {
    ($genOutput | Select-String 'target_hex=([0-9a-f]{64})').Matches[0].Groups[1].Value
}

# 1) Tinh dung: muc tieu cay o vi tri du doan phai duoc tim dung chi so
foreach ($pos in 'first','middle','last','absent') {
    $g = & $exe gen "chk_$pos.jsonl" 100000 20261206 $pos
    $t = Get-Target $g
    $r1 = & $exe search "chk_$pos.jsonl" $t 1
    $r8 = & $exe search "chk_$pos.jsonl" $t 8
    "check pos=$pos | 1 thread: $r1 | 8 threads: $r8" | Add-Content $out -Encoding utf8
    Remove-Item "chk_$pos.jsonl"
}

# 2) Benchmark: S va E cho N = 10^3, 10^5, 10^6 voi 1/2/4 luong
foreach ($n in 1000, 100000, 1000000) {
    $g = & $exe gen "b_$n.jsonl" $n 20261206 absent
    $t = Get-Target $g
    "" | Add-Content $out -Encoding utf8
    "===== N=$n =====" | Add-Content $out -Encoding utf8
    & $exe bench "b_$n.jsonl" $t '1,2,4' | Add-Content $out -Encoding utf8
    if ($n -eq 1000000) {
        "" | Add-Content $out -Encoding utf8
        "===== N=$n, quet so luong =====" | Add-Content $out -Encoding utf8
        & $exe bench "b_$n.jsonl" $t '1,2,4,6,8,12,16,20' | Add-Content $out -Encoding utf8
    }
    Remove-Item "b_$n.jsonl"
}
"DONE" | Add-Content $out -Encoding utf8
Write-Host "Done -> $out"
