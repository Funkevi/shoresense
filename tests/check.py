from coast import *
import numpy as np,netCDF4,csv
folder='runs/'+sys.argv[1]+'/'
m=json.loads(safe(folder+'manifest.json').read_text())
for name,h in m['outputs'].items():assert digest(safe(folder+name))==h
def denied(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('should be rejected')
for bad in ['../x','C:/test','//share','runs/file:stream','runs/CON','runs/./x']:denied(lambda:safe(bad))
d=json.loads(safe(folder+'evidence.json').read_text())
with netCDF4.Dataset(str(safe('data/raw/survey.nc'))) as f:
    x,z,k=[f[name][:] for name in ('xFRF','elevation','profileNumber')]
candidates=[r for r in d['rows'] if r['candidate']]
assert len(candidates)==10
delta=[]
for r in candidates:
    i=np.where(k==r['id'])[0]
    i=i[np.argsort(x[i])]
    assert crossing(x[i],z[i],0)[0]==r['ref']
    assert r['wet']<r['ref']
    kw=dict(datum='NAVD88',proxy='waterline',approved=True,normalized=False)
    def calc(**change):
        return correct(r['wet'],d['level'],r['slope'],**dict(kw,extent=(x[i].min(),x[i].max()))|change)
    delta.append(abs(calc()-r['ref']))
    for change in [dict(datum=None),dict(proxy=None),dict(approved=False),dict(normalized=True),dict(extent=(x[i].min(),r['wet']))]:
        denied(lambda:calc(**change))
assert any(r['id']==517 and r['ref']==None for r in d['rows'])
with safe(folder+'profiles.csv').open() as f:assert len(list(csv.DictReader(f)))==33
print('PASS G0 paths, CV01/04 correction guards and direction, CV02 missing, CV05 extent, CV06 hashes/CSV. Median absolute within-profile residual m',np.median(delta))
