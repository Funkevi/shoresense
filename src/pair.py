from coast import safe,digest
import subprocess,json,datetime as dt,re,sys
base=json.loads(safe('sources.json').read_text())
def get(url,name):
    p=safe('data/pairs/'+name)
    meta=safe('data/pairs/'+name+'.source')
    if p.exists():
        m=json.loads(meta.read_text())
        assert m['url']==url and digest(p)==m['sha256']
        return p
    tmp=safe('data/pairs/'+name+'.partial')
    subprocess.run(['curl.exe','-q','-fsS','--max-time','25','--max-filesize','2200000',url,'-o',str(tmp)],check=True)
    if name.endswith('json'):json.loads(tmp.read_bytes())
    else:assert tmp.read_bytes()[:2] in [b'II',b'MM',b'CD',b'\x89H']
    meta.write_text(json.dumps(dict(url=url,sha256=digest(tmp),utc=dt.datetime.now(dt.timezone.utc).isoformat())))
    tmp.rename(p)
    return p
for date in sys.argv[1:]:
    assert re.fullmatch('202[345][0-9]{4}',date)
    day=dt.date.fromisoformat(date).isoformat()
    try:
        query=f'bbox=-75.75,36.18,-75.74,36.19&datetime={day}T00:00:00Z/{day}T23:59:59Z'
        f=json.loads(get('https://earth-search.aws.element84.com/v1/search?collections=sentinel-2-l2a&'+query,date+'earth.json').read_bytes())['features'][0]['properties']
        print(date,f['datetime'],f['eo:cloud_cover'],flush=True)
        if date=='20240723' or f['eo:cloud_cover']>35:continue
        item=json.loads(get('https://planetarycomputer.microsoft.com/api/stac/v1/search?collections=sentinel-2-l2a&'+query,date+'scene.json').read_bytes())['features'][0]
        assert item['properties']['s2:product_uri'].rsplit('_',1)[0]==f['s2:product_uri'].rsplit('_',1)[0]
        for k in ('crop','survey','gauge'):
            url=base[k]['url'].replace(base['scene']['url'].split('/')[-1],item['id']).replace('20240723',date)
            get(url,date+k+base[k]['ext'])
        print('paired',date,flush=True)
    except Exception as e: print(date,type(e).__name__,str(e)[:100],flush=True)

