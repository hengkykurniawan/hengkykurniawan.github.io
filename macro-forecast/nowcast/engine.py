"""Run python engine.py --offline to reproduce, or python engine.py to poll FRED."""
import csv, datetime as dt, json, sys, urllib.request, warnings
from pathlib import Path
import numpy as np
from sklearn.ensemble import RandomForestRegressor

IDS = 'NGDPRNSAXDCIDQ IDNLOLITOAASTSAM XTIMVA01IDM667S CCUSMA02IDM618N POILBREUSDM PPOILUSDM PCOALAUUSDM'.split()
FILE = Path('quarter.json')
TODAY = dt.date.today()
def quarter(i):
    return f'{2008+i//4} Q{i%4+1}'
def month(i):
    return f'{2008+i//12}-{i%12+1:02}'
def fetch(key):
    url='https://fred.stlouisfed.org/graph/fredgraph.csv?id='+key+'&cosd=2008-01-01'
    with urllib.request.urlopen(url,timeout=45) as response:
        rows=csv.reader(response.read().decode('utf-8-sig').splitlines())
        assert next(rows)[1]==key
        vals=[]
        for date,value in rows:
            if date<'2008-01-01': continue
            if date>TODAY.isoformat(): break
            assert date[:7]==month(len(vals)*(3 if key==IDS[0] else 1)), (key,date)
            v=float(value)
            assert np.isfinite(v) and v>0
            vals.append(v)
        return vals

def growth(a,lag):
    a=np.asarray(a)
    return 100*(a[lag:]/a[:-lag]-1)

def factor(z,cut,width):
    # Approximate single-factor state space, parameters estimated on completed blocks only.
    train=z[:cut]
    v=np.linalg.eigh(train.T@train)[1][:,-1]
    f=train@v
    f/=f.std()
    lam=train.T@f/len(f)
    phi=np.clip(f[1:]@f[:-1]/(f[:-1]@f[:-1]),-.98,.98)
    inv=1/np.maximum(np.var(train-np.outer(f,lam),axis=0),.1)
    m,p=0.,1.
    out=[]
    for row in z:
        m,p=m*phi,p*phi**2+1-phi**2
        ok=np.isfinite(row)
        p=1/(1/p+np.sum((lam**2*inv)[ok]))
        m=m+p*np.sum(((row-lam*m)*lam*inv)[ok])
        out.append(m)
    return np.array(out).reshape(-1,width).mean(1)

def regression(x,y,penalty):
    u=x-x.mean(0)
    # Isotropic Gaussian coefficient prior in standardised predictor units.
    b=np.linalg.solve(u.T@u+penalty*np.eye(x.shape[1]),u.T@(y-y.mean(0)))
    return lambda v: y.mean(0)+(v-x.mean(0))@b

MODELS = ['Monthly ensemble','Dynamic factor','U-MIDAS','Bayesian VAR','Random forest',
          'Random walk','Historical mean','Three-period moving average','AR(1)',
          'Simple exponential smoothing','Ridge VAR(1)','Baseline ensemble']
ANNUAL = [[6162847000,6452609800,6864133100,7287635300,7727083400,8156497800,8564866600,8982517100,9434613400,9912928100,10425851900,10949155400,10722999300,11120059700,11710223200,12301452600,12920532400,13580524700],[10.2266663272482,4.38641311792073,5.13420639015885,5.35604849112582,4.2795142691943,6.41249457900391,6.39492882396559,6.36312061196646,3.52580452815451,3.80879857691948,3.19834755924996,3.0305846094166,1.91983527270792,1.56007882983334,4.20946463714784,3.66938654859761,2.18151273615188,1.91333443295079],[9663.87430006588,10376.8337489805,9078.02653475751,8760.84724025974,9355.07934939457,10449.9623008031,11866.3438531276,13386.0590164063,13307.6182006399,13381.4794960474,14232.8800552105,14150.2846194868,14593.0902887571,14307.8167043102,14845.7115824393,15236.9901703369,15852.0650079992,16474.146407397]]

def baselines(a,panel,steps):
    # All rows are completed periods. First column is the selected target.
    mu,sd=panel.mean(0),panel.std(0)
    z=(panel-mu)/np.where(sd>0,sd,1)
    advance=regression(z[:-1],z[1:],2)
    v=z[-1]
    ar=regression(a[:-1,None],a[1:],0) if a[:-1].std()>0 else lambda _: a.mean()
    level=a[0]
    for x in a[1:]: level=.6*level+.4*x
    history=list(a)
    out=[]
    r=a[-1]
    for _ in range(steps):
        history.append(np.mean(history[-3:]))
        r=ar(np.array([r]))
        v=advance(v)
        vals=[a[-1],a.mean(),history[-1],r,level,mu[0]+sd[0]*v[0]]
        out.append([*vals,np.mean(vals)])
    return out

