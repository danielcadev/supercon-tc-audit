from pathlib import Path
import urllib.request as url, json,hashlib,sys,subprocess as sp,zipfile,csv,io
from pip._vendor.packaging.tags import sys_tags
from pip._vendor.packaging.utils import parse_wheel_filename
def size():
    return max(int(sp.check_output(['du','-sB1',*opt,'.']).split()[0]) for opt in ([],['--apparent-size']))
def download(u,p,limit,digest=None):
    p=Path(p)
    if not p.exists():
        before=size()
        assert before+limit<1_500_000_000
        with url.urlopen(u,timeout=90) as r, p.with_suffix('.part').open('wb') as f:
            length=int(r.headers.get('Content-Length',0))
            assert length<=limit
            while b:=r.read(524288):
                assert f.tell()+len(b)<=limit and before+f.tell()+len(b)<1_500_000_000
                f.write(b)
            assert not length or length==f.tell()
        with open('logs/downloads.jsonl','a') as f:
            print(json.dumps(dict(url=u,before=before,cap=limit,header=length,received=p.with_suffix('.part').stat().st_size,after=size())),file=f)
        p.with_suffix('.part').replace(p)
    h=hashlib.sha256(p.read_bytes()).hexdigest()
    if digest:assert h==digest,p
    return h
base='https://archive.ics.uci.edu/'
z='input/uci464.zip'
lock=Path('sources.json')
if lock.exists():
    sources=json.loads(lock.read_text())
else:
    sources={z:dict(url=base+'static/public/464/superconductivty+data.zip',size=12000000)}
    tags=set(sys_tags())
    for spec in ['numpy/2.4.2','scipy/1.17.1','scikit-learn/1.8.0','joblib/1.5.3','threadpoolctl/3.6.0']:
        meta='.tmp/'+spec.split('/')[0]+'.json'
        download('https://pypi.org/pypi/'+spec+'/json',meta,5000000)
        w=next(x for x in json.loads(Path(meta).read_text())['urls'] if x['filename'].endswith('.whl') and parse_wheel_filename(x['filename'])[3]&tags)
        sources['.wheels/'+w['filename']]=dict(url=w['url'],size=w['size'],sha=w['digests']['sha256'])
Path('.wheels').mkdir(exist_ok=True)
for p,d in sources.items():
    d['sha']=download(d['url'],p,d['size'],d.get('sha'))
    print(p,d['sha'],flush=True)
if not lock.exists():lock.write_text(json.dumps(sources,indent=2)+'\n')
with zipfile.ZipFile(z) as a:
    print([(i.filename,i.file_size) for i in a.infolist()])
    print(a.open('unique_m.csv').readline())
if not Path('.deps').exists():
    wheels=[p for p in sources if p.endswith('.whl')]
    unpack=sum(i.file_size for p in wheels for i in zipfile.ZipFile(p).infolist())
    assert size()+3*unpack<1_650_000_000
    sp.run([sys.executable,'-m','pip','install','--no-index','--no-deps','--no-cache-dir','--no-compile','--target=.deps',*wheels],check=True)
