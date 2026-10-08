const WB={state:{},def:{},args:{},touched:new Set(),raf:0,rules:{},onchange:null,onsync:null};
WB.root=document.documentElement;
WB.sheet=document.head.appendChild(document.createElement('style'));
WB.theme=()=>WB.root.dataset.theme||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
WB.hex=v=>/^#[0-9a-f]{6}$/i.test(v)?v.toLowerCase():'#888888';
WB.rule=(k,css)=>{if(css)WB.rules[k]=css;else delete WB.rules[k];WB.sheet.textContent=Object.values(WB.rules).join('');};
WB.queue=()=>{if(WB.raf)return;WB.raf=requestAnimationFrame(()=>{WB.raf=0;relayout();});};
// the page's numbers are script-level let, not window properties: each one needs a named setter (2026-09-12)
WB.globals={GOLDEN_DEG:v=>GOLDEN_DEG=v,LEAF_CAP:v=>LEAF_CAP=v,WARN_LINES:v=>WARN_LINES=v,LEAF_LEN_MIN:v=>LEAF_LEN_MIN=v,
 LEAF_LEN_MAX:v=>LEAF_LEN_MAX=v,LEAF_WID_RATIO:v=>LEAF_WID_RATIO=v,LEAF_GAP_MIN:v=>LEAF_GAP_MIN=v,LEAF_ZONE_START:v=>LEAF_ZONE_START=v,
 LEAF_ZONE_CAP:v=>LEAF_ZONE_CAP=v,PETIOLE_LEN:v=>PETIOLE_LEN=v,SCALE_SEED:v=>SCALE_SEED=v,LEN_LO:v=>LEN_LO=v,LEN_HI:v=>LEN_HI=v,
 LEN_PASSES:v=>LEN_PASSES=v,TIP_ANG:v=>TIP_ANG=v,TIP_ZONE:v=>TIP_ZONE=v,TRUNK_W:v=>TRUNK_W=v,
 TAP_DRIFT:v=>TAP_DRIFT=v,TAP_REACH:v=>TAP_REACH=v};
WB.fns={blade:v=>{drawLeaf=WB.blades[v]||WB.blades.lens;}};
WB.wb={
 written:v=>{WRITTEN=v;const b=document.querySelector('#ctl button[data-w]');if(b)b.setAttribute('aria-pressed',String(v));},
 theme:v=>{if(v==='system')delete WB.root.dataset.theme;else WB.root.dataset.theme=v;WB.retheme();},
 cvHeight:(v,d)=>{cv.style.height=d?'':v+'vh';},
 panelWidth:(v,d)=>{WB.rule('panel',d?'':'#treelist{max-width:'+v+'%}');},
 filetree:v=>{if(treelist.mounted!==v)treelist.toggle(v);}};
WB.paths={
 // the product's own blade, which follows the file's role: a header or declaration is flat-sided, a test is toothed (2026-10-08)
 lens:(b,len,hw,px,py,g)=>leafPath(b,g,len,hw,px,py),
 ellipse:(b,len,hw,px,py)=>{b.beginPath();b.ellipse(len/2,0,len/2+px,hw+py,0,0,TAU);},
 needle:(b,len,hw,px,py)=>{const w=hw*0.5;b.beginPath();b.moveTo(-px,0);b.quadraticCurveTo(len*0.5,w+py,len+px,0);b.quadraticCurveTo(len*0.5,-w-py,-px,0);b.closePath();},
 drop:(b,len,hw,px,py)=>{const w=hw+py,L=len+px;b.beginPath();b.moveTo(L,0);b.bezierCurveTo(len*0.45,w,-px,w*0.86,-px,0);b.bezierCurveTo(-px,-w*0.86,len*0.45,-w,L,0);b.closePath();},
 oak:(b,len,hw,px,py)=>{const w=hw+py,L=len+px,S=L+px;b.beginPath();b.moveTo(-px,0);
  for(let i=0;i<3;i++){const x0=-px+S*i/3,x1=-px+S*(i+1)/3;b.quadraticCurveTo((x0+x1)/2,w*1.2,x1,i===2?0:w*0.4);}
  for(let i=2;i>=0;i--){const x0=-px+S*i/3,x1=-px+S*(i+1)/3;b.quadraticCurveTo((x0+x1)/2,-w*1.2,x0,i===0?0:-w*0.4);}b.closePath();},
 heart:(b,len,hw,px,py)=>{const w=hw+py,L=len+px;b.beginPath();b.moveTo(L,0);
  b.bezierCurveTo(L*0.6,w*0.9,L*0.15,w*1.1,-px+L*0.02,w*0.55);b.quadraticCurveTo(-px,w*0.1,L*0.18,0);
  b.quadraticCurveTo(-px,-w*0.1,-px+L*0.02,-w*0.55);b.bezierCurveTo(L*0.15,-w*1.1,L*0.6,-w*0.9,L,0);b.closePath();},
 maple:(b,len,hw,px,py)=>{const w=hw+py,L=len+px;b.beginPath();b.moveTo(-px,0);
  b.quadraticCurveTo(L*0.15,w*0.7,L*0.45,w*1.3);b.quadraticCurveTo(L*0.5,w*0.6,L*0.58,w*0.45);b.quadraticCurveTo(L*0.85,w*0.35,L,0);
  b.quadraticCurveTo(L*0.85,-w*0.35,L*0.58,-w*0.45);b.quadraticCurveTo(L*0.5,-w*0.6,L*0.45,-w*1.3);b.quadraticCurveTo(L*0.15,-w*0.7,-px,0);b.closePath();},
 serrate:(b,len,hw,px,py)=>{const w=hw+py,L=len+px,N=12,tooth=w*0.35,P=(t,s)=>{const u=1-t;return [u*u*(-px)+2*u*t*len*0.4+t*t*L,s*2*u*t*w];};
  b.beginPath();b.moveTo(-px,0);for(let i=1;i<N;i++){const [x,y]=P(i/N,1);b.lineTo(x,y+(i%2?tooth:0));}b.lineTo(L,0);
  for(let i=N-1;i>=1;i--){const [x,y]=P(i/N,-1);b.lineTo(x,y-(i%2?tooth:0));}b.closePath();}};
