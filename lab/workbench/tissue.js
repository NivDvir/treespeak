// The Tissue realm: the code is the plant's own material, not a label on it. A leaf's veins are its file's
// nesting (a block is a vein, a block inside it a veinlet), its cells are its lines, a limb's fibres are the
// files it carries, and a changed file's fibre runs coloured from its leaf to the trunk. Everything the product
// says about a file stays: brand colours and mark as the blade's pigment, state as its margin, role as its
// shape. Off by default, and off means drawBase is the product's own (2026-11-24)
const WBT={outline:(typeof WB_OUTLINE==='object'&&WB_OUTLINE)||null,asked:false,base:drawBase,LX:-0.55,LY:-0.83,CELL:4,GREEN:'#6aa04a',PALE:'#f2efdc'};
WBT.rgb=h=>{const n=parseInt(h.slice(1),16);return [(n>>16)&255,(n>>8)&255,n&255];};
WBT.tone=function(h,f,a){const c=WBT.rgb(h).map(v=>Math.round(f<=1?v*f:v+(255-v)*Math.min(1,f-1)));
  return 'rgba('+c[0]+','+c[1]+','+c[2]+','+(a===undefined?1:a)+')';};
WBT.live=()=>WB.state.corpus==='live'&&WBT.outline;
// without the file's text (a corpus snapshot) the veins are a function of its line count alone
WBT.veins=function(f){const o=WBT.live()&&WBT.outline[f.p];if(o)return o;
  const n=Math.max(1,f.ln||1),c=Math.max(2,Math.min(14,Math.round(Math.sqrt(n)/1.5))),bl=[];
  for(let i=0;i<c;i++)bl.push([Math.round(n*i/c),Math.round(n/c),[]]);return [n,bl];};
WBT.blade=function(g,px,py){if(!px&&!py&&g.bp)return g.bp;const p=new Path2D(),bd=badgeOf(g.f);p.beginPath=()=>{};
  if(bd)bladePath(p,bd,g,g.len,g.wid/2,px||0,py||0);else leafPath(p,g,g.len,g.wid/2,px||0,py||0);if(!px&&!py)g.bp=p;return p;};
WBT.pigment=function(f){const authored=f.kind==='authored',grow=authored&&(f.ln>(f.ln0||0)||(f.ln0||0)===0),bd=badgeOf(f);
  if(WB.state.tissuePigment==='brand'&&bd)return bd.bg;
  return blend(CC[grow?'A':f.s]||CC.F,WBT.GREEN,f.s==='F'&&!grow?0.38:0.5);};
// the brand's letters or mark as variegation: the product's mark is sampled cell by cell, and a cell inside it takes
// its pigment, so the mark is made of the blade's own cells and has their edges, under the veins and the light
WBT.markInk=function(b,g,bd,len,halfW,z){const poly=!!bd.blade,iface=!poly&&roleOf(g.f).role==='interface';
  const cx=poly?len*0.42:len*0.47,cy=iface?halfW*0.5:0,across=iface?halfW*0.8:halfW*1.5,side=Math.min(len,halfW*2);
  if(bd.mark==='snakes'){const r=Math.max(0.6,halfW*0.2);b.fillStyle='#fff';b.beginPath();b.arc(cx,iface?cy:-halfW*0.45,r,0,TAU);b.fill();
    if(!iface){b.fillStyle=bd.bg;b.beginPath();b.arc(cx,halfW*0.45,r,0,TAU);b.fill();}return true;}
  if(bd.mark){const ms=poly?side*0.8:Math.min(across,len*0.5);if(ms*z<4)return false;b.translate(cx,cy);b.rotate(poly?-Math.PI/2:-g.ang);drawMark(b,bd,ms);return true;}
  if(!bd.text)return false;
  const n=bd.text.length,px=poly?Math.min(side*0.7,side*0.62/Math.max(1,n*0.55)):Math.min(across,len*0.5/(n*0.6));if(px*z<5.5)return false;
  b.translate(cx,cy);if(poly){b.rotate(-Math.PI/2);if(Math.sin(g.ang)<0)b.rotate(Math.PI);}else if(Math.cos(g.ang)<0)b.rotate(Math.PI);
  b.fillStyle=bd.fg;b.font='bold '+px.toFixed(1)+'px system-ui,-apple-system,sans-serif';b.textAlign='center';b.textBaseline='middle';b.fillText(bd.text,0,0);return true;};
