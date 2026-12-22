/* ---------- name the numbers: put names on tags saved with just a player number, and fix single tags ---------- */
function nmGame(){const f=pickFix('liveF');return f&&liveDoc(f.id)}
function nmSuggest(m,side,num){if(m.oneoff){const r=((m.roster||{})[side]||[]).find(q=>String(q.num)===String(num));return r&&r.name||''}
  if(side==='us'){const p=T.players.find(q=>String(q.num||'')===String(num));return p?p.name:''}return''}
function nmOpen(){const m=nmGame();if(!m)return;
  const sides=[['us',m.teams[0].name],['them',m.teams[1].name]].map(([side,tm])=>{const c={};m.ev.forEach(e=>{if(e.tm===tm&&e.pl&&e.pl.startsWith('#'))c[e.pl.slice(1)]=(c[e.pl.slice(1)]||0)+1});
    return{side,tm,nums:Object.keys(c).sort((a,b)=>+a-+b).map(n=>({n,c:c[n],sug:nmSuggest(m,side,n)}))}});
  const any=sides.some(s=>s.nums.length);let i=0;
  modal(`<h3>Name the numbers</h3><p class="small muted" style="margin:-6px 0 12px">Type a name beside a number and every tag for that number gets the name: summaries, player cards, the scouting file and exports. Leave a box empty to keep the number.</p>
   ${any?sides.map(s=>s.nums.length?`<div class="lsec">${esc(s.tm)}</div><div class="nmrows">${s.nums.map(q=>{const id='nm'+(i++);return`<label class="nmrow" for="${id}"><b>No. ${esc(q.n)}</b><span class="small muted">${q.c} tag${q.c===1?'':'s'}</span></label><input id="${id}" data-side="${s.side}" data-num="${esc(q.n)}" value="${esc(q.sug)}" placeholder="Name" autocomplete="off">`}).join('')}</div>`:'').join('')
     :'<p>Every tag in this game already has a name, or no players were tagged.</p>'}
   <p class="small muted" style="margin:12px 0 0">Need to change just one tag? <button type="button" class="lnkb" data-a="tagsOpen">Go through the tags one by one</button></p>
   <div class="acts">${any?'<button type="button" class="btn" data-a="nmSave">Save names</button>':''}<span class="sp"></span><button type="button" class="btn ghost" data-a="closeM">${any?'Cancel':'Close'}</button></div>`)}
function nmSave(){const m0=nmGame();if(!m0)return;const m=JSON.parse(JSON.stringify(m0)),tm={us:m.teams[0].name,them:m.teams[1].name};let n=0;
  document.querySelectorAll('#mdl input[data-num]').forEach(inp=>{const name=inp.value.trim().replace(/^#/,''),side=inp.dataset.side,num=inp.dataset.num;if(!name)return;
    m.ev.forEach(e=>{if(e.tm===tm[side]&&e.pl==='#'+num){e.pl=name;e.pnum=num;n++}});
    if(m.oneoff){m.roster=m.roster||{};const r=m.roster[side]=m.roster[side]||[];const q=r.find(x=>String(x.num)===num);if(q){if(!q.name)q.name=name}else r.push({num,name})}});
  liveSave(m,true);closeM();S.pairFlash=n?`Named ${n} tag${n===1?'':'s'}.`:'No names were typed, so nothing changed.';render()}
/* one tag at a time */
const tgLab=e=>e.k==='shot'?(OUTL[e.o]||'Shot')+srcTag(e):e.k==='ko'?(isStick()?'Puck-out ':'Kickout ')+(e.win===e.tm?'won':'lost'):(LEV[e.k]||[ELAB[e.k]||e.k])[0];
function tagsOpen(){const m=nmGame();if(!m)return;const list=m.ev.map((e,i)=>({e,i})).sort((a,b)=>perOf(a.e).localeCompare(perOf(b.e))||(a.e.t||0)-(b.e.t||0));
  modal(`<h3>Tags in this game</h3><p class="small muted" style="margin:-6px 0 10px">Tap a tag to change who it’s for.</p>
   <div class="tglist">${list.length?list.map(({e,i})=>`<button type="button" class="tgrow" data-a="tagEdit" data-id="${i}"><span class="small muted">${esc(tLab(perOf(e),e.t))}</span><span><b>${esc(tgLab(e))}</b> · ${esc(e.tm)}</span><span class="${e.pl?'':'muted'}">${esc(e.pl?plTxt(e.pl):'No player')}</span></button>`).join(''):'<p class="muted">Nothing tagged yet.</p>'}</div>
   <div class="acts"><span class="sp"></span><button type="button" class="btn ghost" data-a="closeM">Done</button></div>`,true)}
function tagEdit(i){const m=nmGame(),e=m&&m.ev[+i];if(!e)return;const side=e.tm===m.teams[0].name?'us':'them';
  const known=new Set();m.ev.forEach(x=>{if(x.tm===e.tm&&x.pl)known.add(x.pl)});
  if(m.oneoff)((m.roster||{})[side]||[]).forEach(r=>{if(r.name)known.add(r.name);else if(r.num)known.add('#'+r.num)});else if(side==='us')T.players.forEach(p=>known.add(p.name));
  const opts=[...known].sort((a,b)=>(a.startsWith('#')?1:0)-(b.startsWith('#')?1:0)||(a.startsWith('#')?+a.slice(1)-+b.slice(1):a.localeCompare(b)));
  modal(`<h3>${esc(tgLab(e))} · ${esc(e.tm)}</h3><p class="small muted" style="margin:-6px 0 12px">${esc(tLab(perOf(e),e.t))}. Now: <b>${esc(e.pl?plTxt(e.pl):'No player')}</b></p>
   <label class="small" for="tgpick"><b>Who was it?</b></label><select id="tgpick" style="width:100%;margin:6px 0 10px"><option value="">No player</option>${opts.map(o=>`<option value="${esc(o)}" ${o===e.pl?'selected':''}>${esc(plTxt(o))}</option>`).join('')}</select>
   <label class="small" for="tgnew"><b>Or type a name or number</b></label><input id="tgnew" placeholder="e.g. Seán Murphy or 14" autocomplete="off" style="width:100%;margin-top:6px">
   <div class="acts"><button type="button" class="btn" data-a="tagSave" data-id="${+i}">Save</button><button type="button" class="btn ghost" data-a="tagsOpen">Back to the list</button><span class="sp"></span><button type="button" class="btn ghost" data-a="closeM">Cancel</button></div>`)}
function tagSave(i){const m0=nmGame();if(!m0||!m0.ev[+i])return;const m=JSON.parse(JSON.stringify(m0)),e=m.ev[+i],t=($('#tgnew')||{}).value||'',pick=($('#tgpick')||{}).value||'';
  const v=t.trim()?(/^#?\d{1,2}$/.test(t.trim())?'#'+t.trim().replace('#',''):t.trim()):pick;e.pl=v;if(!v||v.startsWith('#'))delete e.pnum;
  liveSave(m,true);render();tagsOpen()}
Object.assign(A,{nmOpen,nmSave,tagsOpen,tagEdit:i=>tagEdit(i),tagSave:i=>tagSave(i)});
