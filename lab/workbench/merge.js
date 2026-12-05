// The Merge realm: the list and the drawing as one instrument. Every argument is off by default, and off
// means no element is added and no function body runs past its guard, so the bare bench stays the product.
const WBM={over:null,q:'',saved:null,cache:{},box:null};
WBM.on=()=>WB.state.spotlight||WB.state.tether||!!WBM.q;
WBM.wrap=()=>document.querySelector('.cvwrap');
WBM.mini=function(k){const key=k+'|'+WB.theme();if(WBM.cache[key])return WBM.cache[key];
  const c=document.createElement('canvas');c.width=c.height=40;const x=c.getContext('2d');x.setTransform(2,0,0,2,0,0);
  drawBrandMini(x,BADGE[k],20);return WBM.cache[key]=c.toDataURL();};
WBM.under=(p,d)=>d===''||p===d||p.startsWith(d+'/');
WBM.matches=function(){const q=WBM.q;return q?DATA.files.filter(f=>f.p.toLowerCase().includes(q)):[];};
WBM.rows=function(){if(!treelist.mounted||!TREE)return;const el=treelist.el;
  if(WB.state.rowLeaf){
    for(const r of el.querySelectorAll('.row.f')){const f=FILE_AT.get(r.dataset.p),t=f&&techOf(f),dot=r.querySelector('.dot');
      if(!f||!dot||f.kind!=='authored'||!t||!BADGE[t.name])continue;
      dot.classList.add('wbm-leaf');dot.style.background='url('+WBM.mini(t.name)+') center/contain no-repeat';
      dot.style.opacity=leafDim(f)?'0.5':'1';if(f.s!=='F')dot.style.boxShadow='0 0 0 1.5px '+CC[f.s];}
    for(const r of el.querySelectorAll('.row.d')){const n=sub(TREE,r.dataset.p),tl=(n&&n.tl)||{};
      const top=Object.keys(tl).filter(k=>k).sort((a,b)=>tl[b]-tl[a])[0],chip=document.createElement('i');
      chip.className='wbm-wood';chip.style.background=woodOf(top);r.insertBefore(chip,r.querySelector('.name'));}}
  if(WBM.q){const hit=new Set(),dirs=new Set(['']);
    for(const f of WBM.matches()){hit.add(f.p);for(let d=dirOf(f.p);d;d=dirOf(d))dirs.add(d);}
    for(const r of el.querySelectorAll('.row'))r.classList.toggle('wbm-miss',!(r.dataset.kind==='d'?dirs:hit).has(r.dataset.p));}};
WBM.mask=function(){const out=[],seen=new Set(),add=g=>{if(g&&!seen.has(g)){seen.add(g);out.push(g);}};
  for(const f of WBM.matches())add(HIT_AT.get(f.p)||TWIG_OF.get(f.p));
  if(WB.state.spotlight&&HOVER){const h=HOVER,leaf=h.t==='l',tp=leaf?dirOf(h.p):h.p;
    for(const g of HITS)if(g.t==='b'&&WBM.under(tp,g.p))add(g);
    if(leaf){add(h);add(TWIG_OF.get(h.p));}
    else if(h.t==='g'){add(h);for(const f of h.files)add(HIT_AT.get(f.p));}
    else for(const g of HITS)if(WBM.under(g.t==='l'?dirOf(g.p):g.p,tp))add(g);}
  return out;};