// a cell's corners are worked out only when the cell is drawn (2026-11-25)
WBT.hexes=function(len,hw,s,fn){const dx=s*1.732,dy=s*1.5;
  const v=(x,y)=>{const kx=Math.round(x/s*4),ky=Math.round(y/s*4),j=s*0.6;return [x+(hash(kx+','+ky)-0.5)*j,y+(hash(ky+';'+kx)-0.5)*j];};
  for(let r=0,y=-hw;y<=hw+dy;y+=dy,r++)for(let x=(r%2?dx/2:0);x<=len+dx;x+=dx){const cx=x,cy=y;
    fn(x,y,()=>{const pts=[];for(let k=0;k<6;k++){const a=Math.PI/3*k+Math.PI/6;pts.push(v(cx+s*Math.cos(a),cy+s*Math.sin(a)));}return pts;});}};
WBT.grain=(len,hw,n)=>Math.sqrt(len*hw*1.5/Math.min(Math.max(n,12),2500)/2.6);
// the cells a leaf's mark is made of are worked out once per file and size, and kept across redraws, so a
// relayout after a day's work samples only the leaves that changed (2026-11-25)
WBT.marks=new Map();
WBT.mark=function(b,g,bd,len,hw,n,K){const f=g.f,key=[f.p,len,g.wid,g.ang,hw,n,K,DPR,bd.text,bd.mark,bd.bg,bd.fg,bd.half,!!bd.blade,roleOf(f).role,CC.dark].join('|');
  let e=WBT.marks.get(f.p);if(!e||e.key!==key){e={key,cells:WBT.markCells(g,bd,len,hw,n,K)};WBT.marks.set(f.p,e);}
  if(!e.cells)return;
  for(const [pts,col] of e.cells){b.fillStyle=col;b.beginPath();pts.forEach((q,k)=>k?b.lineTo(q[0],q[1]):b.moveTo(q[0],q[1]));b.closePath();b.fill();}};
WBT.markCells=function(g,bd,len,hw,n,K){const s=Math.min(WBT.grain(len,hw,n),len/52),R=Math.min(2.2/s,300/len),HW=g.wid;
  const o=WBT.pad||(WBT.pad=document.createElement('canvas')),w=Math.max(2,Math.ceil(len*R)),h=Math.max(2,Math.ceil(2*HW*R));
  o.width=w;o.height=h;const c=o.getContext('2d',{willReadFrequently:true});c.setTransform(R,0,0,R,0,HW*R);
  if(!WBT.markInk(c,g,bd,len,g.wid/2,K/DPR))return null;
  const d=c.getImageData(0,0,w,h).data,out=[];
  WBT.hexes(len,hw,s,(x,y,corners)=>{const px=Math.round(x*R),py=Math.round((y+HW)*R);if(px<0||py<0||px>=w||py>=h)return;
    const i=(py*w+px)*4,al=d[i+3];if(al<70)return;
    out.push([corners(),'rgba('+d[i]+','+d[i+1]+','+d[i+2]+','+(0.3+0.4*hash(g.f.p+px+','+py)).toFixed(2)+')']);});
  return out;};
WBT.veinCol=function(f,pig){const t=techOf(f),own=t&&brandOf(t.name);
  if(WB.state.tissuePigment==='brand'||!own)return blend(pig,WBT.PALE,0.55);
  return blend(own,WBT.PALE,leafDim(f)?0.68:0.42);};
