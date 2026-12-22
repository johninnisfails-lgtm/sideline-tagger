/* ---------- substitutions: a Sub button for either team; Sideline View keeps its own team's subs in Minutes played ---------- */
const subOwnMins=m=>typeof A.mnSub==='function'&&!m.oneoff;   /* Sideline View and the club apps: own team's subs go through Minutes played */
const subTxt=e=>`${plTxt(e.on)} on for ${plTxt(e.off)}${e.kind==='blood'?' (blood sub)':e.kind==='back'?' (blood sub over)':''}`;
const chipPl=id=>!id?'':id.startsWith('#')?id:id.startsWith('~')?id.slice(1):((P(id)||{}).name||id);
function chipNum(id,m,side){if(id.startsWith('#'))return+id.slice(1);if(id.startsWith('~')){const r=((m.roster||{})[side]||[]).find(q=>q.name===id.slice(1));return r&&r.num?+r.num:0}const p=P(id);return p&&p.num?+p.num:0}
function subEvents(m,tm){return(m.ev||[]).filter(e=>e.k==='sub'&&(!tm||e.tm===tm)).sort((a,b)=>perOf(a).localeCompare(perOf(b))||(a.t||0)-(b.t||0)||(a.at||0)-(b.at||0))}
/* who is on the pitch for one team, from the subs made with the Sub button (numbers 1–15 start unless the team list says otherwise) */
function subState(m,tm){const on=new Set(),off=new Set(),came=new Set();subEvents(m,tm).forEach(e=>{if(e.off){on.delete(e.off);off.add(e.off)}if(e.on){on.add(e.on);off.delete(e.on);came.add(e.on)}});return{on,off,came}}
function subOpenBlood(m,tm){const open=[];subEvents(m,tm).forEach(e=>{if(e.kind==='blood')open.push(e);else if(e.kind==='back'){const i=open.findIndex(x=>x.on===e.off&&x.off===e.on);if(i>=0)open.splice(i,1)}});return open[open.length-1]||null}
/* SV: own team from Minutes played */
function subMinsLog(f){const d=f&&(T.minutes||[]).find(x=>x.id===f.id);return d?(d.log||[]).filter(l=>l.on||l.off).map(l=>({mins:true,t:l.t,kind:l.kind==='red'?'red':l.kind,on:l.on?((P(l.on)||{}).name||''):'',off:l.off?((P(l.off)||{}).name||''):''})):[]}
function subBar(m,side){const tm=side==='us'?m.teams[0].name:m.teams[1].name;
  if(side==='us'&&subOwnMins(m))return `<div class="subbar"><button type="button" class="btn ghost subb" data-a="subOpen">${SUBI}<span>Sub</span></button><span class="small muted">Your subs are kept in Minutes played, below.</span></div>`;
  const l=subEvents(m,tm),last=l[l.length-1],bl=subOpenBlood(m,tm);
  return `<div class="subbar"><button type="button" class="btn ghost subb" data-a="subOpen">${SUBI}<span>Sub</span></button>${bl?`<button type="button" class="btn ghost subb" data-a="subBack">Blood sub over</button>`:''}<span class="small muted">${last?esc(tLab(perOf(last),last.t)+' · '+subTxt(last)):'Numbers 1–15 start. Make a sub to bring on 16 and up.'}</span></div>`}
const SUBI='<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 4v14M3 14l4 4 4-4M17 20V6M13 10l4-4 4 4"/></svg>';
/* after drawing: add buttons for players who came on, grey out players who went off */
function subChips(){const f=view()==='live'&&pickFix('liveF'),m=f&&liveDoc(f.id),box=document.querySelector('.ltag .pchips');if(!m||!box)return;
  const side=S.lt||'us',tm=side==='us'?m.teams[0].name:m.teams[1].name;
  if(side==='us'&&subOwnMins(m)){const d=(T.minutes||[]).find(x=>x.id===f.id);if(!d)return;const on=new Set(Object.entries(d.pl).filter(([,p])=>p.stints&&p.stints.length&&p.stints[p.stints.length-1][1]==null).map(([id])=>id));box.querySelectorAll('.pchip[data-id]').forEach(b=>{const id=b.dataset.id;if(!on.has(id)&&d.pl[id])b.classList.add('bench')});return}
  const st=subState(m,tm),have=new Set();box.querySelectorAll('.pchip[data-id]').forEach(b=>{const id=b.dataset.id,pl=chipPl(id);have.add(pl);const n=chipNum(id,m,side);
    if(st.off.has(pl)&&!st.on.has(pl))b.classList.add('bench','subbed');else if(!st.on.has(pl)&&n>15)b.classList.add('bench')});
  [...st.on].filter(pl=>!have.has(pl)).forEach(pl=>{const b=document.createElement('button');b.type='button';const id=pl.startsWith('#')?pl:m.oneoff?'~'+pl:((T.players.find(p=>p.name===pl)||{}).id||pl);
    b.className='pchip came'+(S.lpl===id?' on':'');b.dataset.a='lpl';b.dataset.id=id;b.title=pl;b.textContent=pl.startsWith('#')?pl.slice(1):surname(pl);box.appendChild(b)})}
