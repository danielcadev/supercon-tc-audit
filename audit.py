"""Generate predictions without looking at test labels during model fitting."""
from common import *
import sys,platform,importlib.metadata as md
from sklearn.ensemble import ExtraTreesRegressor
from threadpoolctl import threadpool_info
from scipy.spatial.distance import cdist
el,keys,x,g,n,f,y,names,idx,bad=data()
N=len(y); M=len(keys); family_row=f[g]
params=dict(n_estimators=48,min_samples_leaf=2,max_features=1.0,n_jobs=1)
def environment():
    info=threadpool_info()
    assert all(i['num_threads']<=2 for i in info)
    return dict(python=sys.version,platform=platform.platform(),packages={p:md.version(p) for p in ['numpy','scikit-learn','scipy','joblib','threadpoolctl']},
                environment={k:os.environ[k] for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS']},
                pools=info,params=ExtraTreesRegressor(random_state=173,**params).get_params(),seeds=SEEDS)
dump('logs/environment.json',environment())
def tree(train,test,target,seed,groups=g):
    reg=ExtraTreesRegressor(random_state=seed,**params)
    reg.fit(x[groups[train]],target[train])
    return reg.predict(x[groups[test]])
def medians(groups,target):
    order=np.argsort(groups,kind='stable')
    ids,start,count=np.unique(groups[order],return_index=True,return_counts=True)
    result=np.full(M,np.nan);result[ids]=target[order[start]]
    for i,s,k in zip(ids[count>1],start[count>1],count[count>1]):
        result[i]=np.median(target[order[s:s+k]])
    return result
# All distances are deterministic pairwise features. Only candidates present
# in each training set may become neighbours. Tile to bound working memory.
def neighbours(designs):
    out={d:np.full(N,-1) for d in designs}
    pending=[]
    for d,folds in designs.items():
        for j in np.unique(folds):
            test=folds==j
            allowed=np.bincount(g[~test],minlength=M)>0
            hit=test&allowed[g]
            out[d][hit]=g[hit]
            ids=np.flatnonzero(test&~allowed[g])
            pending.append((d,ids,allowed))
    for start in range(0,M,128):
        stop=min(M,start+128)
        tile=x[start:stop]
        overlap=np.zeros((len(tile),M))
        for a in np.flatnonzero(tile.any(0)):
            ii=np.flatnonzero(tile[:,a])
            overlap[ii]+=np.minimum(tile[ii,a,None],x[:,a])
        dist=(1-overlap).round(12)
        for d,ids,allowed in pending:
            sub=ids[(g[ids]>=start)&(g[ids]<stop)]
            if not len(sub):continue
            uu,inv=np.unique(g[sub],return_inverse=True)
            mat=dist[uu-start];mat[:,~allowed]=np.inf
            out[d][sub]=mat.argmin(1)[inv]
    for d,a in out.items():
        assert np.all(a>=0)
        for j in np.unique(designs[d]):
            test=designs[d]==j
            assert np.isin(a[test],g[~test]).all()
            # Independent spot check via direct half-L1.
            sample=np.flatnonzero(test)[::191]
            cand=np.unique(g[~test])
            brute=cdist(x[g[sample]],x[cand],metric='cityblock')/2
            assert np.allclose(brute.min(1),np.abs(x[g[sample]]-x[a[sample]]).sum(1)/2,atol=1e-12,rtol=0)
    return out
allfold={(s,d):v for s in SEEDS for d,v in splits(g,f,s).items() if d!='F' or s==SEEDS[0]}
print('Finding neighbours',flush=True)
near=neighbours(allfold)
perm=np.random.default_rng(4107).permutation(y)
pairs=np.unique(np.column_stack((g,y)),axis=0,return_inverse=True)[1]
results={'id':idx,'group':g,'family':family_row,'y':y,'perm':perm}
foldlog=[]
def log(stage,seed,fold,train,test,block=-1,draw=None):
    foldlog.append(dict(stage=stage,seed=seed,fold=fold,block=block,n_train=len(train),n_test=len(test),
                        train_keys=len(np.unique(g[train])),test_keys=len(np.unique(g[test])),
                        same_family_train=int((family_row[train]==block).sum()) if block>=0 else '',
                        selection_sha256=hashlib.sha256(np.array(train,dtype='<i8').tobytes()).hexdigest()))
for s in SEEDS:
    for d in 'AGF':
        print('Fitting',s,d,flush=True)
        lookup=(s if d!='F' else SEEDS[0],d)
        folds=allfold[lookup]; a=near[lookup]
        fields={'fold':folds,'nn_key':a,'tv':np.abs(x[g]-x[a]).sum(1)/2,'same':(g==a).astype(int),'pair':np.zeros(N,int)}
        for k in ['ET','NN','Median']+(['Null'] if s==SEEDS[0] else []):fields[k]=np.full(N,np.nan)
        for j in np.unique(folds):
            tr=np.flatnonzero(folds!=j);te=np.flatnonzero(folds==j)
            log(d,s,j,tr,te)
            if d!='A':assert not np.intersect1d(g[tr],g[te]).size
            if d=='F':assert not np.intersect1d(family_row[tr],family_row[te]).size
            fields['pair'][te]=np.isin(pairs[te],pairs[tr])
            assert np.array_equal(fields['same'][te],np.isin(g[te],g[tr]))
            fields['Median'][te]=np.median(y[tr])
            fields['NN'][te]=medians(g[tr],y[tr])[a[te]]
            fields['ET'][te]=tree(tr,te,y,s)
            if s==SEEDS[0]:fields['Null'][te]=tree(tr,te,perm,s)
        for k,v in fields.items():
            assert np.isfinite(v).all()
            results[f'{d}_{s}_{k}']=v
    np.savez('.tmp/runs.npz',**results)
print('One target per key',flush=True)
ym=medians(g,y)
unit=np.arange(M)
for d in 'GF':
    fold=splits(unit,f,SEEDS[0])[d]
    assert (fold[g]==allfold[SEEDS[0],d]).all()
    pred=np.full(M,np.nan)
    for j in np.unique(fold):
        tr=np.flatnonzero(fold!=j);te=np.flatnonzero(fold==j)
        pred[te]=tree(tr,te,ym,SEEDS[0],unit)
    results['collapsed_'+d]=pred[g]
results['ym']=ym[g]
print('Matching training sizes',flush=True)
rng=np.random.default_rng(831)
fold=allfold[SEEDS[0],'G']
for k in ('mixed','excluded'):results[k]=np.full(N,np.nan)
for j in np.unique(fold):
    print('Matched fold',j,flush=True)
    pool=np.flatnonzero(fold!=j)
    for b in np.unique(family_row[fold==j]):
        te=np.flatnonzero((fold==j)&(family_row==b))
        hard=pool[family_row[pool]!=b]
        mixed=np.sort(rng.choice(pool,len(hard),replace=False))
        for k,tr in [('mixed',mixed),('excluded',hard)]:
            log(k,SEEDS[0],j,tr,te,b)
            results[k][te]=tree(tr,te,y,SEEDS[0])
for v in results.values():assert np.isfinite(v).all()
table('folds',foldlog)
table('predictions',[dict(zip(results,line)) for line in zip(*results.values())])
table('keys',[dict(group=i,family=f[i],n=n[i],fractions=' '.join(f'{a}={b:.8f}' for a,b in zip(el,row) if b>0)) for i,row in enumerate(keys)])
dump('logs/environment.json',environment())
print('Predictions complete',flush=True)
