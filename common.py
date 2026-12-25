"""Data and split definitions. Run through run.sh."""
import os,hashlib,json,csv,io,zipfile,re
from pathlib import Path
assert all(os.environ.get(k)=='2' for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'))
import numpy as np
from sklearn.model_selection import KFold
SEEDS=(173,947,2027)
FAMILIES=['Cu–O','Fe–pnictógeno','Fe–calcógeno','Otros con O','Otros S/Se/Te','Otros B/C/N','Elementales','Resto']
CONTROLS=['Pb','Nb','YBa2Cu3O7','La1.85Sr0.15CuO4','LaFeAsO0.89F0.11','Ba0.6K0.4Fe2As2']
def check():
    for p,h in [('PROTOCOL.md',Path('PROTOCOL.sha256').read_text().split()[0]),('input/uci464.zip',json.loads(Path('sources.json').read_text())['input/uci464.zip']['sha'])]:
        assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
def dump(name,obj):
    Path(name).write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False,default=lambda a:a.tolist())+'\n')
def table(name,rows):
    with open('results/'+name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def family(e):
    if {'Cu','O'}<=e:return 0
    if 'Fe' in e and e&{'As','P','Sb','Bi'}:return 1
    if 'Fe' in e and e&{'S','Se','Te'}:return 2
    if 'O' in e:return 3
    if e&{'S','Se','Te'}:return 4
    if e&{'B','C','N'}:return 5
    if len(e)==1:return 6
    return 7
def key(x):
    return np.round(x/x.sum(axis=-1,keepdims=True),8)
def data():
    check()
    with zipfile.ZipFile('input/uci464.zip') as a:
        def rows(n):
            return csv.reader(io.TextIOWrapper(a.open(n),encoding='utf8'))
        r=rows('unique_m.csv'); t=rows('train.csv')
        head=next(r); el=np.array(head[:-2]);assert len(el)==86 and head[-2:]==['critical_temp','material']
        assert next(t)[-1]=='critical_temp'
        def number(s):
            try:return float(s)
            except ValueError:return np.nan
        vals=[]; names=[]
        for a,b in zip(r,t,strict=True):
            assert len(a)==88
            assert np.array_equal(number(a[-2]),number(b[-1]),equal_nan=True)
            vals.append([number(x) for x in a[:-1]]);names.append(a[-1])
    v=np.array(vals); valid=np.isfinite(v).all(1)&(v>=0).all(1)&(v[:,:-1].sum(1)>0)
    keys,g,n=np.unique(key(v[valid,:-1]),axis=0,return_inverse=True,return_counts=True)
    x=keys/keys.sum(1,keepdims=True)
    f=np.array([family(set(el[row>0])) for row in keys])
    return el,keys,x,g,n,f,v[valid,-1],np.array(names)[valid],np.flatnonzero(valid)+1,np.flatnonzero(~valid)+1
def control_keys(el,keys):
    for i,s in enumerate(CONTROLS):
        comp={e:float(a or 1) for e,a in re.findall(r'([A-Z][a-z]?)([0-9.]*)',s)}
        assert family(set(comp))==[6,6,0,0,1,1][i]
        idx=np.flatnonzero((keys==key(np.array([comp.get(e,0.) for e in el]))).all(1))
        yield s,family(set(comp)),int(idx[0]) if len(idx) else None
def splits(g,f,seed):
    def kfold(n):
        out=np.full(n,-1)
        for i,(_,test) in enumerate(KFold(5,shuffle=True,random_state=seed).split(range(n))):
            out[test]=i
        assert np.all(out>=0)
        return out
    return {'A':kfold(len(g)),'G':kfold(len(f))[g],'F':f[g]}
