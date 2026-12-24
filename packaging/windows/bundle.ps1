. .\scripts\bootstrap.ps1
$folder=Confirm-CoastPath 'dist/windows/CoastVisionAI'
$zip=Confirm-CoastPath 'dist/windows/ShorelineChangeTracker-0.1.1.zip'
if(Get-ChildItem -LiteralPath $folder -Force -Recurse -Attributes ReparsePoint){throw 'links'}
if(Test-Path -LiteralPath $zip){throw 'Preserve existing archive'}
& .local/envs/python/python.exe packaging/windows/zip.py $folder $zip
if($LASTEXITCODE){throw 'archive'}
$hash=(Get-FileHash -LiteralPath $zip).Hash
$source=Confirm-CoastPath '.local/temp/Setup.cs'
[IO.File]::WriteAllText($source,[IO.File]::ReadAllText((Confirm-CoastPath 'packaging/windows/Setup.cs')).Replace('ZIPHASH',$hash),[Text.UTF8Encoding]::new($true))
$setup=Confirm-CoastPath 'dist/windows/CoastVisionAI-Setup-x64.exe'
& 'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe' /nologo /target:winexe /platform:x64 /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll "/out:$setup" $source
if($LASTEXITCODE){throw 'setup compilation'}
Get-FileHash -LiteralPath $zip,$setup,"$folder\CoastVisionAI.exe" | ForEach-Object {$_.Hash+'  '+[IO.Path]::GetFileName($_.Path)} | Set-Content -LiteralPath (Confirm-CoastPath 'dist/windows/SHA256SUMS.txt') -Encoding ascii
Get-Content -LiteralPath (Confirm-CoastPath 'dist/windows/SHA256SUMS.txt')