const _renderS=render;render=function(){_renderS();try{subChips()}catch(e){}};
function subOpen(){const f=pickFix('liveF'),m=f&&liveDoc(f.id);if(!m)return;const side=S.lt||'us',tm=side==='us'?m.teams[0].name:m.teams[1].name;
  if(side==='us'&&subOwnMins(m)){if(!(T.minutes||[]).some(x=>x.id===f.id))A.mnLive();A.mnSub();return}
  const chips=[...document.querySelectorAll('.ltag .pchip[data-id]')].map(b=>({pl:chipPl(b.dataset.id),bench:b.classList.contains('bench')}));
  const onNow=[...new Set(chips.filter(c=>!c.bench).map(c=>c.pl))],bench=[...new Set(chips.filter(c=>c.bench).map(c=>c.pl))].filter(pl=>!onNow.includes(pl));
  const opt=(l,sel)=>l.map(pl=>`<option value="${esc(pl)}">${esc(plTxt(pl))}</option>`).join('');
  const tb=k=>`<button type="button" class="ltab ${k===side?'on':''}" data-a="subTeam" data-id="${k}" aria-pressed="${k===side}">${esc(k==='us'?m.teams[0].name:m.teams[1].name)}</button>`;
  modal(`<h3>Make a sub</h3><p class="small muted" style="margin:-6px 0 10px">${esc(tLab(curHalf(m),clockSecs(m)))}</p><div class="ltabs" style="margin-bottom:12px">${tb('us')}${tb('them')}</div>
   <div class="grid g2" style="gap:12px"><div><label class="small" for="suboff"><b>Coming off</b></label><select id="suboff" style="width:100%;margin-top:6px"><option value="">Choose…</option>${opt(onNow)}</select><input id="suboff2" placeholder="Or type a number or name" autocomplete="off" style="width:100%;margin-top:6px"></div>
   <div><label class="small" for="subon"><b>Going on</b></label><select id="subon" style="width:100%;margin-top:6px"><option value="">Choose…</option>${opt(bench)}</select><input id="subon2" placeholder="e.g. 22 or a name" autocomplete="off" style="width:100%;margin-top:6px"></div></div>
   <fieldset class="subk"><legend class="small"><b>Type</b></legend><label><input type="radio" name="subk" value="sub" checked> Substitution</label><label><input type="radio" name="subk" value="blood"> Blood sub</label></fieldset>
   <p class="small" id="submsg" role="status" style="margin:6px 0 0"></p>
   <div class="acts"><button type="button" class="btn" data-a="subSave">Make the sub</button><span class="sp"></span><button type="button" class="btn ghost" data-a="closeM">Cancel</button></div>`)}
