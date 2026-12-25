const colors={A:'#00716c',G:'#4855ad',F:'#a22c5d'};
function plot(c,x,y,ids,d,mark=-1,permuted=false){
 const w=Math.round(c.getBoundingClientRect().width),ratio=Math.max(1,window.devicePixelRatio||1);
 c.width=c.height=Math.round(w*ratio);
 const ctx=c.getContext('2d');ctx.scale(ratio,ratio);
 const L=38,R=w-14,B=w-44,T=26;
 const xx=a=>L+a*(R-L)/190, yy=a=>B-a*(B-T)/190;
 ctx.font='12px system-ui';ctx.fillStyle='#446078';ctx.strokeStyle='#d8e3ea';ctx.lineWidth=.8;
 ctx.fillText('Predicción (K)',L,T-11);
 for(const a of [0,60,120,180]){
   ctx.beginPath();ctx.moveTo(xx(a),T);ctx.lineTo(xx(a),B);ctx.moveTo(L,yy(a));ctx.lineTo(R,yy(a));ctx.stroke();
   ctx.textAlign='center';ctx.fillText(a,xx(a),B+16);ctx.textAlign='right';ctx.fillText(a,L-6,yy(a)+4)
 }
 ctx.textAlign='center';ctx.fillText(permuted?'Etiqueta permutada (K)':'Temperatura registrada (K)',(L+R)/2,w-6);
 ctx.strokeStyle='#587286';ctx.lineWidth=1.2;ctx.setLineDash([4,4]);ctx.beginPath();ctx.moveTo(L,B);ctx.lineTo(R,T);ctx.stroke();ctx.setLineDash([]);
 ctx.fillStyle=colors[d];ctx.globalAlpha=ids.length>3000 ? .19 : ids.length>500 ? .37 : .66;
 const radius=ids.length>2000?1.45:2.4;
 for(const i of ids){ctx.beginPath();ctx.arc(xx(x[i]),yy(y[i]),radius,0,Math.PI*2);ctx.fill()}
 ctx.globalAlpha=1;
 if(mark>=0){ctx.beginPath();ctx.arc(xx(x[mark]),yy(y[mark]),6,0,Math.PI*2);ctx.lineWidth=2.5;ctx.strokeStyle='#102e49';ctx.stroke()}
 if(!ids.length){ctx.fillStyle='#102e49';ctx.fillText('Sin coincidencias',w/2,w/2)}
 return {xx,yy}
}