WBT.counts=function(){const m=new Map(),at=d=>{let e=m.get(d);if(!e){e={n:0,ch:[]};m.set(d,e);}return e;};
  for(const f of DATA.files){if(f.kind!=='authored')continue;
    for(let d=dirOf(f.p);;d=dirOf(d)){const e=at(d);e.n++;if(f.s!=='F')e.ch.push(f.s);if(!d)break;}}
  return m;};
WBT.wood=function(g){const c=blend(woodOf(g.tech),CC.wood,0.62);return g.hot?c:blend(c,CC.dark?'#5a5750':'#cdbfa8',0.38);};
// a limb leaves its parent along the parent's own line and bends to its place, so a fork is a curve and not a
// corner; the ends stay where the layout put them, and the leaves on a limb move with it (2026-11-24)
WBT.MANIFEST=/^(package\.json|requirements[\w.-]*\.txt|pyproject\.toml|setup\.py|Pipfile|go\.mod|Cargo\.toml|Gemfile|pom\.xml|build\.gradle(\.kts)?|composer\.json|Package\.swift|mix\.exs|pubspec\.yaml)$/;
WBT.pt=(g,t)=>{const u=1-t,c=g.bz;return [u*u*g.x1+2*u*t*c.cx+t*t*g.x2,u*u*g.y1+2*u*t*c.cy+t*t*g.y2];};
WBT.bend=function(segs,leaves){if(HITS.bent)return;HITS.bent=true;
  const key=(x,y)=>Math.round(x*8)+','+Math.round(y*8),ends=new Map();for(const g of segs)ends.set(key(g.x2,g.y2),g);
  const solve=g=>{if(g.bz)return g.bz;const dx=g.x2-g.x1,dy=g.y2-g.y1,L=Math.hypot(dx,dy)||1,par=ends.get(key(g.x1,g.y1));
    g.bz={cx:g.x1+dx/2,cy:g.y1+dy/2};
    if(par&&par!==g){const pb=solve(par);let tx=par.x2-pb.cx,ty=par.y2-pb.cy;const tl=Math.hypot(tx,ty)||1;tx/=tl;ty/=tl;
      const k=0.46*Math.max(0,(tx*dx+ty*dy)/L);if(k>0)g.bz={cx:g.x1+tx*L*k,cy:g.y1+ty*L*k};}
    else g.orphan=true;
    return g.bz;};
  for(const g of segs)solve(g);
  for(const g of segs){const par=ends.get(key(g.x1,g.y1));if(par&&par!==g)par.kid=Math.max(par.kid||0,g.w);}
  const root=segs.filter(g=>g.orphan&&g.t==='b').sort((p,q)=>q.w-p.w)[0];if(root)root.root=true;
  const C=WBT.CELL,grid=new Map(),cell=(i,j)=>i*65536+j;
  segs.forEach((g,n)=>{if(g.x1===g.x2&&g.y1===g.y2)return;
    for(let i=Math.floor((Math.min(g.x1,g.x2)-1.5)/C);i<=Math.floor((Math.max(g.x1,g.x2)+1.5)/C);i++)
      for(let j=Math.floor((Math.min(g.y1,g.y2)-1.5)/C);j<=Math.floor((Math.max(g.y1,g.y2)+1.5)/C);j++){const k=cell(i,j),a=grid.get(k);if(a)a.push(n);else grid.set(k,[n]);}});
  for(const l of leaves){let best=null,bd=1.5,bt=0;
    for(const n of grid.get(cell(Math.floor(l.ax/C),Math.floor(l.ay/C)))||[]){const g=segs[n],dx=g.x2-g.x1,dy=g.y2-g.y1,L=dx*dx+dy*dy;
      const t=Math.max(0,Math.min(1,((l.ax-g.x1)*dx+(l.ay-g.y1)*dy)/L)),d=Math.hypot(l.ax-g.x1-t*dx,l.ay-g.y1-t*dy);if(d<bd){bd=d;best=g;bt=t;}}
    if(!best)continue;const q=WBT.pt(best,bt),ox=q[0]-(best.x1+bt*(best.x2-best.x1)),oy=q[1]-(best.y1+bt*(best.y2-best.y1));
    l.ax+=ox;l.px+=ox;l.x+=ox;l.ay+=oy;l.py+=oy;l.y+=oy;}};