def estimate(y,monthly,t,mask,steps=5,width=3,panel=None):
    # t counts observed quarterly growth rates. Never use later GDP or monthly rows.
    a=y[:t]
    block=np.full((width*t+width,len(monthly)),np.nan)
    for j,col in enumerate(monthly):
        n=min(len(col),len(block),width*t+mask[j])
        block[:n,j]=col[:n]
    cut=min(width*t, min(np.isfinite(block).sum(0)))
    if cut<width*t-9: raise ValueError('Monthly panel too stale')
    z=(block-block[:cut].mean(0))/block[:cut].std(0)
    f=factor(z,cut,width)
    # Carry last available transformed value forward in the non-factor models.
    for j in range(z.shape[1]):
        k=np.isfinite(z[:,j]).sum()
        z[k:,j]=z[k-1,j]
    mid=z.reshape(t+1,-1)
    q=z.reshape(t+1,width,-1).mean(1)
    g=(a-a.mean())/a.std()
    # Joint state at i consists of GDP at i-1 and early indicators for i.
    state=np.column_stack([g,q[1:]])
    advance=regression(state[:-1],state[1:],8)
    v=state[-1]
    if panel is None:
        panel=np.column_stack([a,q[:-1]])
    basic=baselines(a,panel[:t],steps)
    result=[]
    for h in range(steps):
        v=advance(v)
        target=g[1+h:]
        X=np.column_stack([g,mid[1:]])
        D=np.column_stack([g,f[1:]])
        fit=lambda x,p:regression(x[:len(target)],target,p)(x[-1])
        forest=RandomForestRegressor(n_estimators=80,min_samples_leaf=4,max_features=.65,random_state=42)
        rf=forest.fit(X[:len(target)],target).predict(X[-1:])[0]
        forecasts=a.mean()+a.std()*np.array([fit(D,4),fit(X,24),v[0],rf])
        result.append([forecasts.mean(),*forecasts,*basic[h]])
    return np.asarray(result)

def annual(cols):
    targets=[growth(ANNUAL[0],1),np.array(ANNUAL[1][1:]),np.array(ANNUAL[2][1:])]
    t=len(targets[0])
    mask=np.minimum(12,np.array(list(map(len,cols)))-12*t)
    reports=[]
    for j,y in enumerate(targets):
        panel=np.column_stack([y]+[v for k,v in enumerate(targets) if j!=k])
        run=lambda n,h:estimate(y,cols,n,mask,h,12,panel)
        reports.append(dict(paths=run(t,3).T.tolist(),tests=[run(i,1)[0].tolist() for i in range(9,t)]))
    return reports

def calculate(data):
    y=growth(data[IDS[0]],4)
    cols=[growth(data[k],12) for k in IDS[1:]]
    t=len(y)
    mask=np.minimum(3,np.array(list(map(len,cols)))-3*t)
    pred=estimate(y,cols,t,mask)
    tests=[]
    for i in range(36,t):
        tests.append(estimate(y,cols,i,mask,min(5,t-i)))
    stats=[]
    for h in range(5):
        e=np.array([p[h]-y[i+36+h] for i,p in enumerate(tests) if len(p)>h])
        radii=np.quantile(abs(e),.8,axis=0,method='higher')
        radius=radii[0]
        stats.append(dict(period=quarter(t+4+h),values=pred[h].tolist(),radii=radii.tolist(),n=len(e),
                          rmse=np.sqrt((e**2).mean(0)).tolist(),mae=abs(e).mean(0).tolist(),
                          low=pred[h,0]-radius,high=pred[h,0]+radius))
    # Sequentially restore this quarter's monthly observations, fixed historical panel.
    shown=np.minimum(0,mask)
    base=prior=estimate(y,cols,t,shown,1)[0,0]
    changes=[]
    for j in range(len(cols)):
        shown[j]=mask[j]
        current=estimate(y,cols,t,shown,1)[0,0]
        changes.append(current-prior)
        prior=current
    assert abs(base+sum(changes)-pred[0,0])<1e-8
    return dict(models=MODELS,annual=annual(cols),observed=[dict(period=quarter(i+4),value=v) for i,v in enumerate(y)],
                through=[month(len(c)+11) for c in cols],months=mask.tolist(),base=base,
                contributions=changes,forecasts=stats,
                tests=[[quarter(i+40),y[i+36],*p[0]] for i,p in enumerate(tests)])

def main():
    old=json.loads(FILE.read_text()) if FILE.exists() else {}
    data=old.get('data') or json.loads(Path('seed.json').read_text())
    failed=[]
    if '--offline' not in sys.argv and '--seed' not in sys.argv:
        data=data.copy()
        for key in IDS:
            try:
                vals=fetch(key)
                prev=data[key]
                if len(vals)<len(prev) or abs(vals[len(prev)-1]/prev[-1]-1)>.25:
                    raise ValueError('Coverage or scale changed')
                data[key]=vals
            except Exception as exc:
                warnings.warn(f'{key}: {exc}')
                failed.append(key)
        if len(failed)==len(IDS): raise RuntimeError('No source was reachable')
    report=calculate(data)
    if '--offline' in sys.argv:
        for a,b in zip(report['annual'],old['annual']):
            for field in ('paths','tests'): assert np.allclose(a[field],b[field])
        for k in ('forecasts','contributions','tests'):
            assert json.dumps(old[k])==json.dumps(report[k]) or np.allclose(
                np.array([a['values'] for a in old[k]] if k=='forecasts' else [a[1:] for a in old[k]] if k=='tests' else old[k]),
                np.array([a['values'] for a in report[k]] if k=='forecasts' else [a[1:] for a in report[k]] if k=='tests' else report[k]),atol=1e-6)
        print('Reproduced')
        return
    history=old.get('history',[])
    row=[TODAY.isoformat(),report['forecasts'][0]['period'],report['forecasts'][0]['values'][0]]
    if not history or row[1:]!=history[-1][1:]: history.append(row)
    report.update(data=data,asof=TODAY.isoformat(),history=history,failed=failed)
    FILE.write_text(json.dumps(report,allow_nan=False,separators=(',',':'))+'\n')
    print(row,failed)
if __name__=='__main__': main()
