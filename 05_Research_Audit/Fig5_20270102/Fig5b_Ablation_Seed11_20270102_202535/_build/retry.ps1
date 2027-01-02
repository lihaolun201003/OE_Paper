param([int]$Attempt=1)
$ErrorActionPreference='Stop'
$b=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if($b -ne "$HOME\Fig5b_Ablation_Seed11_20270102_202535"){throw 'Wrong project'}
Set-Location -LiteralPath $b
if($Attempt -eq 1) {
  $until=(Get-Date).AddMinutes(6)
  while(!(Select-String -SimpleMatch 'B4 exit' -Path ".\10_Reports\campaign.log" -Quiet)){
    if ((Get-Date) -gt $until){throw 'Waiting for B4'}
    Start-Sleep -Seconds 1
  }
}
if((Get-FileHash '03_Configurations\locked.json').Hash.ToLower() -ne 'e760e4c3e04da42990c9c072d698d43df95a823ae6c97388d57c395545e369c6') {throw 'configuration differs'}
$archive="$b\12_Timeout_Attempt$Attempt"
if(Test-Path -LiteralPath $archive){throw 'Existing retry'}
New-Item -Path $archive -ItemType Directory | Out-Null
$archive=(Resolve-Path -LiteralPath $archive).Path
if ($archive -ne "$b\12_Timeout_Attempt$Attempt"){throw 'Wrong trace folder'}
$retry=@()
foreach($d in @('06_B3_WithoutLayerAssignment','07_B4_FullMethod')){
  $group=$d.substring(3,2)
  $root=(Resolve-Path -LiteralPath (Join-Path $b $d)).Path
  if ($root -ne "$b\$d" -or !$root.StartsWith($b+'\')){throw 'wrong source'}
  if (Test-Path -LiteralPath "$root\timing.json"){continue}
  if ((Test-Path -LiteralPath "$root\native\final.moves") -or !(Test-Path -LiteralPath "$root\native\pack.moves")){throw 'state unclear'}
  $log=(Resolve-Path -LiteralPath "$b\10_Reports\${group}_run.log").Path
  if ($log -ne "$b\10_Reports\${group}_run.log" -or !(Select-String -Path $log -SimpleMatch 'subprocess.TimeoutExpired:' -Quiet)){throw 'no evidence of timer interrupt'}
  if ((Test-Path -LiteralPath "$archive\$d") -or (Test-Path -LiteralPath "$archive\${group}_run.log")){throw 'would overwrite'}
  Move-Item -LiteralPath $root -Destination $archive
  Move-Item -LiteralPath $log -Destination $archive
  New-Item -ItemType Directory -Path $root | Out-Null
  $retry+=$group
}
if ($retry.Count -lt 1) {throw 'no restart needed'}
Copy-Item -LiteralPath "$b\10_Reports\campaign.log" -Destination $archive
Set-Location -LiteralPath "$b\02_SourceCode"
"$(Get-Date -Format o) Incomplete writes at timeout; no final schedule. New empty directories, unchanged frozen arguments. $retry" | Set-Content "$archive\reason.txt" -Encoding utf8NoBOM
python -B -u run_groups.py @retry *> "..\10_Reports\restart$Attempt.log"
Get-Content "..\10_Reports\restart$Attempt.log" -Tail 10
foreach($g in $retry){
 if (!(Get-ChildItem -Path "..\0?_${g}_*\timing.json")){throw 'no timing data'}
}