WBT.rail=function(g,N){if(g.rl&&g.rl.length===N+1)return g.rl;const out=[],c=g.bz;g.rl=out;
  for(let i=0;i<=N;i++){const t=i/N,u=1-t,q=WBT.pt(g,t);let tx=2*u*(c.cx-g.x1)+2*t*(g.x2-c.cx),ty=2*u*(c.cy-g.y1)+2*t*(g.y2-c.cy);const tl=Math.hypot(tx,ty)||1;
    const flare=g.root?1+0.8*Math.pow(Math.max(0,1-t/0.15),2.2):1,we=g.kid?Math.min(g.w2,g.kid):g.w2,v=Math.max(0,(t-0.55)/0.45),sm=v*v*(3-2*v);
    out.push([q[0],q[1],-ty/tl,tx/tl,((g.w+(g.w2-g.w)*t)*(1-sm)+we*sm)/2*flare]);}
  return out;};
WBT.limb=function(p,g,r){p.moveTo(r[0][0]+r[0][2]*r[0][4],r[0][1]+r[0][3]*r[0][4]);
  for(const q of r)p.lineTo(q[0]+q[2]*q[4],q[1]+q[3]*q[4]);
  for(let i=r.length-1;i>=0;i--){const q=r[i];p.lineTo(q[0]-q[2]*q[4],q[1]-q[3]*q[4]);}p.closePath();
  const e=r[r.length-1];p.moveTo(e[0]+e[4],e[1]);p.arc(e[0],e[1],e[4],0,TAU,true);
};
WBT.seg=function(b,g,K,cnt){const {nx,ny}=segGeom(g),wm=Math.max(g.w,g.w2),mx=(g.x1+g.x2)/2,my=(g.y1+g.y2)/2;
  const lit=(nx*WBT.LX+ny*WBT.LY)>=0?1:-1,c=WBT.wood(g);
  if(wm*K<1.6){b.strokeStyle=WBT.tone(c,0.9);b.lineWidth=wm;b.beginPath();b.moveTo(g.x1,g.y1);b.quadraticCurveTo(g.bz.cx,g.bz.cy,g.x2,g.y2);b.stroke();return;}
  const wg=g.root?wm*1.8:wm,gr=b.createLinearGradient(mx+nx*wg*lit,my+ny*wg*lit,mx-nx*wg*lit,my-ny*wg*lit);
  gr.addColorStop(0,WBT.tone(c,1.3));gr.addColorStop(0.3,WBT.tone(c,1.08));gr.addColorStop(0.72,WBT.tone(c,0.74));gr.addColorStop(1,WBT.tone(c,0.9));
  const r=WBT.rail(g,g.root?28:14);b.fillStyle=gr;b.beginPath();WBT.limb(b,g,r);b.fill();
  if(!WB.state.tissueFibers||wm*K<3)return;
  const e=g.t==='g'?{n:g.files.length,ch:g.files.filter(f=>f.s!=='F').map(f=>f.s)}:(cnt.get(g.p)||{n:1,ch:[]});
  const n=Math.max(2,Math.min(e.n,Math.floor(wm*K/1.1),72)),key=g.k||g.p,pos=[];
  for(let i=0;i<n;i++)pos.push(((i+0.5)/n-0.5)*0.88+(hash(key+':'+i)-0.5)*0.4/n);
  const line=u=>{r.forEach((q,i)=>{const x=q[0]+q[2]*q[4]*2*u,y=q[1]+q[3]*q[4]*2*u;i?b.lineTo(x,y):b.moveTo(x,y);});};
  b.lineWidth=Math.max(0.35/K,wm/n*0.3);
  b.strokeStyle=WBT.tone(c,1.5,0.3);b.beginPath();for(let i=0;i<n;i+=2)line(pos[i]);b.stroke();
  b.strokeStyle=WBT.tone(c,0.5,0.28);b.beginPath();for(let i=1;i<n;i+=2)line(pos[i]);b.stroke();
  const live=e.ch.length?Math.max(1,Math.min(n,Math.round(e.ch.length*n/e.n))):0;
  b.lineWidth=Math.max(0.8/K,wm/n*0.5);
  for(let j=0;j<live;j++){const i=Math.floor((j+0.5)*n/live),s=e.ch[Math.floor(j*e.ch.length/live)];
    b.strokeStyle=WBT.tone(blend(CC[s]||CC.M,WBT.GREEN,0.25),1,0.85);b.beginPath();line(pos[i]);b.stroke();}};
