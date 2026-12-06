param([string]$PythonExe = '')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
if (-not $PythonExe) {
    $localPython = Join-Path $projectRoot '.tools\python312\python.exe'
    if (Test-Path -LiteralPath $localPython) { $PythonExe = $localPython }
}
if (-not $PythonExe) {
    $launcher = Get-Command py -ErrorAction SilentlyContinue
    if ($launcher) {
        $PythonExe = & $launcher.Source -3.12 -c 'import sys; print(sys.executable)'
        if ($LASTEXITCODE -ne 0) { $PythonExe = '' }
    }
}
if (-not $PythonExe) {
    $candidate = Get-Command python -ErrorAction SilentlyContinue
    if ($candidate -and $candidate.Source -notlike '*\WindowsApps\*') {
        $PythonExe = $candidate.Source
    }
}
if (-not $PythonExe -or -not (Test-Path -LiteralPath $PythonExe)) {
    throw 'Chua tim thay Python. Cai Python 3.12 x64 tu python.org, hoac truyen -PythonExe duong_dan_python.exe.'
}
# Avoid embedded double quotes: Windows PowerShell 5.1 strips them in native arguments.
& $PythonExe -c 'import sys, struct; sys.exit(0 if sys.version_info[:2] == (3, 12) and struct.calcsize(chr(80)) == 8 else 1)'
if ($LASTEXITCODE -ne 0) { throw 'Sai phien ban Python.' }
$venvPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $venvPython)) {
    & $PythonExe -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Khong tao duoc .venv.' }
}
& $venvPython -c 'import sys, struct; sys.exit(0 if sys.version_info[:2] == (3, 12) and struct.calcsize(chr(80)) == 8 and sys.prefix != sys.base_prefix else 1)'
if ($LASTEXITCODE -ne 0) { throw '.venv phai dung Python 3.12 x64. Kiem tra lai moi truong ao.' }
& $venvPython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Cai NumPy that bai. Kiem tra ket noi PyPI.' }
& $venvPython scripts/check_environment.py
if ($LASTEXITCODE -ne 0) { throw 'Kiem tra moi truong GPU that bai.' }
Write-Host 'Moi truong da san sang.'