const subVal=(a,b)=>{const t=(($(b)||{}).value||'').trim();if(t)return/^#?\d{1,2}$/.test(t)?'#'+t.replace('#',''):t;return($(a)||{}).value||''};
function subAdd(m0,e){const m=JSON.parse(JSON.stringify(m0)),c=m.clock||{};m.ev.push({k:'sub',t:clockSecs(m),per:String(c.half||1),at:Date.now(),...vidStamp(),...e});liveSave(m);return m}
function subSave(){const f=pickFix('liveF'),m=f&&liveDoc(f.id);if(!m)return;const side=S.lt||'us',tm=side==='us'?m.teams[0].name:m.teams[1].name;
  const off=subVal('#suboff','#suboff2'),on=subVal('#subon','#subon2'),kind=(document.querySelector('input[name=subk]:checked')||{}).value||'sub';
  if(!on||!off){const el=$('#submsg');if(el)el.textContent='Choose who’s coming off and who’s going on.';return}
  if(on===off){const el=$('#submsg');if(el)el.textContent='That’s the same player twice.';return}
  subAdd(m,{tm,off,on,kind});closeM();S.ltoast={txt:`Sub · ${tm} · ${plTxt(on)} on for ${plTxt(off)}`,at:Date.now()};render()}
function subBack(){const f=pickFix('liveF'),m=f&&liveDoc(f.id);if(!m)return;const side=S.lt||'us',tm=side==='us'?m.teams[0].name:m.teams[1].name,b=subOpenBlood(m,tm);if(!b)return;
  subAdd(m,{tm,off:b.on,on:b.off,kind:'back'});render()}
/* timeline for summaries: both teams, with Sideline View's own subs from Minutes played */
function subList(m,f,pers){const out=[];subEvents(m).filter(e=>!pers||pers.includes(perOf(e))).forEach(e=>out.push({tm:e.tm,lab:tLab(perOf(e),e.t),txt:subTxt(e)}));
  if(subOwnMins(m)&&(!pers||pers.length>1))subMinsLog(f).forEach(l=>out.push({tm:m.teams[0].name,lab:Math.round(l.t)+'′',txt:l.kind==='red'?`${plTxt(l.off)} sent off`:!l.off?`${plTxt(l.on)} came on`:!l.on?`${plTxt(l.off)} went off`:`${plTxt(l.on)} on for ${plTxt(l.off)}${l.kind==='blood'?' (blood sub)':''}`}));return out}
function subCard(f,m,pers){const l=subList(m,f,pers);if(!l.length)return'';const col=tm=>{const x=l.filter(s=>s.tm===tm);return `<div><div class="small" style="font-weight:700;margin-bottom:4px">${esc(tm)}</div>${x.length?x.map(s=>`<div class="small" style="padding:4px 0;border-top:1px solid var(--line)"><span class="muted" style="display:inline-block;min-width:4.2em">${esc(s.lab)}</span>${esc(s.txt)}</div>`).join(''):'<div class="small muted">No subs</div>'}</div>`};
  return `<div class="card"><h3>Substitutions</h3><div class="grid g2" style="gap:14px">${col(m.teams[0].name)}${col(m.teams[1].name)}</div></div>`}
/* when a player came on or went off, for player cards and the spreadsheet */
function subTimes(m,tm,pl){let on='',off='';subEvents(m,tm).forEach(e=>{if(e.on===pl&&!on)on=tLab(perOf(e),e.t);if(e.off===pl)off=tLab(perOf(e),e.t)});return{on,off}}
function subNote(m,tm,pl){if(!pl)return'';const s=subTimes(m,tm,pl);return s.on&&s.off?`On ${s.on}, off ${s.off}`:s.on?`Came on ${s.on}`:s.off?`Went off ${s.off}`:''}
Object.assign(A,{subOpen,subSave,subBack,subTeam:k=>{S.lt=k;S.lpl='';closeM();render();subOpen()}});

/* scouting file: who they bring off the bench, and what those players did after coming on */
function scoutSubCard(key){const by={};let n=0;(S.scAll||[]).forEach(({m})=>{const me=m.teams.find(t=>slug(t.name)===key);if(!me)return;const l=subEvents(m,me.name).filter(e=>e.kind!=='back');if(!l.length)return;n++;
  l.forEach(e=>{const q=by[e.on]=by[e.on]||{pl:e.on,n:0,times:[],g:0,p:0};q.n++;q.times.push(tLab(perOf(e),e.t));
    m.ev.forEach(x=>{if(x.k==='shot'&&x.tm===me.name&&x.pl===e.on&&PTS[x.o]&&(perOf(x)>perOf(e)||(perOf(x)===perOf(e)&&(x.t||0)>=(e.t||0)))){if(x.o==='goal')q.g++;else q.p+=PTS[x.o]}})})});
  const rows=Object.values(by).sort((a,b)=>(b.g*3+b.p)-(a.g*3+a.p)||b.n-a.n);if(!rows.length)return'';
  return `<div class="card" style="margin-top:16px"><h3 style="font-size:24px">Off the bench</h3><p class="small muted" style="margin:2px 0 8px">Players they brought on, from ${n} game${n===1?'':'s'} with subs tagged.</p><div class="scroll"><table><thead><tr><th>Player</th><th class="n">Times on</th><th>Came on</th><th class="n">Scored after</th></tr></thead><tbody>${rows.map(q=>`<tr><td><b>${esc(plTxt(q.pl))}</b></td><td class="n">${q.n}</td><td class="small">${esc(q.times.join(', '))}</td><td class="n">${q.g||q.p?q.g+'-'+q.p:'—'}</td></tr>`).join('')}</tbody></table></div></div>`}