// a root is a manifest, what the repository draws on; its reach grows with the manifest's lines, and a changed one
// carries its state's colour along its spine
WBT.roots=function(R){if(!R)return [];const w=R.w,out=[];
  const fs=DATA.files.filter(f=>f.s!=='D'&&f.kind==='authored'&&WBT.MANIFEST.test(baseName(f.p))).sort((a,c)=>a.p<c.p?-1:1).slice(0,8);
  fs.forEach((f,i)=>{const sd=i%2?1:-1,rank=Math.floor(i/2),a=0.2+0.1*rank+0.12*hash(f.p),len=w*(1.3+Math.min(1.7,Math.sqrt(f.ln||1)/8))*(1-0.13*rank),h0=w*Math.max(0.1,0.2-0.035*rank);
    const x0=R.x1+sd*w*0.62,y0=R.y1-w*0.22,x2=x0+sd*Math.cos(a)*len,y2=y0+Math.sin(a)*len,cx=x0+sd*len*0.5,cy=y0-w*0.06+len*0.05*(hash(f.p+'r')-0.5),pts=[];
    for(let k=0;k<=12;k++){const t=k/12,u=1-t,x=u*u*x0+2*u*t*cx+t*t*x2,y=u*u*y0+2*u*t*cy+t*t*y2;let tx=2*u*(cx-x0)+2*t*(x2-cx),ty=2*u*(cy-y0)+2*t*(y2-cy);const tl=Math.hypot(tx,ty)||1;
      pts.push([x,y,-ty/tl,tx/tl,h0*Math.pow(1-t,0.75)+0.2]);}
    out.push({f,pts});});
  return out;};
WBT.rootPath=function(p,pts){pts.forEach((q,i)=>{const x=q[0]+q[2]*q[4],y=q[1]+q[3]*q[4];i?p.lineTo(x,y):p.moveTo(x,y);});
  for(let i=pts.length-1;i>=0;i--){const q=pts[i];p.lineTo(q[0]-q[2]*q[4],q[1]-q[3]*q[4]);}p.closePath();};
WBT.cells=function(b,len,hw,n,pig,K){b.beginPath();
  WBT.hexes(len,hw,WBT.grain(len,hw,n),(x,y,corners)=>{corners().forEach((q,k)=>k?b.lineTo(q[0],q[1]):b.moveTo(q[0],q[1]));b.closePath();});
  b.strokeStyle=WBT.tone(pig,0.62,0.17);b.lineWidth=0.45/K;b.stroke();};
