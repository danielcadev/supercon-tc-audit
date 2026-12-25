import subprocess as sp,os,time,sys,signal,datetime,json,pathlib
def measure():
    return max(int(sp.check_output(['du','-sB1',*opt,'.'],stderr=sp.DEVNULL).split()[0]) for opt in ([],['--apparent-size']))
steps={'setup':['python3','setup_data.py'],'audit':['python3','audit.py'],'report':['python3','report.py'],'offline':['node','offline.mjs'],'verify':['python3','verify.py']}
for stage in (list(steps) if sys.argv[1]=='all' else sys.argv[1:]):
    initial=peak=measure()
    assert peak<1_700_000_000
    start=datetime.datetime.now(datetime.UTC)
    p=sp.Popen(steps[stage],start_new_session=True)
    try:
        while p.poll() is None:
            try: peak=max(peak,measure())
            except sp.CalledProcessError: continue # transient files
            if peak>=1_700_000_000: raise RuntimeError('disk guard')
            time.sleep(.25)
    finally:
        if p.poll() is None:
            os.killpg(p.pid,signal.SIGKILL)
            p.wait()
        end=measure()
        with open('logs/usage.jsonl','a') as f:
            print(json.dumps(dict(stage=stage,utc=start.isoformat(),initial=initial,peak_sampled=max(end,peak),end=end,status=p.returncode)),file=f)
    if p.returncode:sys.exit(p.returncode)
