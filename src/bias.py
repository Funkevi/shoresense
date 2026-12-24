from coast import safe,digest,crossing,utc
import netCDF4,numpy as np,json,csv,statistics,uuid,datetime as dt
from collections import defaultdict
DAYS=('20240312','20240723','20250829')
def permit(day):
    if day not in DAYS:raise ValueError('Outside development split')
def audit():
    root='runs/4743822030c3/'
    inputs={}
    def source(name):
        p=safe(name)
        inputs[name]=digest(p)
        return p
    p=source(root+'shoreline_observations.csv')
    assert digest(p)==json.loads(source(root+'manifest.json').read_text())['outputs'][p.name]
    with p.open() as f:rows=list(csv.DictReader(f))
    for r in rows:permit(r['day'])
    results=[]
    for day in DAYS:
        prefix='data/raw/' if day=='20240723' else 'data/pairs/'+day
        obs=[r for r in rows if r['day']==day and r['error_m']]
        ts=dt.datetime.fromisoformat(obs[0]['tile_utc']).timestamp()
        wave=json.loads(source('data/raw/44056-'+day[:4]+'.json').read_text())
        waves=[]
        for record in wave['observations']:
            permit(''.join(record[:3]))
            if ''.join(record[:3])!=day:continue
            t=dt.datetime(*map(int,record[:5]),tzinfo=dt.timezone.utc).timestamp()
            height=float(record[wave['fields'].index('WVHT')])
            if 0<=ts-t<=3600 and 0<=height<99:waves.append((t,height))
        wt,wh=max(waves,default=(None,None))
        g=json.loads(source(prefix+'gauge.json').read_text())
        assert g['metadata']['id']=='8651370'
        levels=[(dt.datetime.fromisoformat(v['t']+'+00:00').timestamp(),float(v['v'])) for v in g['data'] if v['q']=='v' and v['f']=='0,0,0,0' and v['v']]
        t0,h0=max(v for v in levels if v[0]<=ts)
        t1,h1=min(v for v in levels if v[0]>ts)
        assert t1-t0==360
        h=h0+(ts-t0)/360*(h1-h0) # retrospective sensitivity only
        with netCDF4.Dataset(str(source(prefix+'survey.nc'))) as f:
            x,z,k=[f[name][:].filled(np.nan) for name in ('xFRF','elevation','profileNumber')]
        for r in obs:
            assert float(r['water_m'])==h0 and r['datum']=='NAVD88'
            ix=np.where(k==int(r['line']))[0]
            ix=ix[np.argsort(x[ix])]
            X,Z=x[ix],z[ix]
            raw=float(r['raw_m'])
            assert X.min()<=raw<=X.max()
            gap=float(np.interp(raw,X,Z))-h0
            alt,why=crossing(X,Z,h)
            results.append(dict(day=day,line=r['line'],error_m=float(r['error_m']),survey_lag_s=int(r['lag_s']),height_above_gauge_m=gap,interpolated_level_delta_m=h-h0,retrospective_error_m=None if alt is None else raw-alt,quality=why,wave_utc=utc(wt) if wt else None,wave_m=wh))
    assert len(results)==25
    for day in DAYS:
        group=[v for v in results if v['day']==day]
        print(day,group[0]['wave_utc'],group[0]['wave_m'],*[round(statistics.mean(v[key] for v in group),4) for key in ('error_m','height_above_gauge_m','interpolated_level_delta_m','retrospective_error_m')])
    print('all',sum(r['retrospective_error_m']<0 for r in results),min(r['height_above_gauge_m'] for r in results),max(r['height_above_gauge_m'] for r in results))
    for group in [[r for r in results if abs(r['survey_lag_s'])<=3600],[r for r in results if r['survey_lag_s']<=0],[r for r in results if r['survey_lag_s']>0]]:
        if group:print(len(group),statistics.mean(r['error_m'] for r in group))
    run='bias-'+uuid.uuid4().hex[:10]
    tmp=safe('runs/'+run+'.partial')
    tmp.mkdir()
    with (tmp/'diagnostics.csv').open('x',newline='') as f:
        w=csv.DictWriter(f,results[0].keys());w.writeheader();w.writerows(results)
    (tmp/'manifest.json').write_text(json.dumps(dict(version=1,stage='retrospective only',days=DAYS,inputs=inputs,code=digest(safe('src/bias.py')),output=digest(tmp/'diagnostics.csv')),indent=2))
    tmp.rename(safe('runs/'+run))
    print(run)
if __name__=='__main__':audit()