WBT.leaf=function(b,g,K,seen){const f=g.f,len=g.len,bd=badgeOf(f),hw=bd&&!bd.blade?g.wid:g.wid/2,authored=f.kind==='authored';
  const brand=WB.state.tissuePigment==='brand'&&bd,s=f.s,grow=authored&&(f.ln>(f.ln0||0)||(f.ln0||0)===0),dim=leafDim(f);
  const stale=WB.state.staleDim&&authored&&s!=='F'&&age(f)>86400&&(f.ln0||0)>0;
  const pig=authored?WBT.pigment(f):(CC.dark?'#6f746a':'#cfd3c4'),vein=WBT.veinCol(f,pig),px=seen?len*K:0,blade=WBT.blade(g);
  const cs=Math.cos(g.ang),sn=Math.sin(g.ang),lit=(-sn*WBT.LX+cs*WBT.LY)>=0?1:-1,w0=len*0.034;
  b.save();b.globalAlpha=(authored?1:0.5)*(brand&&dim?0.58:1)*(stale?0.75:1);b.lineCap='round';
  b.strokeStyle=WBT.tone(vein,0.92);b.lineWidth=Math.max(0.5/K,w0*0.5);b.beginPath();b.moveTo(g.ax,g.ay);b.lineTo(g.px,g.py);b.stroke();
  b.translate(g.px,g.py);b.rotate(g.ang);
  if(b.globalAlpha<1){const al=b.globalAlpha;b.globalAlpha=1;b.fillStyle=CC.dark?'#2a2c2e':'#f1efe8';b.fill(blade);b.globalAlpha=al;}
  b.fillStyle=pig;b.fill(blade);
  b.save();b.clip(blade);
  if(brand&&bd.half&&!(!bd.blade&&roleOf(f).role==='interface')){b.fillStyle=bd.half;b.fillRect(0,bd.blade?-len:0,len,len);}
  const gr=b.createLinearGradient(0,lit*hw,0,-lit*hw);
  gr.addColorStop(0,'rgba(255,255,255,0.2)');gr.addColorStop(0.47,'rgba(255,255,255,0.04)');gr.addColorStop(0.53,'rgba(0,0,0,0.17)');gr.addColorStop(1,'rgba(0,0,0,0.05)');
  b.fillStyle=gr;b.fillRect(-2,-hw*2,len+4,hw*4);
  if(brand&&authored&&px>=10)WBT.mark(b,g,bd,len,hw,WBT.veins(f)[0],K);
  const tip=b.createLinearGradient(0,0,len,0);tip.addColorStop(0.3,'rgba(255,255,215,0)');tip.addColorStop(1,'rgba(255,255,215,0.14)');
  b.fillStyle=tip;b.fillRect(-2,-hw*2,len+4,hw*4);
  if(px>=10){const o=WBT.veins(f),n=o[0],bl=o[1],maxL=bl.reduce((m,k)=>Math.max(m,k[1]),1);
    const prof=u=>Math.pow(Math.sin(Math.PI*Math.min(1,Math.max(0,u))),0.75)*hw;
    if(px>=150&&WB.state.tissueCells)WBT.cells(b,len,hw,n,pig,K);
    const ox=(0.55*cs+0.83*sn)*0.5/K,oy=(-0.55*sn+0.83*cs)*0.5/K,strokes=[];
    const twig=(x0,y0,tx,ty,L0,kids,span,start,w,depth)=>{if(depth>(px>=150?2:1))return;
      kids.forEach((c,j)=>{const q=Math.min(0.92,Math.max(0.12,(c[0]-start)/span)),sd=j%2?1:-1,a=0.8*sd;
        const dx=tx*Math.cos(a)-ty*Math.sin(a),dy=tx*Math.sin(a)+ty*Math.cos(a),L=L0*(0.12+0.2*Math.sqrt(c[1]/span));
        const x=x0+tx*L0*q,y=y0+ty*L0*q;strokes.push([x,y,x+dx*L*0.5+tx*L*0.2,y+dy*L*0.5+ty*L*0.2,x+dx*L,y+dy*L,w*0.55]);
        twig(x,y,dx,dy,L,c[2],c[1],c[0],w*0.55,depth+1);});};
    bl.forEach((k,i)=>{const t=0.06+0.84*k[0]/n,x0=t*len,sd=i%2?1:-1,fr=0.45+0.55*Math.sqrt(k[1]/maxL),r=prof(t+0.12)*fr;
      const ex=x0+r*0.75+len*0.03,ey=sd*r*0.95,w=len*(0.004+0.007*Math.sqrt(k[1]/maxL));
      strokes.push([x0,0,x0+r*0.2,sd*r*0.62,ex,ey,w]);
      if(px>=70){const L=Math.hypot(ex-x0,ey)||1;twig(x0,0,(ex-x0)/L,ey/L,L,k[2],k[1],k[0],w,1);}});
    for(const pass of [0,1]){b.strokeStyle=pass?vein:WBT.tone(pig,0.6,0.4);
      for(const s of strokes){b.lineWidth=Math.max(0.3/K,s[6]);b.beginPath();const a=pass?0:ox,c=pass?0:oy;
        b.moveTo(s[0]+a,s[1]+c);b.quadraticCurveTo(s[2]+a,s[3]+c,s[4]+a,s[5]+c);b.stroke();}}}
  b.fillStyle=vein;b.beginPath();b.moveTo(0,-w0/2);b.lineTo(len*0.97,0);b.lineTo(0,w0/2);b.closePath();b.fill();
  b.save();b.translate(len*0.45,lit*hw*0.42);b.scale(1,Math.max(0.05,hw*0.24/(len*0.32)));
  const sp=b.createRadialGradient(0,0,0,0,0,len*0.32);sp.addColorStop(0,'rgba(255,255,255,0.26)');sp.addColorStop(1,'rgba(255,255,255,0)');
  b.fillStyle=sp;b.fillRect(-len,-len*8,len*2,len*16);b.restore();
  b.restore();
  if(brand&&bd.blade&&authored&&len>=12&&roleOf(f).role==='test'){b.strokeStyle=vein;b.lineWidth=Math.max(1,len*0.06);b.beginPath();b.moveTo(len*0.7,hw*0.05);b.lineTo(len*0.78,hw*0.35);b.lineTo(len*0.92,-hw*0.15);b.stroke();}
  if(authored&&!dim){b.strokeStyle=grow?CC.A:CC[s];b.lineWidth=Math.max(1/K,len*0.045);}
  else{b.strokeStyle=WBT.tone(pig,0.66,0.7);b.lineWidth=Math.max(0.4/K,len*0.012);}
  b.stroke(blade);
  if(authored&&(f.ln||0)>WARN_LINES){b.strokeStyle=WBT.tone(blend(CC.D,'#8a5a2b',0.45),1,0.85);b.lineWidth=Math.max(0.8/K,len*0.02);b.stroke(WBT.blade(g,1.2,0.8));}
  if(g.hotspot&&WB.state.hotspotDashes){b.strokeStyle=CC.U;b.lineWidth=Math.max(1.2/K,len*0.035);b.setLineDash([0,Math.max(2.4/K,len*0.085)]);b.stroke(WBT.blade(g,3,2));b.setLineDash([]);}
  b.restore();};
