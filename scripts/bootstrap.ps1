$ErrorActionPreference='Stop'
$root='D:\Chatgpt projects\CoastVision-AI'
if ((Resolve-Path -LiteralPath .).ProviderPath -ne $root -or (Get-PSDrive D).DisplayRoot -or (Get-PSDrive D).Free -lt 100MB){throw 'Invalid workspace or low space'}
foreach($item in @('D:\','D:\Chatgpt projects',$root)){
 if((Get-Item -LiteralPath $item -Force).Attributes -band 1024){throw 'Linked workspace'}
}
function Confirm-CoastPath([string]$name){
 $p=$root
 foreach($part in $name.Split('/')){
 if($part -notmatch '^[a-zA-Z0-9_.-]+$' -or $part.EndsWith('.') -or $part -match '^(CON|AUX|NUL|PRN|LPT[0-9]|COM[0-9])(\.|$)'){throw 'Unsafe path'}
 $p=Join-Path $p $part
 if((Test-Path -LiteralPath $p) -and ((Get-Item -LiteralPath $p -Force).Attributes -band 1024)){throw 'Linked path'}
 }
 return $p
}
foreach($key in ('TEMP TMP TMPDIR CPL_TMPDIR SQLITE_TMPDIR PIP_CACHE_DIR CONDA_PKGS_DIRS CONDA_ENVS_PATH PYTHONPYCACHEPREFIX TORCH_HOME HF_HOME XDG_CACHE_HOME npm_config_cache MPLCONFIGDIR QT_CACHE_DIR QT_PROFILE_DIR PYTEST_CACHE_DIR MLFLOW_TRACKING_URI DOTNET_CLI_HOME NUGET_PACKAGES PYINSTALLER_CONFIG_DIR HOME USERPROFILE LOCALAPPDATA APPDATA XDG_CONFIG_HOME XDG_DATA_HOME' -split ' ')){
 $dest=if($key -match 'TEMP|TMP'){'.local/temp'}elseif($key -eq 'CONDA_ENVS_PATH'){'.local/envs'}else{".local/cache/$key"}
 [Environment]::SetEnvironmentVariable($key,(Confirm-CoastPath $dest),'Process')
}
$env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
$env:PIP_DISABLE_PIP_VERSION_CHECK='1'
$env:HF_HUB_OFFLINE='1'
$env:CUDA_VISIBLE_DEVICES='-1'
$env:NODE_OPTIONS=''
$env:NODE_COMPILE_CACHE=Confirm-CoastPath '.local/cache/node'
foreach($folder in 'temp','cache','envs','logs','state'){[void][IO.Directory]::CreateDirectory((Confirm-CoastPath ".local/$folder"))}

