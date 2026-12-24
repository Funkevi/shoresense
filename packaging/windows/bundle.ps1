. .\scripts\bootstrap.ps1
$folder=Confirm-CoastPath 'dist/windows/CoastVisionAI'
$zip=Confirm-CoastPath 'dist/windows/ShorelineChangeTracker-0.1.0.zip'
if(Get-ChildItem -LiteralPath $folder -Force -Recurse -Attributes ReparsePoint){throw 'links'}
[IO.Compression.ZipFile]::CreateFromDirectory($folder,$zip,[IO.Compression.CompressionLevel]::Fastest,$false)
$hash=(Get-FileHash -LiteralPath $zip).Hash
$source=Confirm-CoastPath '.local/temp/Setup.cs'
(Get-Content -Raw packaging/windows/Setup.cs).Replace('ZIPHASH',$hash) | Set-Content -LiteralPath $source
$setup=Confirm-CoastPath 'dist/windows/CoastVisionAI-Setup-x64.exe'
& 'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe' /nologo /target:winexe /platform:x64 /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll "/out:$setup" $source
if($LASTEXITCODE){throw 'setup compilation'}
Get-FileHash -LiteralPath $zip,$setup,"$folder\CoastVisionAI.exe" | ForEach-Object {$_.Hash+'  '+[IO.Path]::GetFileName($_.Path)} | Tee-Object -FilePath (Confirm-CoastPath 'dist/windows/SHA256SUMS.txt')

