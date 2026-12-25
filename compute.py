"""Descriptive statistics from immutable out-of-fold predictions."""
from common import *
def read_results():
    with open('results/predictions.csv') as f:
        fields=next(csv.reader(f))
    return dict(zip(fields,np.loadtxt('results/predictions.csv',delimiter=',',skiprows=1).T))
def metric(t,p):
    r=p-t;ss=((t-t.mean())**2).sum()
    return dict(mae=np.abs(r).mean(),rmse=np.sqrt((r*r).mean()),bias=r.mean(),
                r2=1-(r*r).sum()/ss if np.ptp(t)>0 else None)
def validate_design(D,g,f,y):
    # Check exported folds, null and matched design before computing statistics.
    assert np.array_equal(D['perm'],np.random.default_rng(4107).permutation(y))
    for seed in SEEDS:
        for d,a in splits(g,f,seed).items():
            assert np.array_equal(a,D[f'{d}_{seed}_fold'])
    with open('results/folds.csv') as h:
        log={(int(r['fold']),int(r['block']),r['stage']):r for r in csv.DictReader(h) if r['stage'] in ['mixed','excluded']}
    rgen=np.random.default_rng(831)
    fam=f[g];fold=D['G_173_fold']
    seen=np.zeros(len(g),int)
    for j in range(5):
        pool=np.where(fold!=j)[0]
        for b in np.unique(fam[fold==j]):
            test=np.where((fold==j)&(fam==b))[0]
            seen[test]+=1
            cut=pool[fam[pool]!=b]
            mix=np.sort(rgen.choice(pool,size=cut.size,replace=False))
            for d,ids in [('mixed',mix),('excluded',cut)]:
                entry=log.pop((j,b,d))
                assert hashlib.sha256(ids.astype('<i8').tobytes()).hexdigest()==entry['selection_sha256']
                assert len(np.unique(ids))==int(entry['n_train'])==len(cut)
                assert len(test)==int(entry['n_test'])
                assert (fam[ids]==b).sum()==int(entry['same_family_train'])
                assert not np.intersect1d(g[ids],g[test]).size
    assert np.all(seen==1) and not log

