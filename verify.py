#!/usr/bin/env python3
"""Independent checks of the release and out-of-fold predictions. Standard library only."""
import hashlib,csv,json,io,math,statistics,zipfile,sys,struct,os
from collections import defaultdict,Counter
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
if not __debug__:sys.exit('Run without -O')
def digest(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def manifest():
    paths=[p for p in Path('.').iterdir() if p.is_file() and p.name!='MANIFEST.sha256']
    for folder in ['web','input','results','evidence','.wheels']:
        paths.extend(p for p in Path(folder).rglob('*') if p.is_file())
    return ''.join(digest(p)+'  '+str(p)+'\n' for p in sorted(paths))
def checkhash():
    assert digest('PROTOCOL.md')==Path('PROTOCOL.sha256').read_text().split()[0]=='46c30404536ee7fb2e0f1f55934d6ef0836f4bc939ac14410fbb6f55fbdb6953'
    for path,spec in json.loads(Path('sources.json').read_text()).items():
        assert digest(path)==spec['sha'],path
    if sys.argv[1:]==['--seal']:
        Path('MANIFEST.sha256').write_text(manifest())
    elif sys.argv[1:]:
        raise SystemExit('Usage: python3 verify.py [--seal]')
    lines=Path('MANIFEST.sha256').read_text().splitlines()
    for line in lines:
        h,p=line.split('  ',1)
        assert digest(p)==h,p
    print('SHA-256 OK:',len(lines),'files')
def read(name):
    with open('results/'+name+'.csv',newline='') as f:return list(csv.DictReader(f))
def close(a,b):
    assert math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=1e-10),(a,b)
def verify():
    checkhash()
    rows=read('predictions'); keys=read('keys'); folds=read('folds')
    n=len(rows)
    assert n==21263 and len(keys)==15164
    y=[float(r['y']) for r in rows];g=[int(r['group']) for r in rows]
    fam=[int(r['family']) for r in rows]
    assert sorted(y)==sorted(float(r['perm']) for r in rows)
    assert all(math.isfinite(float(v)) for row in rows for v in row.values())
    keymap=[dict(s.split('=') for s in r['fractions'].split()) for r in keys]
    with zipfile.ZipFile('input/uci464.zip') as z:
        src=csv.reader(io.TextIOWrapper(z.open('unique_m.csv')))
        el=next(src)[:-2]
        for i,r in zip(range(n),src,strict=True):
            assert int(rows[i]['id'])==i+1 and float(r[-2])==y[i]
            v=list(map(float,r[:-2]));total=math.fsum(v)
            assert int(keys[g[i]]['family'])==fam[i]
            for a,b in zip(el,v):
                assert abs(float(keymap[g[i]].get(a,0))-b/total)<=5.00001e-9
    assert all(len({fam[i] for i in ix})==1 for ix in group_indices(g).values())
    for s in [173,947,2027]:
        for d in 'AGF':
            prefix=d+'_'+str(s)+'_'
            fold=[int(r[prefix+'fold']) for r in rows]
            assert set(fold)==set(range(8 if d=='F' else 5))
            if d=='F':assert fold==fam
            for j,test in group_indices(fold).items():
                train=[i for i in range(n) if fold[i]!=j]
                vals=defaultdict(list)
                for i in train:vals[g[i]].append(y[i])
                med=statistics.median(y[i] for i in train)
                if d!='A':assert all(g[i] not in vals for i in test)
                for i in test:
                    r=rows[i];a=int(r[prefix+'nn_key'])
                    assert a in vals
                    close(r[prefix+'NN'],statistics.median(vals[a]))
                    close(r[prefix+'Median'],med)
                    assert int(r[prefix+'same'])==(g[i] in vals)
                    assert int(r[prefix+'pair'])==(y[i] in vals.get(g[i],()))
                    v,w=keymap[a],keymap[g[i]]
                    sv=sum(map(float,v.values()));sw=sum(map(float,w.values()))
                    tv=.5*sum(abs(float(v.get(k,0))/sv-float(w.get(k,0))/sw) for k in v.keys()|w.keys())
                    close(tv,r[prefix+'tv'])
                info=next(q for q in folds if q['stage']==d and int(q['fold'])==j and int(q['seed'])==s)
                assert train_hash(train)==info['selection_sha256']
    grouped=group_indices(g)
    unit=[ix[0] for ix in grouped.values()]
    for ix in grouped.values():
        m=statistics.median(y[i] for i in ix)
        for i in ix:close(m,rows[i]['ym'])
        for col in ['collapsed_G','collapsed_F','G_173_ET','F_173_ET','mixed','excluded']:
            assert len({rows[i][col] for i in ix})==1
    for q in folds:
        if q['stage']!='excluded':continue
        mix=next(z for z in folds if z['stage']=='mixed' and z['fold']==q['fold'] and z['block']==q['block'])
        assert q['n_train']==mix['n_train'] and q['n_test']==mix['n_test'] and int(q['same_family_train'])==0
        tr=[i for i,r in enumerate(rows) if r['G_173_fold']!=q['fold'] and r['family']!=q['block']]
        assert train_hash(tr)==q['selection_sha256']
    metrics=read('metrics');lookup={}
    for q in metrics:
        d,m,s,b=q['design'],q['model'],q['seed'],int(q['block'])
        col=d if d in ('mixed','excluded') else ('collapsed_'+d if m=='Collapsed' else '_'.join([d,s,m]))
        target={'Null':'perm','Collapsed':'ym'}.get(m,'y')
        ids=[i for i in (unit if m=='Collapsed' else range(n)) if b==-1 or fam[i]==b]
        assert len(ids)==int(q['n'])
        ref=[float(rows[i][target]) for i in ids]
        err=[float(rows[i][col])-v for i,v in zip(ids,ref)]
        mae=statistics.fmean(map(abs,err));lookup[d,m,s,b]=mae
        close(mae,q['mae']);close(statistics.fmean(err),q['bias'])
        ss=math.fsum(a*a for a in err)
        close(math.sqrt(ss/len(ids)),q['rmse'])
        mu=statistics.fmean(ref)
        denom=math.fsum((x-mu)**2 for x in ref)
        if denom:close(1-ss/denom,q['r2'])
        assert float(q['low'])<=float(q['high'])
    for q in read('contrast'):
        d1,d0=q['diff'].split('-');b=int(q['block'])
        close(lookup[d1,q['model'],'173',b]-lookup[d0,q['model'],'173',b],q['estimate'])
    print('OOF OK:',n,'rows,',len(metrics),'metric sets,',len(folds),'fold records')
    for p in ['LECTURA.html','visor.html']:
        text=Path(p).read_text()
        assert 'connect-src' in text and '<script src' not in text and '@import' not in text
    if Path('logs/offline.json').exists():
        ui=json.loads(Path('logs/offline.json').read_text())
        assert ui['offline'] and not ui['errors'] and not ui['net'] and len(ui['seen'])==8
        for item in ui['seen']:
            if item['page']=='visor':
                close(item['checks']['base'][1],lookup['A','ET','173',-1])
                close(item['checks']['cu'][1],lookup['F','ET','173',0])
        print('Offline record OK')
def train_hash(ids):
    return hashlib.sha256(struct.pack('<'+'q'*len(ids),*ids)).hexdigest()
def group_indices(seq):
    d=defaultdict(list)
    for i,a in enumerate(seq):d[a].append(i)
    return d
if __name__=='__main__':verify()
