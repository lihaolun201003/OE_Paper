param([string]$Zig="$env:TEMP\zero_1024_build\ziglang\zig.exe")
$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
$env:PYTHONUTF8="1"
$env:PYTHONDONTWRITEBYTECODE="1"
$env:OPENBLAS_NUM_THREADS="1"
$env:OMP_NUM_THREADS="1"
$env:WAVEGUIDE_ROUTER_ROOT="$PSScriptRoot\OpticalWaveguideRouter2D"
if ((Test-Path Z) -or (Test-Path cold) -or (Test-Path radius_run)) {throw "Run in a new directory"}
if (!(Test-Path archive_check)) {python -B pkg\recount.py --out archive_check *> recount.log}
if (!(Test-Path preflight)) {python -B pkg\rerun_local.py --repos repos --out preflight --steps prepare *> prepare.log}
if (!(Test-Path OpticalWaveguideRouter2D\outputs)) { Copy-Item preflight\outputs OpticalWaveguideRouter2D\outputs -Recurse }
$Zprocess=Start-Process -FilePath (Get-Command python).Source -ArgumentList @("-B","-u","experiments\zero_crossing_1024\reproduce.py","Z","--solve","--full","--zig","`"$Zig`"") -RedirectStandardOutput "solve.log" -RedirectStandardError "solve.err" -WindowStyle Hidden -PassThru
python -B -u pkg\rerun_local.py --repos repos --out cold --steps cold *> cold.log
$Zprocess.WaitForExit()
python -B -u pkg\rerun_local.py --repos repos --out radius_run --steps current v2 *> radius.log