// Stage E in the lab: language as outline. The mapping is a working hypothesis like any strategy's;
// the eight are judged by lab/gate_e.py, not by this table (2026-10-07)
WB.LANG_BLADE={py:'lens',pyi:'lens',js:'drop',jsx:'drop',mjs:'drop',cjs:'drop',ts:'drop',tsx:'drop',vue:'drop',
 java:'oak',kt:'oak',kts:'oak',go:'needle',rs:'maple',c:'serrate',h:'serrate',cc:'serrate',cpp:'serrate',hpp:'serrate',
 cs:'heart',rb:'ellipse'};
WB.pathFor=(g,k)=>{if(WB.state.bladeBy!=='language')return WB.paths[k];const p=g.f.p,i=p.lastIndexOf('.');
 return WB.paths[WB.LANG_BLADE[i>0?p.slice(i+1).toLowerCase():'']]||WB.paths[k];};
WB.frame=function(b,g,path){const f=g.f,s=f.s,len=g.len,halfW=g.wid/2,authored=f.kind==='authored';
  const grow=authored&&(f.ln>(f.ln0||0)||(f.ln0||0)===0),base=authored?(grow?CC.A:CC[s]):CC[s],dark=leafStroke(f,base);
  const dim=leafDim(f),w1=!authored?1:(s==='F'?0.8:1.2);
  const stale=WB.state.staleDim&&authored&&s!=='F'&&age(f)>86400&&(f.ln0||0)>0;
  b.save();b.globalAlpha=stale?0.55:1;b.strokeStyle=dark;b.lineWidth=w1;
  b.beginPath();b.moveTo(g.ax,g.ay);b.lineTo(g.px,g.py);b.stroke();
  b.translate(g.px,g.py);b.rotate(g.ang);
  path(b,len,halfW,0,0,g);
  if(!dim){b.fillStyle=base;b.fill();}
  b.lineWidth=dim?w1:1;b.stroke();
  b.beginPath();b.moveTo(0,0);b.lineTo(len,0);b.lineWidth=1;b.stroke();
  if(authored&&(f.ln||0)>WARN_LINES){path(b,len,halfW,0,0,g);b.lineWidth=2;b.strokeStyle=CC.D;b.stroke();}
  if(g.hotspot&&WB.state.hotspotDashes){b.setLineDash([2.2,2.2]);b.lineWidth=1.2;b.strokeStyle=CC.U;path(b,len,halfW,2,3,g);b.stroke();b.setLineDash([]);}
  b.restore();};
// the product's own drawLeaf draws a known technology as its icon; the lens blade is that, untouched, so the bare bench
// still draws the product byte for byte, and the other blades are lab shapes for the leaves alone (2026-10-08)
const WB_DRAW_LEAF=drawLeaf;
WB.blades={};for(const k in WB.paths)WB.blades[k]=k==='lens'?WB_DRAW_LEAF:(b,g)=>WB.frame(b,g,WB.pathFor(g,k));
for(const r of WB_REALMS)for(const a of r.args){WB.args[a.id]=a;WB.def[a.id]=a.kind==='css'?WB.hex(''):a.def;WB.state[a.id]=WB.def[a.id];}
WB.set=function(id,v){const a=WB.args[id];if(!a)return;
  if(a.step!==undefined)v=+v;
  WB.state[id]=v;const d=v===WB.def[id];if(d)WB.touched.delete(id);else WB.touched.add(id);
  if(a.kind==='global')WB.globals[id](a.to==='deg'?v*Math.PI/180:v);
  else if(a.kind==='css')d?WB.root.style.removeProperty('--'+id):WB.root.style.setProperty('--'+id,v);
  else if(a.kind==='fn')WB.fns[id](v);
  else if(a.kind==='data')WB.data(v);
  else if(WB.wb[id])WB.wb[id](v,d);
  WB.queue();if(WB.onchange)WB.onchange();};
