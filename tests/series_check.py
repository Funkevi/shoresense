from coast import safe,digest
import csv,json,datetime as dt,statistics
import netCDF4
root='runs/4743822030c3/'
rows=list(csv.DictReader(safe(root+'shoreline_observations.csv').open()))
audit=json.loads(safe(root+'registration.json').read_text())
for path,m in audit['inputs'].items():assert digest(safe(path))==m['sha256']
assert len(set((r['line'],r['day']) for r in rows))==len(rows)==30
errors=[]
for a in audit['audit']:
    assert a['aligned'] and a['axis95']<.01 and len(a['patches'])==4
    day=a['day']
    prefix='data/raw/' if day=='20240723' else 'data/pairs/'+day
    levels=json.loads(safe(prefix+'gauge.json').read_text())['data']
    ts=dt.datetime.fromisoformat(a['tile'])
    prev=max((q for q in levels if dt.datetime.fromisoformat(q['t']+'+00:00')<=ts),key=lambda q:q['t'])
    assert prev['q']=='v' and prev['f']=='0,0,0,0' and float(prev['v'])==a['level']
    sample=[]
    with netCDF4.Dataset(str(safe(prefix+'survey.nc'))) as d:
        x,z,k=[d[n][:].tolist() for n in ['xFRF','elevation','profileNumber']]
        for r in rows:
            if r['day']!=day:continue
            points=sorted((xx,zz) for xx,zz,line in zip(x,z,k) if line==int(r['line']))
            hits=[(u*(b-a['level'])+v*(a['level']-c))/(b-c) for (u,c),(v,b) in zip(points,points[1:]) if c>=a['level']>b]
            assert len(hits)==1 and abs(hits[0]-float(r['field_m']))<1e-5
            if abs(float(r['lag_s']))>14400:
                assert not r['error_m']
                continue
            residual=float(r['raw_m'])-hits[0]
            assert abs(residual-float(r['error_m']))<1e-5
            sample.append(residual)
    print(day,len(sample),statistics.mean(sample),statistics.median(map(abs,sample)))
    errors.extend(sample)
assert len(errors)==25 and abs(statistics.mean(errors)-audit['stats']['bias'])<1e-5
def lum(h):
    vals=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return .05+sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v,w in zip(vals,[.2126,.7152,.0722]))
for fg,bg,limit in [('1458C8','FFFFFF',4.5),('90C5FF','102B50',4.5),('BA4800','FFFFFF',3),('FF973D','102B50',3),('09254A','FFF0E4',4.5),('FFFFFF','492308',4.5)]:
    ratio=max(lum(fg)/lum(bg),lum(bg)/lum(fg))
    print(fg,bg,round(ratio,2))
    assert ratio>=limit