WBT.draw=function(b){const m=b.getTransform(),K=Math.hypot(m.a,m.b),cw=b.canvas.width,ch=b.canvas.height;
  const segs=HITS.filter(g=>g.t==='b'||g.t==='g').sort((p,q)=>q.w-p.w),leaves=HITS.filter(g=>g.t==='l').sort((p,q)=>q.len-p.len);
  WBT.bend(segs,leaves);const R=segs.find(g=>g.root),roots=WBT.roots(R),sil=new Path2D();
  for(const g of segs)WBT.limb(sil,g,WBT.rail(g,g.root?28:14));
  for(const r of roots)WBT.rootPath(sil,r.pts);
  for(const g of leaves)sil.addPath(WBT.blade(g),new DOMMatrix().translate(g.px,g.py).rotate(g.ang*180/Math.PI));
  if(R){b.save();b.translate(R.x1,R.y1+R.w*0.25);b.scale(1,0.13);const gd=b.createRadialGradient(0,0,0,0,0,R.w*7);
    gd.addColorStop(0,CC.dark?'rgba(0,0,0,0.55)':'rgba(72,60,44,0.34)');gd.addColorStop(1,'rgba(72,60,44,0)');b.fillStyle=gd;b.fillRect(-R.w*7,-R.w*7,R.w*14,R.w*14);b.restore();}
  const OFF=cw*12;b.save();b.shadowColor=CC.dark?'rgba(0,0,0,0.5)':'rgba(72,60,44,0.3)';b.shadowBlur=7*K;b.shadowOffsetX=OFF+4*K;b.shadowOffsetY=6*K;
  b.translate(-OFF/K,0);b.fill(sil);b.restore();
  b.lineCap='round';b.lineJoin='round';const cnt=WBT.counts();
  for(const r of roots){const c=WBT.wood(R),a=r.pts[0],z=r.pts[r.pts.length-1],gr=b.createLinearGradient(0,a[1]-R.w*0.4,0,z[1]+R.w*0.3);
    gr.addColorStop(0,WBT.tone(c,1.22));gr.addColorStop(1,WBT.tone(c,0.72));b.fillStyle=gr;b.beginPath();WBT.rootPath(b,r.pts);b.fill();
    if(r.f.s!=='F'){b.strokeStyle=WBT.tone(blend(CC[r.f.s]||CC.M,WBT.GREEN,0.25),1,0.85);b.lineWidth=Math.max(0.8/K,R.w*0.04);b.beginPath();r.pts.forEach((q,i)=>i?b.lineTo(q[0],q[1]):b.moveTo(q[0],q[1]));b.stroke();}}
  for(const g of segs)WBT.seg(b,g,K,cnt);
  for(const g of leaves){const x=m.a*g.x+m.c*g.y+m.e,y=m.b*g.x+m.d*g.y+m.f,r=g.len*K,
      out=(Math.hypot(g.x-g.ax,g.y-g.ay)+g.wid+g.len*0.1+4)*K+4;
    if(x<-out||y<-out||x>cw+out||y>ch+out)continue;WBT.leaf(b,g,K,x>-r&&y>-r&&x<cw+r&&y<ch+r);}};
