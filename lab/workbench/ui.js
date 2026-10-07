(function(){
const wb=document.getElementById('wb'),esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const slot=n=>wb.querySelector('.wb-slot[data-slot="'+n+'"]');
const dec=a=>{const s=String(a.step);return s.indexOf('.')<0?0:s.length-s.indexOf('.')-1;};
const shown=(a,v)=>a.step!==undefined?(+v).toFixed(dec(a)):String(v);
function row(a){const id='wb-'+a.id,lab='<span>'+esc(a.label||a.id)+'</span>';
  if(a.type==='bool')return '<label class="wb-row wb-bool" for="'+id+'"><input type="checkbox" id="'+id+'" data-id="'+a.id+'"'+(WB.state[a.id]?' checked':'')+'>'+lab+'</label>';
  if(a.type==='color')return '<label class="wb-row wb-color" for="'+id+'">'+lab+'<input type="color" id="'+id+'" data-id="'+a.id+'" value="'+esc(WB.state[a.id])+'"><output for="'+id+'">'+esc(WB.state[a.id])+'</output></label>';
  if(a.options)return '<label class="wb-row" for="'+id+'">'+lab+'<select id="'+id+'" data-id="'+a.id+'">'+a.options.map(o=>'<option value="'+esc(o)+'"'+(o===WB.state[a.id]?' selected':'')+'>'+esc((a.text&&a.text[o])||o)+'</option>').join('')+'</select></label>';
  return '<label class="wb-row" for="'+id+'">'+lab+'<output for="'+id+'">'+shown(a,WB.state[a.id])+'</output>'+
    '<input type="range" id="'+id+'" data-id="'+a.id+'" min="'+a.min+'" max="'+a.max+'" step="'+a.step+'" value="'+WB.state[a.id]+'"></label>';}
for(const r of WB_REALMS){const fs=document.createElement('fieldset');fs.className='wb-bar';fs.dataset.realm=r.id;
  fs.innerHTML='<legend>'+esc(r.title)+'</legend><div class="wb-rows">'+r.args.map(row).join('')+'</div>';
  slot(r.slot).appendChild(fs);}
const bar=document.createElement('fieldset');bar.className='wb-bar wb-recipebar';
bar.innerHTML='<legend>Recipe</legend><div class="wb-rows">'+
 '<button type="button" class="pill" data-act="reset">Reset</button>'+
 '<button type="button" class="pill" data-act="copy">Copy recipe</button>'+
 '<button type="button" class="pill" data-act="apply">Apply recipe</button>'+
 '<button type="button" class="pill" data-act="bare" aria-pressed="false">Hide toolbars</button>'+
 '<span class="wb-badge" id="wb-badge" aria-live="polite">nothing changed</span></div>'+
 '<label class="wb-recipelab" for="wb-recipe">recipe JSON</label>'+
 '<textarea class="wb-recipe" id="wb-recipe" rows="3" spellcheck="false"></textarea>';
slot('bottom').appendChild(bar);
const show=document.createElement('button');show.type='button';show.className='pill wb-show';show.textContent='toolbars';
show.setAttribute('data-act','bare');show.setAttribute('aria-pressed','false');show.setAttribute('aria-label','show toolbars');wb.appendChild(show);
const box=document.getElementById('wb-recipe'),badge=document.getElementById('wb-badge');
const note=document.createElement('p');note.className='wb-note';
(wb.querySelector('[data-realm="corpus"] .wb-rows')||slot('top')).appendChild(note);
function shape(){const e=WB.index[WB.state.corpus];
  note.textContent=e?[e.note,e.files+' files',e.dirs+' dirs',e.depth+' deep',e.limbs+' limbs',
    'fan-out '+e.fanout,'top limb '+Math.round(e.concentration*100)+'% of lines','@'+e.commit].join(' · '):'';}
// A redraw the bench does not need is a redraw the product never did: relayout is not a fixed
// point on a dense tree, so one spare pass makes the two canvases differ. The backing store says
// what the last pass actually drew at, so ask it rather than the box (2026-09-14).
const drawnAt=()=>{const b=cv.getBoundingClientRect(),r=devicePixelRatio||1;
  return Math.abs(cv.width/r-b.width)<0.5&&Math.abs(cv.height/r-b.height)<0.5;};
function bare(on){wb.classList.toggle('bare',on);document.body.classList.toggle('wb-bare',on);
  for(const b of wb.querySelectorAll('[data-act="bare"]'))b.setAttribute('aria-pressed',String(on));
  if(!drawnAt())WB.queue();}
if(location.hash==='#bare')bare(true);
WB.onchange=()=>{const n=WB.touched.size;badge.textContent=n?n+(n===1?' change':' changes'):'nothing changed';};
WB.onsync=()=>{for(const el of wb.querySelectorAll('[data-id]')){const a=WB.args[el.dataset.id],v=WB.state[el.dataset.id];
    if(el.type==='checkbox')el.checked=!!v;else el.value=v;
    const o=el.parentNode.querySelector('output');if(o)o.textContent=a.type==='color'?v:shown(a,v);}
  shape();WB.onchange();};
wb.addEventListener('input',e=>{const el=e.target.closest('[data-id]');if(!el)return;
  const a=WB.args[el.dataset.id];WB.set(a.id,el.type==='checkbox'?el.checked:el.value);
  const o=el.parentNode.querySelector('output');if(o)o.textContent=a.type==='color'?WB.state[a.id]:shown(a,WB.state[a.id]);});
wb.addEventListener('click',e=>{const b=e.target.closest('[data-act]');if(!b)return;const act=b.dataset.act;
  if(act==='reset'){WB.reset();box.value='';}
  else if(act==='copy'){box.value=JSON.stringify(WB.recipe(),null,1);
    if(navigator.clipboard)navigator.clipboard.writeText(box.value).catch(()=>{});}
  else if(act==='apply'){try{WB.applyRecipe(JSON.parse(box.value||'{}'));}catch(err){badge.textContent='bad JSON: '+err.message;}}
  else if(act==='bare')bare(!wb.classList.contains('bare'));});
shape();WB.onchange();
})();
