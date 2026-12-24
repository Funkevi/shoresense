from coast import safe,digest,utc
import subprocess,gzip,io,hashlib,time,json
days={'2024 03 12','2024 07 23','2025 08 29'}
for year in ['2024','2025']:
    dest=safe('data/raw/44056-'+year+'.json')
    if dest.exists():continue
    url=f'https://www.ndbc.noaa.gov/data/historical/stdmet/44056h{year}.txt.gz'
    blob=subprocess.check_output(['curl.exe','-q','-fsS','--max-filesize','250000','--max-time','30',url])
    with gzip.GzipFile(fileobj=io.BytesIO(blob)) as f:
        lines=f.read(8000001)
    assert len(lines)<=8000000
    selected=[s.decode().split() for s in lines.splitlines() if s[:10].decode() in days]
    header=lines.splitlines()[0].decode().split()
    assert 'WVHT' in header and len(selected)>0
    print(header,selected[0],len(selected))
    with dest.open('x') as out:json.dump(dict(url=url,utc=utc(time.time()),archive_sha256=hashlib.sha256(blob).hexdigest(),fields=header,observations=selected),out)

