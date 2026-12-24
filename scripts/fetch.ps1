. .\scripts\bootstrap.ps1
foreach($dir in 'runs','data/raw','docs/images'){[void][IO.Directory]::CreateDirectory((Confirm-CoastPath $dir))}
$registry=Get-Content sources.json -Raw|ConvertFrom-Json -AsHashtable
foreach($name in 'survey','gauge','scene','crop'){
 $record=$registry[$name]
 $file=Confirm-CoastPath ("data/raw/"+$name+$record.ext)
 if(Test-Path -LiteralPath $file){continue}
 $part=Confirm-CoastPath "data/raw/$name.partial"
 if(Test-Path -LiteralPath $part){throw 'Check existing partial before retrying'}
 if($record.url -notmatch '^https://(api\.tidesandcurrents\.noaa\.gov|chlthredds\.erdc\.dren\.mil|planetarycomputer\.microsoft\.com)/'){throw 'Unknown source'}
 curl.exe -q -fsS --max-filesize 2000000 --max-time 60 $record.url -o $part
 if($LASTEXITCODE -or (Get-FileHash $part).Hash -ne $record.sha256){throw "Verify $name revision"}
}