WB.reset=function(){for(const id in WB.args)WB.set(id,WB.def[id]);if(WB.onsync)WB.onsync();};
WB.reapply=function(){for(const id of [...WB.touched])if(WB.args[id].kind==='global')WB.set(id,WB.state[id]);};
WB.retheme=function(){for(const id in WB.args){const a=WB.args[id];
  if(a.kind==='css'&&!WB.touched.has(id))WB.def[id]=WB.state[id]=WB.hex(cssv(id));}
  if(WB.onsync)WB.onsync();};
// TIP_ANG rides in wb, in degrees: constants are substituted into the page text, where TIP_ANG=30*Math.PI/180 (2026-09-12)
WB.recipe=function(){const out={constants:{},colors:{},wb:{}},th=WB.theme();
  for(const id in WB.args){if(!WB.touched.has(id))continue;const a=WB.args[id],v=WB.state[id];
    if(a.kind==='global'&&!a.to)out.constants[id]=v;
    else if(a.kind==='css')(out.colors[th]=out.colors[th]||{})[id]=v;
    else out.wb[id]=v;}
  return out;};
WB.applyRecipe=function(o){o=o||{};const wb=o.wb||{};
  if(wb.theme)WB.set('theme',wb.theme);
  for(const k in (o.constants||{}))WB.set(k,o.constants[k]);
  const cols=(o.colors||{})[WB.theme()]||{};for(const k in cols)WB.set(k,cols[k]);
  for(const k in wb)WB.set(k,wb[k]);
  if(WB.onsync)WB.onsync();};
// the jitter knobs are deltas on the habit's own angle and spread, so at their defaults every habit draws as the product does (2026-10-08)
leafJitter=f=>{const h=habitOf(f);return (h.ang+(WB.state.jitterBase-35)+hash(f.p)*(h.spread+(WB.state.jitterSpread-20)))*Math.PI/180;};
const WB_HABIT_OF=habitOf;
habitOf=f=>WB.state.habit==='by technology'?WB_HABIT_OF(f):HABITS[WB.state.habit];
fitBox=function(out,W,H){const box=bboxOf(out),s=scaleFor(box,W,H),pad=WB.state.pad,bw=(box.x1-box.x0)*s;
  const mid=(W-bw)/2,fit=WB.state.fit;
  const ox=(fit==='centre'?mid:fit==='left'?pad:Math.max(mid,W-pad-bw))-box.x0*s,oy=H-pad-box.y1*s;
  let trunk=0;for(const g of out)if(g.t!=='l')trunk=Math.max(trunk,g.lb||0);const cw=(TRUNK_W-1)/Math.sqrt(Math.max(1,trunk));
  for(const g of out){if(g.t==='l'){g.ax=g.ax*s+ox;g.ay=g.ay*s+oy;g.px=g.px*s+ox;g.py=g.py*s+oy;
    g.len=Math.max(LEAF_LEN_MIN,Math.min(LEAF_LEN_MAX,g.len*s));g.wid=g.len*g.wr;g.r=Math.max(g.len,g.wid)/2;
    g.x=g.px+g.len/2*Math.cos(g.ang);g.y=g.py+g.len/2*Math.sin(g.ang);
  }else{g.x1=g.x1*s+ox;g.y1=g.y1*s+oy;g.x2=g.x2*s+ox;g.y2=g.y2*s+oy;g.w=1+cw*Math.sqrt(Math.max(0,g.lb));g.w2=1+cw*Math.sqrt(Math.max(0,g.lt));}}};
drawLeaf=WB.blades.lens;
// a computed style read during parse forces a layout flush that shifts the canvas corner antialiasing, so the palette is read a frame later (2026-09-12)
requestAnimationFrame(WB.retheme);
WB.index=WB_ENTRIES.reduce((m,e)=>(m[e.name]=e,m),{});
WB.feed=function(d){WB_RECEIVE(d);WB.reapply();if(WB.onsync)WB.onsync();};
WB.data=function(name){if(name==='live')return void(WB.live&&WB.feed(WB.live));
  const e=WB.index[name];if(!e)return;
  if(e.snap)return WB.feed(e.snap);
  fetch('corpus/'+e.file).then(r=>r.json()).then(s=>{e.snap=s;if(WB.state.corpus===name)WB.feed(s);}).catch(()=>{});};
// receive() reassigns LEAF_CAP and WARN_LINES from the server config on every snapshot (2026-09-12)
const WB_RECEIVE=receive;WB.live=typeof DATA!=='undefined'?DATA:null;
receive=function(d){WB.live=d;if(WB.state.corpus!=='live')return;WB_RECEIVE(d);WB.reapply();};
