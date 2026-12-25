const get=id=>document.getElementById(id), put=(id,val)=>{get(id).textContent=val};
const fmt=(x,k=2)=>Number.isFinite(x)?x.toLocaleString('es-CO',{minimumFractionDigits:k,maximumFractionDigits:k}):'—';
const kel=x=>Number.isFinite(x)?fmt(x)+' K':'—', pct=x=>Number.isFinite(x)?fmt(100*x,1)+' %':'—';
const {data:D,names,families,metrics}=payload;
families.forEach((s,i)=>get('family').add(new Option(s,i)));
let ids=[],page=0,ref,pred,tv,design,prefix,coords,mark=-1;
const limit=15;
function renderRows(){
 const body=get('records');body.replaceChildren();
 for(const i of ids.slice(page*limit,page*limit+limit)){
  const tr=body.insertRow();
  for(const value of [D.id[i],names[i],fmt(ref[i],3),fmt(pred[i],3),fmt(Math.abs(pred[i]-ref[i]),3),fmt(tv[i],5),D.group[i],D[prefix+'fold'][i]])tr.insertCell().textContent=value;
 }
 put('page',ids.length?'Página '+(page+1)+' de '+Math.ceil(ids.length/limit):'Sin filas');
 get('prev').disabled=page===0;get('next').disabled=(page+1)*limit>=ids.length;
}
function redraw(){
 coords=plot(get('chart'),ref,pred,ids,design,mark,get('model').value==='Null');
 put('point',mark<0?'Selecciona un punto para identificar la fila más próxima. Si se superponen, se muestra la primera.':
 'Fila '+D.id[mark]+' · '+names[mark]+' · '+kel(ref[mark])+' de referencia y '+kel(pred[mark])+' de predicción.');
}
function update(){
 const b=+get('family').value,m=get('model').value,query=get('query').value.trim();
 design=get('design').value;
 if(m==='Null')get('seed').value='173';
 get('seed').disabled=m==='Null';
 const seed=+get('seed').value;
 prefix=design+'_'+seed+'_';
 ref=m==='Null'?D.perm:D.y;pred=D[prefix+m];tv=D[prefix+'tv'];
 ids=D.id.map((v,i)=>i).filter(i=>(b===-1||D.family[i]===b)&&names[i].includes(query));
 const n=ids.length,avg=fn=>ids.reduce((s,i)=>s+fn(i),0)/n;
 const mu=avg(i=>ref[i]),mse=avg(i=>(ref[i]-pred[i])**2),v=avg(i=>(ref[i]-mu)**2),mae=avg(i=>Math.abs(ref[i]-pred[i]));
 const sorted=ids.map(i=>tv[i]).sort((a,b)=>a-b);
 put('count',fmt(n,0)+' filas · '+fmt(new Set(ids.map(i=>D.group[i])).size,0)+' composiciones');
 get('count').dataset.n=n;get('mae').dataset.value=mae;
 document.querySelector('.plotview').style.setProperty('--series',colors[design]);
 put('mae','MAE '+kel(mae));put('rmse',kel(Math.sqrt(mse)));put('bias',kel(avg(i=>pred[i]-ref[i])));
 put('r2',v>0&&ids.some(i=>ref[i]!==ref[ids[0]])?fmt(1-mse/v,3):'—');
 put('overlap',pct(avg(i=>D[prefix+'same'][i])));
 put('tv',fmt((sorted[Math.floor(n/2)]+sorted[Math.ceil(n/2)-1])/2,5));put('close',pct(avg(i=>+(tv[i]<=.010000000001))));
 const ci=metrics.find(r=>r.block===b&&r.model===m&&r.seed===seed&&r.design===design);
 put('ci',query?'El filtro de texto queda fuera de los intervalos predefinidos.':'Intervalo del 95 % por composición · '+fmt(ci.low)+' a '+kel(ci.high));
 put('meaning',m==='Null'?'Control nulo. Ambos ejes usan etiquetas permutadas. La referencia dejó de representar la medición de esa fila. Solo disponible para la semilla 173.':
 ({A:'Una composición puede aparecer en ambos conjuntos.',G:'Cada composición queda entera en un solo pliegue. Puede haber análogos cercanos en entrenamiento.',F:'Se retira toda la familia evaluada. Los pliegues son fijos entre semillas.'})[design]);
 page=0;mark=-1;redraw();renderRows();
}
for(const k of ['family','design','seed','model'])get(k).addEventListener('change',update);
get('query').addEventListener('input',update);
get('reset').onclick=()=>{for(const el of document.querySelectorAll('select'))el.selectedIndex=0;get('query').value='';update()};
get('prev').onclick=()=>{page--;renderRows()};get('next').onclick=()=>{page++;renderRows()};
get('chart').addEventListener('click',ev=>{
 let best=Infinity;
 for(const i of ids){
  const dist=(coords.xx(ref[i])-ev.offsetX)**2+(coords.yy(pred[i])-ev.offsetY)**2;
  if(dist<best){best=dist;mark=i}
 }
 if(mark>=0){page=Math.floor(ids.indexOf(mark)/limit);renderRows();redraw()}
});
window.addEventListener('resize',redraw);update();
