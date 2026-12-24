. .\scripts\bootstrap.ps1
$zip=Confirm-CoastPath '.local/python.zip'
curl.exe -q -fsS --max-filesize 11249023 https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip -o $zip
if($LASTEXITCODE -or (Get-FileHash $zip -Algorithm MD5).Hash -ne '6d9aa08531d48fcc261ba667e2df17c4'){throw 'Python checksum'}
$z=[IO.Compression.ZipFile]::OpenRead($zip)
$seen=@{}
foreach($e in $z.Entries){
 if($e.Name -ne $e.FullName -or $seen[$e.Name] -or ($e.ExternalAttributes -band 1024) -or (($e.ExternalAttributes -shr 16 -band 61440) -eq 40960)){throw 'zip layout'}
 $seen[$e.Name]=Confirm-CoastPath ('.local/envs/python/'+$e.Name)
}
if(($z.Entries|Measure-Object Length -Sum).Sum -gt 60MB){throw 'zip size'}
$z.Dispose()
$prefix=Confirm-CoastPath '.local/envs/python'
[IO.Compression.ZipFile]::ExtractToDirectory($zip,$prefix)
$wheel=Confirm-CoastPath '.local/envs/python/pip-25.1.1-py3-none-any.whl'
curl.exe -q -fsS --max-filesize 2500000 https://files.pythonhosted.org/packages/29/a2/d40fb2460e883eca5199c62cfc2463fd261f760556ae6290f88488c362c0/pip-25.1.1-py3-none-any.whl -o $wheel
if($LASTEXITCODE -or (Get-FileHash $wheel).Hash -ne '2913a38a2abf4ea6b64ab507bd9e967f3b53dc1ede74b01b0931e1ce548751af'){throw 'pip checksum'}
Add-Content -LiteralPath "$prefix\python311._pth" -Value @('pip-25.1.1-py3-none-any.whl','Lib\site-packages','..\..\..\src')
& "$prefix\python.exe" -B -c "import sys,tempfile,pip;print(sys.executable,tempfile.gettempdir(),pip.__version__)"