const WBT_SEGD=segd;
segd=function(mx,my,g){if(!g.bz)return WBT_SEGD(mx,my,g);let d=1e9,p=[g.x1,g.y1];
  for(let i=1;i<=8;i++){const q=WBT.pt(g,i/8),dx=q[0]-p[0],dy=q[1]-p[1],L=dx*dx+dy*dy,t=L?Math.max(0,Math.min(1,((mx-p[0])*dx+(my-p[1])*dy)/L)):0;
    d=Math.min(d,Math.hypot(mx-p[0]-t*dx,my-p[1]-t*dy));p=q;}return d;};
drawBase=function(b){return WB.state.tissue?WBT.draw(b):WBT.base(b);};
WB.wb.tissue=function(v){
  WB.rule('tissue',v?'#cv{background:radial-gradient(120% 95% at 30% 16%,#ffffff 0%,#f6f4ee 46%,#e6e2d8 100%)}'+
    ':root[data-theme="dark"] #cv{background:radial-gradient(120% 95% at 30% 16%,#3b3e40 0%,#27292b 50%,#17181a 100%)}':'');
  if(v&&!WBT.outline&&!WBT.asked&&location.protocol!=='file:'){WBT.asked=true;
    fetch('outline').then(r=>r.json()).then(o=>{WBT.outline=o;WB.queue();}).catch(()=>{});}};
