from bias import permit,DAYS
from coast import safe,digest
import csv,json,statistics,datetime as dt
base='runs/bias-ab82dd376c/'
m=json.loads(safe(base+'manifest.json').read_text())
assert tuple(m['days'])==DAYS
for path,h in m['inputs'].items():assert digest(safe(path))==h
p=safe(base+'diagnostics.csv')
assert digest(p)==m['output']
with p.open() as f:rows=list(csv.DictReader(f))
assert len({(r['line'],r['day']) for r in rows})==len(rows)==25
try:permit(None)
except ValueError:pass
else:raise AssertionError('unknown split accepted')
with safe('runs/4743822030c3/shoreline_observations.csv').open() as f:
    eligible={(r['day'],r['line']):r for r in csv.DictReader(f) if r['error_m']}
assert set(eligible)=={(r['day'],r['line']) for r in rows}
for r in rows:
    permit(r['day'])
    old=eligible[r['day'],r['line']]
    assert r['error_m']==old['error_m']
    assert float(r['height_above_gauge_m'])>0 and float(r['retrospective_error_m'])<0
    assert 0<=(dt.datetime.fromisoformat(old['tile_utc'])-dt.datetime.fromisoformat(r['wave_utc'])).total_seconds()<=3600
    assert float(r['wave_m'])<99 and r['quality']=='ok'
print('PASS 25 comparisons, source hashes, eligibility, wave age and residual direction')
print('retrospective mean',statistics.mean(float(r['retrospective_error_m']) for r in rows))
