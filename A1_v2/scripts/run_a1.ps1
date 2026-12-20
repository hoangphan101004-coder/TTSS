param([string]$Output = ('results/run_'+(Get-Date -Format 'yyyyMMdd_HHmmss')),
      [string]$Python = 'python', [int]$Platform = 0, [int]$Device = 0,
      [ValidateSet('openmp','pilot')][string]$Cpu = 'openmp')
$ErrorActionPreference = 'Stop'
Push-Location (Join-Path $PSScriptRoot '..')
try {
    if ($Python -eq 'python' -and (Test-Path '../.venv/Scripts/python.exe')) {
        $Python = (Resolve-Path '../.venv/Scripts/python.exe').Path
    }
    if (Test-Path $Output) {throw 'Choose a fresh output directory'}
    if ($Cpu -eq 'openmp') { & ./scripts/build.ps1 }
    $env:A1_PLATFORM = "$Platform"
    $env:A1_DEVICE = "$Device"
    & $Python -m unittest discover -s tests -v
    if ($LASTEXITCODE -ne 0) {throw 'Tests failed'}
    & $Python -m src.a1_benchmark --cpu $Cpu --platform $Platform --device $Device --output $Output
    if ($LASTEXITCODE -ne 0) {throw 'Experiment failed'}
    & $Python -m src.a1_analyze --input $Output
    if ($LASTEXITCODE -ne 0) {throw 'Analysis failed'}
} finally {Pop-Location}
