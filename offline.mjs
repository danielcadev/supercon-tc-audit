// Local Chrome DevTools pipe, no HTTP server or open debugging port.
import {spawn,execFileSync} from 'node:child_process';
import {once} from 'node:events';
import {mkdtempSync,rmSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import assert from 'node:assert/strict';
const chrome=process.env.CHROME || 'google-chrome';
const profile=mkdtempSync(resolve('.tmp/check-'));
const proc=spawn(chrome,['--headless=new','--remote-debugging-pipe','--user-data-dir='+profile,
 '--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-component-update',
 '--disable-sync','--disable-extensions','--disable-crash-reporter','--disable-breakpad','--disable-dev-shm-usage',
 '--disable-gpu','--disable-default-apps','--metrics-recording-only','--no-pings','--disable-domain-reliability',
 '--host-resolver-rules=MAP * ~NOTFOUND','--proxy-server=http://127.0.0.1:1','about:blank'],
 {env:{...process.env,TMPDIR:'/proc/'+process.pid+'/cwd/.tmp'},stdio:['ignore','ignore','pipe','pipe','pipe']});
let err='',part='',seq=0,sid;
const pending=new Map(),errors=[],net=[],seen=[];
proc.stderr.on('data',d=>err=(err+d).slice(-2000));
for(const k of [3,4])proc.stdio[k].on('error',e=>console.error(e.message,err));
proc.on('exit',code=>{if(code!==0)console.error('Chrome exit',code,err);for(const q of pending.values()){clearTimeout(q.t);q.fail(new Error(err))}});
proc.stdio[4].setEncoding('utf8');
proc.stdio[4].on('data',chunk=>{
  part+=chunk;
  for(let k;(k=part.indexOf('\0'))!==-1;){
    const r=JSON.parse(part.slice(0,k));part=part.slice(k+1);
    if(r.id && pending.has(r.id)){
      const {ok,fail,t}=pending.get(r.id);pending.delete(r.id);clearTimeout(t);
      if(r.error)fail(new Error(JSON.stringify(r.error)));else ok(r.result);
    }else if(r.method==='Runtime.exceptionThrown')errors.push(r.params.exceptionDetails.exception?.description||r.params.exceptionDetails.text);
    else if(r.method==='Network.requestWillBeSent'){
      const url=r.params.request.url;
      if(!/^(file:|data:|about:)/.test(url))net.push(url);
    }else if(r.method==='Log.entryAdded'&&r.params.entry.level==='error')errors.push(r.params.entry.text);
  }
});
function send(method,params={},sessionId=sid){
  const id=++seq;
  return new Promise((ok,fail)=>{
    const t=setTimeout(()=>{pending.delete(id);fail(Error(method+' timeout '+err))},12000);
    pending.set(id,{ok,fail,t});proc.stdio[3].write(JSON.stringify({id,method,params,sessionId})+'\0');
  })
}
async function evaluate(expression){
  const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
  if(r.exceptionDetails)throw new Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);
  return r.result.value;
}
const paint=()=>evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))');
try{
  const {targetId}=await send('Target.createTarget',{url:'about:blank'});
  sid=(await send('Target.attachToTarget',{targetId,flatten:true})).sessionId;
  for(const domain of ['Page','Runtime','Log','Network'])await send(domain+'.enable');
  await send('Network.setCacheDisabled',{cacheDisabled:true});
  await send('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:0,uploadThroughput:0});
  for(const width of [1366,390,320,768])for(const page of ['LECTURA','visor']){
    const height=width>800?850:844;
    await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:width<=390});
    const url=pathToFileURL(resolve(page+'.html')).href;
    const response=await send('Page.navigate',{url});
    assert(!response.errorText,response.errorText);
    let ok=false;
    for(let i=0;i<80;i++){
      if(await evaluate('location.href==='+JSON.stringify(url)+' && document.readyState==="complete"')){ok=true;break}
      await new Promise(r=>setTimeout(r,40));
    }
    assert(ok);await paint();
    const meta=await evaluate(`({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,online:navigator.onLine,
      title:document.title,charts:[...document.querySelectorAll('canvas')].map(c=>({w:c.clientWidth,ink:c.getContext('2d').getImageData(0,0,c.width,c.height).data.filter((v,i)=>i%4===3&&v).length})),
      broken:[...document.images].filter(i=>!i.naturalWidth).length})`);
    assert.equal(meta.online,false);assert.equal(meta.broken,0);assert.equal(meta.width,width);
    assert(meta.scrollWidth<=width+1,JSON.stringify(meta));
    assert(meta.charts.length>=(page==='visor'?1:3));assert(meta.charts.every(c=>c.w>160&&c.ink>1000));
    if(width===390||width===1366)writeFileSync('.tmp/'+page+width+'.png',Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
    if(page==='visor'){
      const checks=await evaluate(`(()=>{
        const get=id=>document.getElementById(id);
        const set=(id,v)=>{get(id).value=v;get(id).dispatchEvent(new Event('change',{bubbles:true}))};
        const result=()=>[+get('count').dataset.n,+get('mae').dataset.value];
        const base=result();set('family','0');set('design','F');const cu=result();
        set('model','NN');const nn=result();set('model','Null');const nul=result();
        const locked=get('seed').disabled;set('model','ET');set('seed','947');const rep=result();set('design','G');set('model','Median');const grouped=result();get('reset').click();const reset=result();
        get('query').value='no_result_zz';get('query').dispatchEvent(new Event('input'));const empty=result()[0];
        get('reset').click();get('next').click();const second=get('records').rows[0].cells[0].textContent;
        get('prev').click();const first=get('records').rows[0].cells[0].textContent;
        get('query').value='Ba0.2La1.8Cu1O4';get('query').dispatchEvent(new Event('input'));const found=result()[0];
        get('reset').click();
        const box=get('chart').getBoundingClientRect();get('chart').dispatchEvent(new MouseEvent('click',{clientX:box.left+box.width/2,clientY:box.top+box.height/2,bubbles:true}));
        const selected=get('point').textContent;
        const linked=[...get('records').rows].some(r=>selected.startsWith('Fila '+r.cells[0].textContent+' ·'));
        return {base,cu,nn,nul,locked,rep,grouped,reset,empty,first,second,found,linked,overflow:document.documentElement.scrollWidth>innerWidth+1}
      })()`);
      assert.equal(checks.base[0],21263);assert.equal(checks.cu[0],10532);assert.notEqual(checks.cu[1],checks.nn[1]);
      assert.notEqual(checks.nn[1],checks.nul[1]);assert.equal(checks.rep[0],10532);
      assert.deepEqual(checks.base,checks.reset);assert.equal(checks.empty,0);assert.notEqual(checks.first,checks.second);
      assert(!checks.overflow);assert(checks.found>0);assert(checks.linked&&checks.locked);
      assert.equal(checks.grouped[0],10532);assert.notEqual(checks.rep[1],checks.cu[1]);meta.checks=checks;
    }
    seen.push({page,...meta});
  }
  assert.deepEqual(errors,[]);assert.deepEqual(net,[]);
  const log={chrome:execFileSync(chrome,['--version'],{encoding:'utf8'}).trim(),node:process.version,cache:false,offline:true,net,errors,seen};
  writeFileSync('logs/offline.json',JSON.stringify(log,null,2)+'\n');
  console.log('Offline checks passed',seen.length);
}finally{
  const done=once(proc,'exit');
  if(proc.exitCode===null&&proc.signalCode===null){
    sid=undefined;await send('Browser.close').catch(()=>proc.kill());await done;
  }
  rmSync(profile,{recursive:true,force:true,maxRetries:3});
}
