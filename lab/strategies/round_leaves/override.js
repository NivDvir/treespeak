drawLeaf = function(b,g){const f=g.f,s=f.s,len=g.len,halfW=g.wid/2,authored=f.kind==='authored';
  const grow=authored&&(f.ln>(f.ln0||0)||(f.ln0||0)===0),base=authored?(grow?CC.A:CC[s]):CC[s],dark=darken(base,0.58);
  const dim=leafDim(f),w1=!authored?1:(s==='F'?0.8:1.2),stale=authored&&s!=='F'&&age(f)>86400&&(f.ln0||0)>0;
  const blade=pad=>{b.beginPath();b.ellipse(len/2,0,len/2+pad,halfW+pad,0,0,TAU);};
  b.save();b.globalAlpha=stale?0.55:1;b.strokeStyle=dark;b.lineWidth=w1;
  b.beginPath();b.moveTo(g.ax,g.ay);b.lineTo(g.px,g.py);b.stroke();
  b.translate(g.px,g.py);b.rotate(g.ang);
  blade(0);if(!dim){b.fillStyle=base;b.fill();}b.lineWidth=dim?w1:1;b.stroke();
  b.beginPath();b.moveTo(0,0);b.lineTo(len,0);b.lineWidth=1;b.stroke();
  if(authored&&(f.ln||0)>WARN_LINES){blade(0);b.lineWidth=2;b.strokeStyle=CC.D;b.stroke();}
  if(g.hotspot){b.setLineDash([2.2,2.2]);b.lineWidth=1.2;b.strokeStyle=CC.U;blade(2);b.stroke();b.setLineDash([]);}
  b.restore();};
relayout();