WBM.draw=function(){const wrap=WBM.wrap();if(!wrap)return;
  wrap.classList.toggle('wbm-searching',!!WBM.q);
  if(!WBM.on()){if(WBM.over){WBM.over.remove();WBM.over=null;}return;}
  if(!WBM.over){WBM.over=document.createElement('canvas');WBM.over.id='wbm-over';wrap.insertBefore(WBM.over,cv.nextSibling);}
  const o=WBM.over,x=o.getContext('2d');
  if(o.width!==cv.width||o.height!==cv.height){o.width=cv.width;o.height=cv.height;}
  o.style.left=cv.offsetLeft+'px';o.style.top=cv.offsetTop+'px';o.style.width=cv.offsetWidth+'px';o.style.height=cv.offsetHeight+'px';
  x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,o.width,o.height);
  const dimmed=wrap.classList.contains('listing')||!!WBM.q,mask=dimmed?WBM.mask():[];
  if(mask.length){x.setTransform(DPR*VIEW.s,0,0,DPR*VIEW.s,DPR*VIEW.x,DPR*VIEW.y);x.fillStyle=x.strokeStyle='#000';x.lineCap='round';
    for(const g of mask){x.beginPath();
      if(g.t==='l'){x.arc(g.x,g.y,g.r*2.6+2,0,TAU);x.fill();x.beginPath();x.moveTo(g.ax,g.ay);x.lineTo(g.px,g.py);x.lineWidth=4;x.stroke();}
      else{x.moveTo(g.x1,g.y1);if(g.bz)x.quadraticCurveTo(g.bz.cx,g.bz.cy,g.x2,g.y2);else x.lineTo(g.x2,g.y2);x.lineWidth=g.w+8;x.stroke();}}
    x.setTransform(1,0,0,1,0,0);x.globalCompositeOperation='source-in';x.drawImage(cv,0,0);x.globalCompositeOperation='source-over';}
  if(WB.state.tether&&HOVER&&treelist.mounted){const row=treelist.el.querySelector('.row.hl');
    if(row){const cr=cv.getBoundingClientRect(),er=treelist.el.getBoundingClientRect(),nr=(row.querySelector('.fig')||row).getBoundingClientRect();
      if(nr.bottom>er.top&&nr.top<er.bottom){const a=anchorOf(HOVER),x1=nr.right+6-cr.left,y1=(nr.top+nr.bottom)/2-cr.top,x2=a.x-cr.left,y2=a.y-cr.top,k=Math.max(40,Math.abs(x2-x1)*0.45);
        x.setTransform(DPR,0,0,DPR,0,0);x.strokeStyle=x.fillStyle=CC.accent;x.lineWidth=1.25;x.globalAlpha=0.85;
        x.beginPath();x.moveTo(x1,y1);x.bezierCurveTo(x1+k,y1,x2-k,y2,x2,y2);x.stroke();
        x.beginPath();x.arc(x1,y1,2.2,0,TAU);x.fill();x.globalAlpha=1;}}}};
WBM.search=function(v){WBM.q=String(v||'').trim().toLowerCase();
  if(WBM.q){if(!WBM.saved)WBM.saved=new Set(treelist.expanded);const open=new Set(WBM.saved);
    for(const f of WBM.matches().slice(0,300))for(let d=dirOf(f.p);d;d=dirOf(d))open.add(d);treelist.expanded=open;}
  else if(WBM.saved){treelist.expanded=WBM.saved;WBM.saved=null;}
  if(WBM.box){const n=WBM.q?WBM.matches().length:0;WBM.box.querySelector('output').textContent=WBM.q?n+' of '+DATA.files.length:'';}
  treelist.render();paint();};
WB.wb.search=function(v){
  if(v&&!WBM.box){const b=WBM.box=document.createElement('label');b.className='wbm-search';
    b.innerHTML='<span>find</span><input type="search" id="wbm-q" placeholder="file or path" autocomplete="off" spellcheck="false"><output for="wbm-q" aria-live="polite"></output>';
    const row=document.querySelector('.crumbrow');row.insertBefore(b,document.getElementById('treelist-toggle'));
    const input=b.querySelector('input');
    input.addEventListener('input',()=>WBM.search(input.value));
    input.addEventListener('keydown',e=>{if(e.key==='Escape'){input.value='';WBM.search('');}
      else if(e.key==='Enter'){const f=WBM.matches()[0];if(f)hostLight(f.p);}});}
  else if(!v&&WBM.box){WBM.search('');WBM.box.remove();WBM.box=null;}};
const WBM_RENDER=treelist.render;
treelist.render=function(){WBM_RENDER.call(treelist);if(WB.state.rowLeaf||WBM.q)WBM.rows();};
const WBM_PAINT=paint;
paint=function(){WBM_PAINT();if(WBM.on()||WBM.over)WBM.draw();};
const WBM_HOVER=hover;
hover=function(g,px,py){WBM_HOVER(g,px,py);if(WBM.on())WBM.draw();};
document.addEventListener('scroll',e=>{if(WB.state.tether&&treelist.mounted&&e.target===treelist.el)WBM.draw();},true);
