$ErrorActionPreference='Stop'
$b=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if($b -ne "$HOME\Fig5b_Ablation_Seed11_20270102_202535"){throw 'Wrong project'}
Set-Location $b
$old=(Resolve-Path '11_PreCorrection').Path
if($old -ne "$b\11_PreCorrection"){throw 'Wrong trace folder'}
if(!(Test-Path -LiteralPath '05_B2_WithoutGeometry\timing.json')){throw 'B2 still running'}
New-Item -ItemType Directory -Path "$old\initial_config" | Out-Null
foreach($s in @('04_B1_CrossingFreeOnly','05_B2_WithoutGeometry','06_B3_WithoutLayerAssignment','10_Reports','03_Configurations\locked.json','03_Configurations\locked.sha256','03_Configurations\freeze.log','03_Configurations\build.json','03_Configurations\environment.json')){
 $from=(Resolve-Path -LiteralPath (Join-Path $b $s)).Path
 if($from -ne "$b\$s" -or !$from.StartsWith($b+'\')){throw $from}
 $isFolder=(Get-Item -LiteralPath $from).PSIsContainer
 $to=if ($isFolder) {$old} else {"$old\initial_config"}
 if (!(Resolve-Path $to).Path.StartsWith($old) -or (Test-Path (Join-Path $to (Split-Path $from -Leaf)))){throw $to}
 Move-Item -LiteralPath $from -Destination $to
 if($isFolder){New-Item -ItemType Directory -Path $from | Out-Null}
}
Set-Location "$b\02_SourceCode"
python -B ..\_build\activate_joint.py
if($LASTEXITCODE){throw 'source diff'}
& $zig c++ -O3 -DNDEBUG -std=c++17 -Wall -Wextra 02_Router\kernel.cpp -o 02_Router\router.exe *> ..\_build\compile_joint.log
if($LASTEXITCODE){Get-Content ..\_build\compile_joint.log -Tail 8;throw 'compile'}
$info=Get-Content "$old\03_Configurations\build.json" -Raw | ConvertFrom-Json
$info.KernelSHA256=(Get-FileHash 02_Router\router.exe).Hash
$info | ConvertTo-Json | Set-Content ..\03_Configurations\build.json -Encoding utf8NoBOM
python -B freeze.py *> ..\03_Configurations\freeze.log
if($LASTEXITCODE){throw 'config'}
Get-Content ..\03_Configurations\freeze.log
python -B -u run_groups.py *> ..\10_Reports\campaign.log
Get-Content ..\10_Reports\campaign.log -Tail 15

