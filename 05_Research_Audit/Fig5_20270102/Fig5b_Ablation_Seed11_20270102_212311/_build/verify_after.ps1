$ErrorActionPreference='Stop'
$proj=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location -LiteralPath $proj
$cap=(Get-Date).AddMinutes(125)
while (!(Select-String -Path ".\10_Reports\campaign.log" -SimpleMatch 'B4 exit 0' -Quiet)){
 if((Get-Date) -gt $cap -or (Select-String -Path ".\10_Reports\campaign.log" -Pattern 'exit [1-9]' -Quiet)){throw 'Campaign interrupted'}
 Start-Sleep -Seconds 3
}
Set-Location "$proj\02_SourceCode"
foreach($script in @('validate','collect','time_checkpoints')){
 $log="..\10_Reports\$script.log"
 if(Test-Path -LiteralPath $log){throw "Cannot overwrite $script.log"}
 python -B -u "$script.py" *> $log
 $rc=$LASTEXITCODE
 Get-Content $log -Tail 13
 if($rc){throw "inspect $log"}
}
Get-Date -Format o
