param([Parameter(Mandatory)][ValidatePattern('^[0-9a-f]{12}$')][string]$Run)
. .\scripts\bootstrap.ps1
$dest=Confirm-CoastPath 'dist/windows/CoastVisionAI'
if((Get-PSDrive D).Free -lt 3GB){throw 'Insufficient headroom'}
$src=Confirm-CoastPath '.local/envs/python'
foreach($item in Get-ChildItem -LiteralPath $src -Recurse -Force){
 if($item.Attributes -band 1024){throw 'Link in runtime'}
}
if(!(Test-Path -LiteralPath "$dest\runtime")){
[void][IO.Directory]::CreateDirectory("$dest\runtime\Lib\site-packages")
Get-ChildItem -LiteralPath $src -File | Where-Object {$_.Extension -in '.exe','.pyd','.dll','.zip','.txt'} | Copy-Item -Destination "$dest\runtime"
foreach($pkg in 'PySide6','shiboken6'){
 Copy-Item -LiteralPath "$src\Lib\site-packages\$pkg" -Recurse -Destination "$dest\runtime\Lib\site-packages"
}
@('python311.zip','.','Lib\site-packages') | Set-Content -LiteralPath "$dest\runtime\python311._pth" -Encoding ascii
}
Copy-Item -LiteralPath 'src\coast.py','src\desktop.py','src\review.py','src\scheme.py','src\page.py' -Destination "$dest\runtime" -Force
[void][IO.Directory]::CreateDirectory("$dest\web")
Copy-Item -LiteralPath 'web\index.html' -Destination "$dest\web" -Force
$Run | Set-Content -LiteralPath "$dest\run.txt" -Encoding ascii
& 'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe' /nologo /target:winexe /platform:x64 "/out:$dest\CoastVisionAI.exe" packaging\windows\Atlas.cs
if($LASTEXITCODE){throw 'Compiler failed'}
Get-FileHash -LiteralPath "$dest\CoastVisionAI.exe" | Format-List
