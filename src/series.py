from coast import safe,digest,utc,crossing
import numpy as np,netCDF4,rasterio,pyproj,json,datetime as dt,csv,uuid
dates=['20240312','20240723','20250829']
ids=[1337,1277,1217,1157,-91,1097,-46,1052,1,1006]

hashes={}
def read(day,key):
    old=day==dates[1] and key!='earth.json'
    name=('data/raw/' if old else 'data/pairs/'+day)+key
    p=safe(name)
    meta=json.loads(safe('sources.json').read_text())[key.split('.')[0]] if old else json.loads(safe(name+'.source').read_text())
    if digest(p)!=meta['sha256']:raise ValueError(name)
    hashes[name]=meta
    return json.loads(p.read_bytes()) if key.endswith('json') else p
def load(day,out):
    scene=read(day,'scene.json')
    if 'features' in scene:scene=scene['features'][0]
    earth=read(day,'earth.json')['features'][0]['properties']
    product=scene['properties']['s2:product_uri']
    assert product.rsplit('_',1)[0]==earth['s2:product_uri'].rsplit('_',1)[0] and '_T18SVF_' in product
    stamp=earth['datetime']
    ts=dt.datetime.fromisoformat(stamp).timestamp()
    gauge=read(day,'gauge.json')
    assert gauge['metadata']['id']=='8651370'
    gt,h=max((dt.datetime.fromisoformat(v['t']+'+00:00').timestamp(),float(v['v'])) for v in gauge['data'] if v['q']=='v' and v['f']=='0,0,0,0' and v['v'] and dt.datetime.fromisoformat(v['t']+'+00:00').timestamp()<=ts)
    assert 0<=ts-gt<=360
    with rasterio.open(read(day,'crop.tif')) as r:
        assert r.crs.to_epsg()==32618 and r.shape==(212,181)
        tr=r.transform
        g,n,s,red,b,alpha=r.read().astype(float)
        mask=np.isin(s,[4,5,6])&(alpha>0)&(g>0)&(n>0)&(abs(g+n-2000)>0.01)
        index=np.divide(g-n,g+n-2000,out=np.full_like(g,np.nan),where=mask)
        rgb=np.clip((np.stack([red,g,b])-1000)*.09,0,255).astype('uint8')
        with rasterio.open(out/(day+'.png'),'w',driver='PNG',width=r.width,height=r.height,count=3,dtype='uint8') as png:png.write(rgb)
    with netCDF4.Dataset(str(read(day,'survey.nc'))) as f:
        assert 'NAVD88' in str(f) and 'UTC' in f['time'].long_name
        x,y,z,t,k,lon,lat,E,N=[f[v][:].filled(np.nan) for v in ['xFRF','yFRF','elevation','time','profileNumber','lon','lat','easting','northing']]
    if np.median(E)<np.median(N):E,N=N,E
    a,c=pyproj.Transformer.from_crs(32119,32618,always_xy=True).transform(E,N)
    e,m=pyproj.Transformer.from_crs(4326,32618,always_xy=True).transform(lon,lat)
    err=np.percentile(np.hypot(a-e,c-m),95)
    print(day,h,'axis residual',err,'dates',utc(t.min()),utc(t.max()))
    assert err<3
    u,v=~tr*(e,m)
    return locals()
def process(out):
    data=[load(day,out) for day in dates]
    base=data[0]
    A=np.column_stack([base['x'],base['y'],np.ones_like(base['x'])])
    M=np.linalg.lstsq(A,np.column_stack([base['u'],base['v']]),rcond=None)[0]
    def track(xs,line):
        return np.column_stack([xs,np.full_like(xs,line),np.ones_like(xs)])@M
    def alignment(d):
        assert d['tr']==base['tr']
        matches=[]
        for yy in [175,500,825,1150]:
            col,row=np.round(track(np.array([-170]),yy)[0]).astype(int)
            def patch(q,i,j):return q['red'][row+j-10:row+j+11,col+i-10:col+i+11]
            ref=patch(base,0,0)
            score,i,j=max((float(np.corrcoef(ref.ravel(),patch(d,i,j).ravel())[0,1]),i,j) for i in range(-2,3) for j in range(-2,3))
            matches.append([score,i,j])
        print(d['day'],matches)
        good=[p[1:] for p in matches if p[0]>=.55]
        shift=np.median(good,axis=0) if good else np.zeros(2)
        return matches,shift,len(good)>=3 and max(np.linalg.norm(p-shift) for p in good)<=1
    rows=[]
    audit=[]
    for d in data:
        patches,shift,ok=alignment(d)
        audit.append(dict(day=d['day'],patches=patches,shift=shift.tolist(),aligned=bool(ok),axis95=d['err'],scene=d['scene']['id'],catalog=d['scene']['properties']['datetime'],tile=d['stamp'],gauge=utc(d['gt']),level=d['h']))
        for key in ids:
            X=np.arange(60.,201.)
            xy=track(X,key)+shift
            u,v=(xy-.5).T
            i,j=np.floor(u).astype(int),np.floor(v).astype(int)
            F=d['index']
            a,b=u-i,v-j
            vals=sum(F[j+q,i+p]*(a if p else 1-a)*(b if q else 1-b) for q in [0,1] for p in [0,1])
            raw,why=crossing(X,vals,0.) if ok and np.isfinite(vals).all() else (None,'mask' if ok else 'alignment')
            if raw!=None and vals[0]>=0:raw,why=None,'direction'
            ix=np.where(d['k']==key)[0]
            ix=ix[np.argsort(d['x'][ix])]
            x,z=d['x'][ix],d['z'][ix]
            field,reason=crossing(x,z,d['h'])
            lag=None
            if field!=None:
                idx=ix[np.argmin(abs(x-field))]
                lag=round(float(d['t'][idx]-d['ts']))
                if abs(lag)>14400 or abs(d['y'][idx]-key)>15:reason='time_or_track'
            error=raw-field if raw!=None and reason=='ok' else None
            rows.append(dict(day=d['day'],line=key,raw_m=raw,reason=why,field_m=field,field_quality=reason,lag_s=lag,error_m=error,start=xy[0].tolist(),end=xy[-1].tolist()))
        print('paired residuals',[round(r['error_m'],2) for r in rows[-10:] if r['error_m']!=None])
    
    for r in rows:
        a=next(x for x in audit if x['day']==r['day'])
        r.update(scene=a['scene'],tile_utc=a['tile'],gauge_utc=a['gauge'],water_m=a['level'],datum='NAVD88',station='8651370',indicator='NDWI zero',beach='Duck')
    for file,subset in [('shoreline_observations.csv',rows),('pair_exclusions.csv',[r for r in rows if r['error_m']==None])]:
        if not subset:continue
        with (out/file).open('w',newline='') as stream:
            w=csv.DictWriter(stream,[k for k in rows[0] if k not in ('start','end')],extrasaction='ignore')
            w.writeheader()
            w.writerows(subset)
    errors=np.array([r['error_m'] for r in rows if r['error_m']!=None])
    stats=dict(count=len(errors),bias=float(errors.mean()),median_absolute=float(np.median(abs(errors))),p90_absolute=float(np.percentile(abs(errors),90))) if len(errors) else None
    print(stats)
    (out/'registration.json').write_text(json.dumps(dict(audit=audit,inputs=hashes,stats=stats,code=digest(safe('src/series.py'))),indent=2,allow_nan=False))
    return rows
