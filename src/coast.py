import csv, json, os, sys, hashlib, sqlite3, math, uuid, stat
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(r'D:\Chatgpt projects\CoastVision-AI')
def safe(name):
    p=ROOT
    if Path.cwd()!=ROOT or ROOT.resolve()!=ROOT or os.environ.get('TEMP')!=str(ROOT/'.local/temp'):
        raise RuntimeError('Run bootstrap first')
    for part in name.split('/'):
        import re
        if not re.fullmatch(r'[\w.-]+',part) or part.endswith('.') or Path(part).is_reserved():
            raise ValueError(name)
        p=p/part
        if os.path.lexists(p) and (p.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT or p.resolve()!=p):
            raise ValueError('linked path')
    return p
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def utc(t):return datetime.fromtimestamp(float(t),timezone.utc).isoformat()
def crossing(x,z,h):
    hits=[]
    for i in range(len(x)-1):
        if min(z[i:i+2])<=h<=max(z[i:i+2]):
            if z[i]==z[i+1]:return None,'multiple'
            a=x[i]+(h-z[i])*(x[i+1]-x[i])/(z[i+1]-z[i])
            if not hits or a!=hits[-1]:hits.append(a)
    return (float(hits[0]),'ok') if len(hits)==1 else (None,'multiple' if hits else 'missing')
def correct(x,level,slope,extent,*,datum,proxy,approved,normalized):
    if datum!='NAVD88' or proxy!='waterline' or approved is not True or normalized is not False:raise ValueError('unapproved correction')
    if not all(map(math.isfinite,[x,level,slope,*extent])) or slope<=0.005:raise ValueError('invalid slope or value')
    y=x+level/slope
    if not extent[0]<=min(x,y)<=max(x,y)<=extent[1]:raise ValueError('extrapolation')
    return y