def summarize():
    el,keys,x,g,n,f,y,names,idx,bad=data()
    D=read_results()
    validate_design(D,g,f,y)
    assert np.array_equal(D['y'],y) and np.array_equal(D['group'],g)
    fam=f[g]; blocks=[-1,*np.unique(f)]
    by=lambda b:np.ones(len(g),bool) if b==-1 else fam==b
    first=np.unique(g,return_index=True)[1]
    hi=np.full(len(n),-np.inf);lo=np.full(len(n),np.inf)
    np.maximum.at(hi,g,y);np.minimum.at(lo,g,y)
    repeat=n>1
    info=dict(rows=len(g),keys=len(n),excluded=bad,extra=len(g)-len(n),repeated=repeat.sum(),
        repeated_rows=n[repeat].sum(),max_repeat=n.max(),different=(hi>lo).sum(),
        extra_pair=len(y)-len(np.unique(np.column_stack([g,y]),axis=0)),
        repeat_ranges=np.quantile((hi-lo)[repeat],[.5,.9,1]),y_range=[y.min(),y.max()])
    near=[];bins=[];subset=[];metrics=[];controls=[];contrast=[];stability=[]
    for s in SEEDS:
        for d in 'AGF':
            def field(k):return D[f'{d}_{s}_{k}']
            tv=field('tv')
            for b in blocks:
                m=by(b)
                near.append(dict(seed=s,design=d,block=b,n=m.sum(),keys=len(np.unique(g[m])),
                     same=int(field('same')[m].sum()),pair=int(field('pair')[m].sum()),
                     median=np.median(tv[m]),upto01=(tv[m]<=.01+1e-12).mean(),upto05=(tv[m]<=.05+1e-12).mean()))
                if s==173:
                    band=np.select([field('same')>0,tv<=.01+1e-12,tv<=.05+1e-12],[0,1,2],default=3)
                    for j in range(4):
                        take=m&(band==j)
                        bins.append(dict(design=d,block=b,band=j,n=take.sum(),mae=np.abs(field('ET')[take]-y[take]).mean() if take.any() else None))
                    if d=='A':
                        for same in [1,0]:
                            take=m&(field('same')==same)
                            if take.any():
                                subset.append(dict(block=b,same=same,n=take.sum(),**{z:np.abs(D[z+'_173_ET'][take]-y[take]).mean() for z in 'AGF'}))
            if s==173:
                for name,b,k in control_keys(el,keys):
                    mask=g==k if k is not None else np.zeros(len(g),bool)
                    md=lambda z:np.median(z[mask]) if mask.any() else None
                    controls.append(dict(control=name,block=b,group=k,n=mask.sum(),design=d,observed=md(y),predicted=md(field('ET')),distance=md(tv),same=int(field('same')[mask].sum())))
    # Column specifications contain (design, model, seed, target, prediction, one per key).
    specs=[(d,m,s,D['perm'] if m=='Null' else y,D[f'{d}_{s}_{m}'],False)
           for s in SEEDS for d in 'AGF' for m in (['ET','Median','NN','Null'] if s==173 else ['ET','Median','NN'])]
    specs.extend([(d,'Collapsed',173,D['ym'],D['collapsed_'+d],True) for d in 'GF'])
    specs.extend([(d,'ET',173,y,D[d],False) for d in ['mixed','excluded']])
    # Joint resampling for every comparison; column 0 = row count, 1 = key count.
    mat=np.column_stack([n,np.ones(len(n))]+[np.abs((p-t)[first]) if single else np.bincount(g,weights=np.abs(p-t)) for d,m,s,t,p,single in specs])
    rng=np.random.default_rng(6021)
    sums={-1:np.zeros((1000,mat.shape[1]))}
    for b in blocks[1:]:
        vals=mat[f==b];k=len(vals)
        boot=np.empty_like(sums[-1])
        for a in range(0,1000,25):
            draws=rng.integers(k,size=(25,k))
            weights=np.vstack([np.bincount(i,minlength=k) for i in draws])
            boot[a:a+25]=weights@vals
        sums[b]=boot;sums[-1]+=boot
    samples={}; pts={}
    def interval(v):
        l,h=np.quantile(v,[.025,.975]);return dict(low=l,high=h)
    for b in blocks:
        for i,(d,m,s,t,p,single) in enumerate(specs):
            mask=by(b)
            ids=first[mask[first]] if single else np.flatnonzero(mask)
            draws=sums[b][:,2+i]/sums[b][:,int(single)]
            vals=metric(t[ids],p[ids])
            metrics.append(dict(design=d,model=m,seed=s,block=b,n=len(ids),**vals,**interval(draws)))
            if s==173:
                samples[b,d,m]=draws;pts[b,d,m]=vals['mae']
        for d in 'AGF':
            v=[a['mae'] for a in metrics if a['design']==d and a['model']=='ET' and a['block']==b]
            stability.append(dict(design=d,block=b,minimum=min(v),maximum=max(v)))
    for b in blocks:
        for d1,d0,m in [('G','A','ET'),('F','G','ET'),('excluded','mixed','ET'),('F','G','Collapsed')]:
            diff=samples[b,d1,m]-samples[b,d0,m]
            contrast.append(dict(block=b,model=m,diff=d1+'-'+d0,estimate=pts[b,d1,m]-pts[b,d0,m],**interval(diff)))
    macro=[]
    for d,m,s,*_ in specs:
        if s!=173:continue
        macro.append(dict(design=d,model=m,mae=np.mean([pts[b,d,m] for b in blocks[1:]]),
                        **interval(np.mean([samples[b,d,m] for b in blocks[1:]],axis=0))))
    out=dict(info=info,near=near,bins=bins,subset=subset,metrics=metrics,controls=controls,contrast=contrast,stability=stability,macro=macro)
    for k,rows in out.items():
        if k!='info':table(k,rows)
    dump('results/summary.json',out)
    return out,D,names
if __name__=='__main__':summarize()
