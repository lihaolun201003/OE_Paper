$ErrorActionPreference='Stop'
$b=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if($b -ne "$HOME\Fig5b_Ablation_Seed11_20270102_202535"){throw 'Wrong project'}
Set-Location $b
$deadline=(Get-Date).AddMinutes(6)
while(!(Select-String -SimpleMatch 'B3 exit' -Path '10_Reports\restart1.log' -Quiet)){
 if ((Get-Date) -gt $deadline){throw 'No restart exit'}
 Start-Sleep -Seconds 2
}
foreach($dir in (Get-ChildItem -Directory -Filter '0?_B*')){
 if (!(Test-Path "$dir\timing.json")){throw 'Cannot validate. Missing terminal record'}
}
foreach($f in @('10_Reports\validation.log','10_Reports\reconciliation.log','11_PreCorrection\10_Reports\validation.log','10_Reports\saved_checkpoints.log')){
 if(Test-Path -LiteralPath $f){throw 'Do not replace earlier audit'}
}
Set-Location "$b\02_SourceCode"
python -B -u postprocess.py *> ..\10_Reports\validation.log
Get-Content ..\10_Reports\validation.log -Tail 24
python -B -u compare.py *> ..\10_Reports\reconciliation.log
Get-Content ..\10_Reports\reconciliation.log -Tail 14
Set-Location "$b\11_PreCorrection\02_SourceCode"
python -B -u postprocess.py B1 B2 *> ..\10_Reports\validation.log
Get-Content ..\10_Reports\validation.log -Tail 15
Set-Location $b
python -B -u .\_build\verify_extra.py *> .\10_Reports\saved_checkpoints.log
Get-Content .\10_Reports\saved_checkpoints.log -Tail 20
Get-Date -Format o
