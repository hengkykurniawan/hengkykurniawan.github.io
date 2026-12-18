"""Independent consistency and information-set checks. Run from this directory."""
from engine import *
d=json.loads(FILE.read_text())
a=d['data']
y=growth(a[IDS[0]],4)
cols=[growth(a[k],12) for k in IDS[1:]]
mask=np.array(d['months'])
for t in [36,53,len(y)]:
    baseline=estimate(y,cols,t,mask)
    modified=y.copy()
    modified[t:]+=200
    altered=[v.copy() for v in cols]
    for v,n in zip(altered,mask):
        v[3*t+n:]+=200
    assert np.allclose(baseline,estimate(modified,altered,t,mask))
    assert np.allclose(baseline[:,0],baseline[:,1:5].mean(axis=1))
p=d['forecasts'][0]
errors=np.array([np.array(row[2:])-row[1] for row in d['tests']])
assert np.allclose(p['rmse'],np.sqrt(np.mean(errors**2,axis=0)))
assert np.allclose(p['mae'],np.mean(abs(errors),axis=0))
assert np.isclose(d['base']+sum(d['contributions']),p['values'][0])
assert all(r['low']<=r['values'][0]<=r['high'] for r in d['forecasts'])
print('Passed future-value perturbation, forecast aggregation, attribution and metric checks')
assert len(d['models'])==len(set(d['models']))==12
for p in d['forecasts']:
    assert len(p['radii'])==len(p['values'])==12
    assert np.isclose(p['values'][11],np.mean(p['values'][5:11]))
for report in d['annual']:
    for paths in (np.array(report['paths']),np.array(report['tests']).T):
        assert len(paths)==12 and np.isfinite(paths).all()
        assert np.allclose(paths[0],paths[1:5].mean(axis=0))
        assert np.allclose(paths[11],paths[5:11].mean(axis=0))
assert np.isclose(d['forecasts'][0]['values'][7],np.mean(y[-3:]))
assert np.isclose(d['annual'][0]['paths'][7][0],np.mean(growth(ANNUAL[0],1)[-3:]))
print('Passed shared model and period length checks')