def pilot():
    import numpy as np, rasterio, netCDF4, pyproj
    files=json.loads(safe('sources.json').read_text())
    if set(files)!={'scene','survey','crop','gauge'}:raise ValueError('sources')
    for k,v in files.items():
        p=safe('data/raw/'+k+'.partial')
        target=safe('data/raw/'+k+v['ext'])
        if not target.exists():
            if digest(p)!=v['sha256']:raise ValueError(k)
            p.rename(target)
        if digest(target)!=v['sha256']:raise ValueError(k)
        v.update(path=target.relative_to(ROOT).as_posix(),ingested=utc(target.stat().st_mtime))
    scene=json.loads(safe(files['scene']['path']).read_text())
    gauge=json.loads(safe(files['gauge']['path']).read_text())
    from series import read,process
    timestamp=read('20240723','earth.json')['features'][0]['properties']['datetime']
    ts=datetime.fromisoformat(timestamp).timestamp()
    levels={datetime.fromisoformat(r['t']+'+00:00').timestamp():r for r in gauge['data']}
    if len(levels)!=len(gauge['data']) or gauge['metadata']['id']!='8651370':raise ValueError('station')
    gt=max(t for t in levels if t<=ts)
    g=levels[gt]
    if ts-gt>360 or g['q']!='v' or g['f']!='0,0,0,0':raise ValueError('gauge unavailable')
    level=float(g['v'])
    run=uuid.uuid4().hex[:12]
    out=safe('runs/'+run+'.partial')
    out.mkdir()
    with rasterio.open(safe(files['crop']['path'])) as r:
        if r.crs.to_epsg()!=32618 or r.count!=6:raise ValueError('grid')
        green,nir,scl,red,blue,alpha=r.read().astype(float)
        transform=r.transform
        rgb=np.clip((np.stack([red,green,blue])-1000)*.09,0,255).astype('uint8')
        with rasterio.open(out/'scene.png','w',driver='PNG',width=r.width,height=r.height,count=3,dtype='uint8') as png:png.write(rgb)
        valid=np.isin(scl,[4,5,6])&(alpha>0)&(green>0)&(nir>0)
        a,b=(green-1000)/10000,(nir-1000)/10000
        valid &= abs(a+b)>1e-6
        index=np.divide(a-b,a+b,out=np.full_like(a,np.nan),where=valid)
        with rasterio.open(out/'index.tif','w',driver='GTiff',width=r.width,height=r.height,count=1,dtype='float32',crs=r.crs,transform=transform,nodata=-9999) as f:
            f.write(np.where(valid,index,-9999).astype('float32'),1)
    with netCDF4.Dataset(str(safe(files['survey']['path']))) as d:
        x,y,z,t,line,lon,lat=[d[k][:].filled(np.nan) for k in ('xFRF','yFRF','elevation','time','profileNumber','lon','lat')]
        (out/'credits.txt').write_text(d.acknowledgement+'\n'+d.license,encoding='utf8')
    if not np.isfinite([x,y,z,t,line,lon,lat]).all():raise ValueError('missing survey')
    # Approximate geographic overlay only. The horizontal datum must be reviewed.
    east,north=pyproj.Transformer.from_crs(4326,32618,always_xy=True).transform(lon,lat)
    u,v=~transform*(east,north)
    rows=[]
    for key in sorted(set(line),key=lambda k:(-abs(k-515),k)):
        ix=np.where(line==key)[0]
        ix=ix[np.argsort(x[ix])]
        if len(ix)<2:continue
        X,Z=x[ix],z[ix]
        ref,reason=crossing(X,Z,0.)
        wet,flag=crossing(X,Z,level)
        slope=shift=None
        if ref is not None and wet is not None:
            near=abs(X-ref)<=10
            if near.sum()>=3:
                slope=float(-np.polyfit(X[near],Z[near],1)[0])
                if slope>.005:shift=level/slope
        cut=ix[x[ix]<260]
        points=[[round(u[j],2),round(v[j],2),round(x[j],3),round(z[j],3),int(t[j])] for j in cut]
        rows.append(dict(id=int(key),ref=ref,wet=wet,reason=reason,level_crossing=flag,slope=slope,planar_offset=shift,points=points))
    chosen=[r for r in rows if r['ref'] is not None and r['wet'] is not None and r['points'] and r['planar_offset'] is not None][:10]
    for row in rows:row['candidate']=row in chosen
    tides=[[int(tt),float(rr['v']) if rr['q']=='v' and rr['f']=='0,0,0,0' and rr['v'] else None] for tt,rr in sorted(levels.items())]
    data=dict(tides=tides,scene=scene['id'],time=timestamp,station=gauge['metadata'],level=level,gauge_time=utc(gt),lag=ts-gt,flags=g['f'],quality=g['q'],samples=len(levels),profiles=len(rows),records=len(x),start=utc(t.min()),end=utc(t.max()),valid=int(valid.sum()),pixels=valid.size,grid=list(transform),rows=rows)
    data['series']=process(out)
    (out/'evidence.json').write_text(json.dumps(data,allow_nan=False))
    with (out/'profiles.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,[k for k in rows[0] if k!='points'],extrasaction='ignore')
        w.writeheader();w.writerows(rows)
    db=sqlite3.connect(out/'catalog.sqlite')
    db.executescript('PRAGMA foreign_keys=ON; PRAGMA user_version=1; CREATE TABLE profile(id INTEGER PRIMARY KEY, evidence TEXT NOT NULL);')
    db.executemany('INSERT INTO profile VALUES(?,?)',[(r['id'],json.dumps(r)) for r in rows])
    db.commit();db.close()
    html=safe('web/index.html').read_text(encoding='utf8').replace('DATA_HERE',json.dumps(data).replace('<','\\u003c'))
    (out/'index.html').write_text(html,encoding='utf8')
    with rasterio.open(out/'index.tif') as check:
        assert check.transform==transform and check.crs.to_epsg()==32618 and check.read(1,masked=True).count()==valid.sum()
    import pyogrio,struct
    geom=[]
    for row in chosen:
        ids=np.where(line==row['id'])[0]
        ids=ids[np.argsort(x[ids])]
        xy=[(east[i],north[i]) for i in ids]
        geom.append(struct.pack('<BII',1,2,len(xy))+b''.join(struct.pack('<dd',*p) for p in xy))
    pyogrio.raw.write(str(out/'transects.gpkg'),np.array(geom,dtype=object),
        [np.array([r['id'] for r in chosen]),np.array(['candidate']*len(chosen))],
        ['frf_id','review'],driver='GPKG',geometry_type='LineString',crs='EPSG:32618',layer='tracks')
    with sqlite3.connect(out/'transects.gpkg') as db:
        assert db.execute('select srs_id from gpkg_geometry_columns').fetchone()==(32618,)
        assert {k for k, in db.execute('select frf_id from tracks')}=={r['id'] for r in chosen}
    db.close()
    with (out/'quality_exclusions.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['profile_id','indicator','reason'])
        for r in rows:
            for field in ['reason','level_crossing']:
                if r[field]!='ok':w.writerow([r['id'],'NAVD88_0' if field=='reason' else 'gauge_elevation',r[field]])
    manifest=dict(run=run,stage='inspect',version=1,inputs=files,code=digest(Path(__file__)),web=digest(safe('web/index.html')),outputs={p.name:digest(p) for p in out.iterdir()})
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
    out.rename(safe('runs/'+run))
    print(run,{k:v for k,v in data.items() if k not in ('rows','tides','series')})
    print([(r['id'],round(r['ref'],1),round(r['wet'],1)) for r in chosen])
if __name__=='__main__':pilot()


