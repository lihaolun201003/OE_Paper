param([string]$Out=(Join-Path $HOME ("Fig5a_Replication_"+(Get-Date -Format "yyyyMMdd_HHmmss"))),[string]$Zig="$HOME\Desktop\Graduation Project\tmp\oe_audit_1228\cc\ziglang\zig.exe")
$ErrorActionPreference='Stop'
if(Test-Path -LiteralPath $Out){throw "Choose a new destination"}
python -B "$PSScriptRoot\reproduce_all.py" --out $Out --zig $Zig
if($LASTEXITCODE -ne 0){throw "Check logs in $Out"}
