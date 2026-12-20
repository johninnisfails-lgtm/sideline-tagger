# ---------------------------------------------------------------- several teams on one phone, stored in IndexedDB
# (runs after tagger_steps.py; uses rep() and cut())

# nav: a Teams page after Club settings, using the people icon
nav_start = H.index('<nav id="nav"'); nav_end = H.index('</nav>', nav_start)
club_a = re.search(r'<a href="#club">.*?</a>', H[nav_start:nav_end]).group(0)
TEAMS_ICON = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="3.2"/><path d="M3.5 19c.6-3 2.8-4.8 5.5-4.8s4.9 1.8 5.5 4.8"/><path d="M16 11.5a2.6 2.6 0 1 0 0-5.2M18 19c-.3-1.9-1.2-3.3-2.6-4.1"/></svg>'
rep(club_a, club_a + '<a href="#teams">' + TEAMS_ICON + '<span>Teams</span></a>')

# header: a Teams button where the sync status used to be
rep('<div class="sync" id="sync">Saved on this phone</div>', '<div class="sync" id="sync"><a class="tsw" href="#teams" aria-label="Switch team"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 4L3 8l4 4M3 8h14M17 20l4-4-4-4M21 16H7"/></svg><span>Teams</span></a></div>')
rep('.btn:disabled{opacity:.45;cursor:default}', '''.btn:disabled{opacity:.45;cursor:default}
.tsw{display:inline-flex;align-items:center;gap:6px;color:#fff;text-decoration:none;border:1.5px solid rgba(255,255,255,.55);border-radius:999px;padding:6px 12px;font-weight:600;font-size:14px;min-height:36px}.tsw:hover{background:rgba(255,255,255,.1)}
.tdot{flex:none;width:46px;height:46px;border-radius:50%;display:grid;place-items:center;color:#fff;font:800 22px "Barlow Condensed",sans-serif;box-shadow:0 0 0 2px var(--line)}''')
rep("function status(t){$('#sync').textContent=t;S.note=t}", "function status(t){S.note=t;try{if(mode!=='wait')render()}catch(e){}}")

# storage: IndexedDB, one record per team, and saves that never revert a later change
rep("const COLS=['players','fixtures','matches','oppteams','videos','results','settings'];\nconst LSKEY='svtagger-data';", "const COLS=['players','fixtures','matches','oppteams','videos','results','settings'];")
cut('function persistLocal(){', '\nfunction save(col,obj){', r'''/* storage: IndexedDB (falls back to localStorage), one record per team plus the team list */
const IDB={db:null};let TEAMS={cur:'',list:[]},kvQ=Promise.resolve();
function idbOpen(){return new Promise(res=>{try{const r=indexedDB.open('svtagger',1);r.onupgradeneeded=()=>r.result.createObjectStore('kv');r.onsuccess=()=>{IDB.db=r.result;res(true)};r.onerror=()=>res(false)}catch(e){res(false)}})}
function kvGet(k){if(!IDB.db){try{return Promise.resolve(JSON.parse(localStorage.getItem('svt:'+k)||'null'))}catch(e){return Promise.resolve(null)}}
  return new Promise(res=>{try{const q=IDB.db.transaction('kv').objectStore('kv').get(k);q.onsuccess=()=>res(q.result??null);q.onerror=()=>res(null)}catch(e){res(null)}})}
function kvSet(k,v){const val=JSON.parse(JSON.stringify(v));kvQ=kvQ.then(()=>new Promise(res=>{
  if(!IDB.db){try{localStorage.setItem('svt:'+k,JSON.stringify(val))}catch(e){status('This phone is out of storage space. Download a backup, then delete old games or teams.')}res();return}
  try{const tx=IDB.db.transaction('kv','readwrite');tx.objectStore('kv').put(val,k);tx.oncomplete=()=>res();tx.onerror=tx.onabort=()=>{status('A change couldn’t be saved on this phone. Download a backup now.');res()}}catch(e){res()}}));return kvQ}
function kvDel(k){kvQ=kvQ.then(()=>new Promise(res=>{if(!IDB.db){try{localStorage.removeItem('svt:'+k)}catch(e){}res();return}
  try{const tx=IDB.db.transaction('kv','readwrite');tx.objectStore('kv').delete(k);tx.oncomplete=tx.onerror=tx.onabort=()=>res()}catch(e){res()}}));return kvQ}
const curData=()=>{const o={};COLS.forEach(c=>o[c]=T[c]);return o};
function teamStats(t,d){const st=(d.settings||[]).find(x=>x.id==='club')||{},lv=(d.matches||[]).filter(m=>m.live&&(m.ev||[]).length);
  Object.assign(t,{name:(st.name||'').trim(),team:(st.team||'').trim(),c1:st.c1||'#0a6a38',games:lv.length,players:(d.players||[]).length,last:lv.reduce((a,m)=>(m.date||'')>a?m.date:a,'')})}
function persistLocal(){if(!TEAMS.cur)return;const d=curData();kvSet('data:'+TEAMS.cur,d);const t=TEAMS.list.find(x=>x.id===TEAMS.cur);if(t){teamStats(t,d);kvSet('teams',TEAMS)}}
function flushPending(){Object.keys(timers).forEach(k=>{clearTimeout(timers[k]);const o=pending[k];delete timers[k];delete pending[k];if(o)save(k.split('/')[0],o)})}
document.addEventListener('visibilitychange',()=>{if(document.hidden)flushPending()});addEventListener('pagehide',()=>flushPending());''')
rep("  if(col==='matches'){mrawPut(obj)}else{const i=T[col].findIndex(x=>x.id===obj.id);i>=0?T[col][i]=obj:T[col].push(obj)}\n  if(mode!=='db'){persistLocal();render();return}",
    "  if(col==='matches'){mrawPut(obj)}else{const i=T[col].findIndex(x=>x.id===obj.id);i>=0?T[col][i]=obj:T[col].push(obj)}\n  if(mode!=='db'){const k=col+'/'+obj.id;clearTimeout(timers[k]);delete timers[k];delete pending[k];persistLocal();render();return}")
cut('async function init(){', '\n/* ---------- derived ---------- */', r'''async function init(){
  await idbOpen();let tm=await kvGet('teams');
  if(!tm||!Array.isArray(tm.list)||!tm.list.length){const id=uid();let old=null;try{old=JSON.parse(localStorage.getItem('svtagger-data')||'null')}catch(e){}
    tm={cur:id,list:[{id,name:'',team:'',c1:'#0a6a38',created:Date.now()}]};if(old){teamStats(tm.list[0],old);await kvSet('data:'+id,old)}
    TEAMS=tm;await kvSet('teams',TEAMS);if(old){try{localStorage.removeItem('svtagger-data')}catch(e){}}}
  else TEAMS=tm;
  if(!TEAMS.list.some(t=>t.id===TEAMS.cur))TEAMS.cur=TEAMS.list[0].id;
  await teamLoad(TEAMS.cur);mode='local';S.setLoaded=true;render();
  try{if(navigator.storage&&navigator.storage.persist)navigator.storage.persist()}catch(e){}
  if('serviceWorker' in navigator&&/^https?:$/.test(location.protocol))navigator.serviceWorker.register('sw.js').catch(()=>{});
}
async function teamLoad(id){const j=await kvGet('data:'+id)||{};COLS.forEach(c=>T[c]=Array.isArray(j[c])?j[c]:[]);T.mraw=null;T.matches=mergeM(T.matches)}
const tLabel=t=>[t.name,t.team].filter(Boolean).join(' ')||'New team (not set up yet)';
const curTeam=()=>TEAMS.list.find(t=>t.id===TEAMS.cur)||{};
async function teamSwitch(id,to){if(!TEAMS.list.some(t=>t.id===id))return;if(id!==TEAMS.cur){flushPending();try{if(S.voice)vStop()}catch(e){}await kvQ;
    TEAMS.cur=id;await kvSet('teams',TEAMS);await teamLoad(id);
    Object.assign(S,{liveF:null,lpl:'',lsum:'',lplace:false,ltoast:null,lsnap:null,ateam:'own',svSel:{},q:'',cf:null,cflash:'',bimp:null,bflash:'',aflash:'',xflash:'',svflash:'',sqflash:'',imp:[],lt:'us',vv:null});closeM()}
  if(location.hash==='#'+(to||'live'))render();else location.hash=to||'live'}
async function teamAdd(){flushPending();await kvQ;const id=uid();TEAMS.list.push({id,name:'',team:'',c1:'#0a6a38',created:Date.now()});await kvSet('data:'+id,{});await kvSet('teams',TEAMS);await teamSwitch(id,'club')}
async function teamDel(id){const i=TEAMS.list.findIndex(t=>t.id===id);if(i<0)return;const was=tLabel(TEAMS.list[i]);
  if(id===TEAMS.cur){Object.keys(timers).forEach(k=>{clearTimeout(timers[k]);delete timers[k];delete pending[k]})}else flushPending();await kvQ;
  TEAMS.list.splice(i,1);await kvDel('data:'+id);
  if(!TEAMS.list.length){const nid=uid();TEAMS.list.push({id:nid,name:'',team:'',c1:'#0a6a38',created:Date.now()});await kvSet('data:'+nid,{})}
  if(id===TEAMS.cur){TEAMS.cur=TEAMS.list[0].id;await kvSet('teams',TEAMS);await teamLoad(TEAMS.cur);
    Object.assign(S,{liveF:null,lpl:'',lsum:'',ateam:'own',svSel:{},cf:null,bimp:null});S.tflash=was+' was deleted. Now on '+tLabel(curTeam())+'.';if(location.hash==='#teams')render();else location.hash='teams'}
  else{await kvSet('teams',TEAMS);S.tflash=was+' was deleted.';render()}}''')

# the Teams page
rep('/* ---------- install on the phone ---------- */', r'''V.teams=()=>{const list=[...TEAMS.list].sort((a,b)=>(a.id===TEAMS.cur?-1:b.id===TEAMS.cur?1:0)||tLabel(a).localeCompare(tLabel(b)));
  return `${S.tflash?`<div class="banner"><span>${esc(S.tflash)}</span><span class="sp" style="flex:1"></span><button class="btn ghost" data-a="tOk">OK</button></div>`:''}<div class="head"><h2>Teams · ${TEAMS.list.length}</h2><span class="sp"></span><button class="btn" data-a="teamAdd">Add a team</button></div>
  <p class="muted" style="margin:-6px 0 14px">Each team has its own club name, colours, squad, matches and analysis on this phone. Switch to a team before you tag its match.</p>
  <div class="grid g2">${list.map(t=>{const cur=t.id===TEAMS.cur;return `<div class="card" style="display:flex;gap:12px;align-items:flex-start;${cur?'box-shadow:inset 0 0 0 2px var(--g)':''}"><span class="tdot" style="background:${/^#[0-9a-f]{6}$/i.test(t.c1||'')?t.c1:'#0a6a38'}" aria-hidden="true">${esc((tLabel(t)[0]||'?').toUpperCase())}</span>
   <div style="flex:1;min-width:0"><b style="font-size:18px">${esc(tLabel(t))}</b>${cur?' <span class="chip s-ok">Current team</span>':''}<div class="small muted">${t.games||0} tagged game${t.games===1?'':'s'}${t.players?` · ${t.players} player${t.players===1?'':'s'}`:''}${t.last?' · last game '+fD(t.last):''}</div>
   <div class="acts" style="margin-top:10px">${cur?`<a class="btn ghost" href="#live">Tag a match</a><a class="btn ghost" href="#club">Club settings</a>`:`<button class="btn" data-a="teamSw" data-id="${esc(t.id)}">Switch to this team</button>`}<button class="btn danger" data-a="teamDel" data-id="${esc(t.id)}">Delete</button></div></div></div>`}).join('')}</div>
  <p class="small muted" style="margin-top:14px">Deleting a team removes its squad, matches and tags from this phone. Download a backup on the <a href="#data">Send &amp; backup</a> page first: it includes every team.</p>`};
/* ---------- install on the phone ---------- */''')
rep("const view=()=>{const h=location.hash.slice(1),v=VIEWS.includes(h)?h:'live';return S.setLoaded&&!CLUB.set&&v!=='data'?'club':v};",
    "const view=()=>{const h=location.hash.slice(1),v=VIEWS.includes(h)?h:'live';return S.setLoaded&&!CLUB.set&&v!=='data'&&v!=='teams'?'club':v};")
rep("const VIEWS=['live','fixtures','analysis','squad','club','data'];", "const VIEWS=['live','fixtures','analysis','squad','club','teams','data'];")
rep(" install:()=>installGo(),", ''' install:()=>installGo(),
 teamAdd:()=>teamAdd(),
 teamSw:id=>teamSwitch(id),
 teamDel:(id,b)=>{if(!b.dataset.armed){b.dataset.armed=1;b.textContent='Tap again to delete it';return}teamDel(id)},
 tOk:()=>{S.tflash='';render()},
 noteOk:()=>{S.note='';render()},''')
# storage problems show as a banner
rep("function noteBanner(){return (S.svflash?", "function noteBanner(){return (S.note?`<div class=\"banner\"><span>${esc(S.note)}</span><span class=\"sp\" style=\"flex:1\"></span><button class=\"btn ghost\" data-a=\"noteOk\">OK</button></div>`:'')+(S.svflash?")
# a new team's setup page
rep("${CLUB.set?'':`<div class=\"banner\"><span>Welcome! Add your club’s name, colour, crest and jerseys to get started. You can change any of this later under <b>Club settings</b>.</span></div>`}",
    "${CLUB.set?'':`<div class=\"banner\"><span>${TEAMS.list.length>1?'New team: add its club name, colour and crest. <a href=\"#teams\">Back to teams</a>':'Welcome! Add your club’s name, colour and crest to get started. You can change any of this later under <b>Club settings</b>. Tagging for several teams? Add them under <b>Teams</b>.'}</span></div>`}")
# the Send page says which team's games these are
rep('''<p class="muted" style="margin:4px 0 10px">Pick the games, then share the file with whoever runs your team’s Sideline View app. They import it on the Analysis page.</p>''',
    '''<p class="muted" style="margin:4px 0 10px">Pick the games, then share the file with whoever runs your team’s Sideline View app. They import it on the Analysis page.${TEAMS.list.length>1?` These are <b>${esc(tLabel(curTeam()))}</b>’s games. <a href="#teams">Switch team</a> to send another team’s.`:''}</p>''')
rep("<h3>Back up this phone ${tip('backup')}</h3><p class=\"muted\">Your squad, matches, tags and club settings as one file. <b>${cnt}</b> records right now.",
    "<h3>Back up this phone ${tip('backup')}</h3><p class=\"muted\">Every team on this phone, with its squad, matches, tags and club settings, as one file. ${TEAMS.list.length>1?`<b>${TEAMS.list.length}</b> teams; `:''}<b>${cnt}</b> records in this team.")

# backups: every team in one file
cut('async function doExport(){', 'function readBackup(txt,name){', r'''async function backupAll(){flushPending();await kvQ;const teams=[];
  for(const t of TEAMS.list){const d=t.id===TEAMS.cur?curData():(await kvGet('data:'+t.id)||{});teams.push({meta:{...t},data:JSON.parse(JSON.stringify(d))})}
  return{app:APPKEY,format:2,exported:new Date().toISOString(),cur:TEAMS.cur,teams}}
async function doExport(){const txt=JSON.stringify(await backupAll()),fn='Tagger backup '+today()+'.json',r=await xDownload(fn,txt,'application/json');
  S.bflash=r==='saved'||r==='zipped'?`Backup of ${TEAMS.list.length===1?'your team':'all '+TEAMS.list.length+' teams'} saved as ${fn}. Check your Downloads folder.`:r==='cancelled'?'Download cancelled.':'Downloads aren’t allowed here. Use Copy backup instead.';render()}
async function doCopy(){const txt=JSON.stringify(await backupAll());try{await navigator.clipboard.writeText(txt);S.bflash='Backup copied. Paste it into Import on another phone, or into a text file saved as .json.'}
  catch(e){S.bshow=txt;S.bflash='Copying isn’t allowed here. Select all the text in the box and copy it.'}render()}
''')
rep("${S.bshow?`<textarea class=\"bkt\" readonly aria-label=\"Backup text\">${esc(JSON.stringify(backupObj()))}</textarea>`:''}", "${S.bshow?`<textarea class=\"bkt\" readonly aria-label=\"Backup text\">${esc(S.bshow)}</textarea>`:''}")
cut("function readBackup(txt,name){let o;try{o=JSON.parse(txt)}catch(e){throw new Error('That isn’t a backup file. It couldn’t be read.')}", "\n  if(!o||typeof o!=='object'||!o.data", r'''const okDoc=x=>x&&typeof x==='object'&&!Array.isArray(x)&&typeof x.id==='string'&&x.id&&x.id.length<200&&!/[\/]/.test(x.id);
function readBackup(txt,name){let o;try{o=JSON.parse(txt)}catch(e){throw new Error('That isn’t a backup file. It couldn’t be read.')}
  if(o&&o.app===APPKEY&&o.kind==='games')throw new Error('That’s a file of games for Sideline View, not a backup. Import it in Sideline View with Import from Tagger.');
  if(o&&o.app===APPKEY&&Array.isArray(o.teams)){let n=0;const teams=o.teams.filter(t=>t&&t.meta&&typeof t.meta.id==='string'&&t.meta.id.length<100&&!/[\/]/.test(t.meta.id)&&t.data&&typeof t.data==='object').map(t=>{const docs={},counts={};
      COLS.forEach(c=>{const v=Array.isArray(t.data[c])?t.data[c].filter(okDoc):[];docs[c]=v;counts[c]=v.length;n+=v.length});return{meta:t.meta,docs,counts,live:docs.matches.filter(m=>m.live&&(m.ev||[]).length).length}});
    if(!teams.length||!n)throw new Error('That backup has no records in it.');
    return{multi:true,teams,n,name:name||'Pasted backup',exported:o.exported||''}}''')
cut('async function doImport(){const b=S.bimp;', 'const bflash=()=>', r'''async function doImport(){const b=S.bimp;if(!b||readOnly)return;S.bimp=null;S.bbusy=1;render();let n=0,added=0;
  if(b.multi){flushPending();await kvQ;
    for(const tb of b.teams){const id=tb.meta.id;let t=TEAMS.list.find(x=>x.id===id);if(!t){t={id,name:'',team:'',c1:'#0a6a38',created:Date.now()};TEAMS.list.push(t);added++}
      if(id===TEAMS.cur){for(const c of COLS)for(const d of tb.docs[c]){const ex=T[c].find(x=>x.id===d.id);if(ex&&JSON.stringify(ex)===JSON.stringify(d))continue;save(c,d);n++}}
      else{const cur=await kvGet('data:'+id)||{};for(const c of COLS){const arr=Array.isArray(cur[c])?cur[c]:[];for(const d of tb.docs[c]){const i=arr.findIndex(x=>x.id===d.id);if(i>=0){if(JSON.stringify(arr[i])===JSON.stringify(d))continue;arr[i]=d}else arr.push(d);n++}cur[c]=arr}
        await kvSet('data:'+id,cur);teamStats(t,cur)}}
    await kvSet('teams',TEAMS)}
  else for(const c of COLS)for(const d of b.docs[c]){const ex=T[c].find(x=>x.id===d.id);if(ex&&JSON.stringify(ex)===JSON.stringify(d))continue;save(c,d);n++}
  S.bbusy=0;S.bflash=n?`Imported ${n} record${n===1?'':'s'}${added?`, including ${added} new team${added===1?'':'s'}`:''}.`:'Nothing to import: everything in that file is already here.';render()}
''')
rep("     <div class=\"bkc\">${COLS.filter(c=>b.counts[c]).map(c=>`<span><b>${b.counts[c]}</b> ${esc(BLAB[c])}</span>`).join('')}</div>",
    "     ${b.multi?`<div class=\"bkc\">${b.teams.map(t=>`<span><b>${esc(tLabel(t.meta))}</b> ${t.live} game${t.live===1?'':'s'}${TEAMS.list.some(x=>x.id===t.meta.id)?'':' (new)'}</span>`).join('')}</div>`:`<div class=\"bkc\">${COLS.filter(c=>b.counts[c]).map(c=>`<span><b>${b.counts[c]}</b> ${esc(BLAB[c])}</span>`).join('')}</div>`}${b.multi?'':`<p class=\"small\">This goes into the current team, <b>${esc(tLabel(curTeam()))}</b>.</p>`}")
rep("function backupObj(){const data={};COLS.forEach(c=>data[c]=JSON.parse(JSON.stringify(T[c])));return{app:APPKEY,format:1,exported:new Date().toISOString(),data}}\n", '')
# first-time club setup: decide "first time" before saving, so it moves on to tagging
rep("cfSave:()=>{const f=S.cf;if(!f)return;", "cfSave:()=>{const f=S.cf;if(!f)return;S.cfFirst=!CLUB.set;")
rep("const first=!CLUB.set;S.cf=null;S.cflash=first?'':'Club settings saved.';if(first)location.hash='#live';render()},",
    "const first=S.cfFirst;S.cf=null;S.cflash=first?'':'Club settings saved.';if(first&&location.hash!=='#live')location.hash='#live';render()},")

# backups from Sideline View or a club's own app (Cork Minor, Aghada, ...) become a new team when this one is in use
rep("const curTeam=()=>TEAMS.list.find(t=>t.id===TEAMS.cur)||{};", "const curTeam=()=>TEAMS.list.find(t=>t.id===TEAMS.cur)||{};\nconst teamInUse=()=>CLUB.set||T.players.length>0||T.fixtures.length>0||T.matches.length>0;")
rep("${b.fromSV?'<p class=\"small\">This is a Sideline View backup. Only its squad, fixtures, opposition teams and club settings come in.</p>':''}",
    "${b.fromSV?`<p class=\"small\">This is a ${esc(b.fromName)} backup. Its squad, fixtures, opposition teams and club settings come in${teamInUse()?', as a new team on this phone':''}.</p>`:''}")
rep("${b.multi?'':`<p class=\"small\">This goes into the current team, <b>${esc(tLabel(curTeam()))}</b>.</p>`}", "${b.multi||(b.fromSV&&teamInUse())?'':`<p class=\"small\">This goes into the current team, <b>${esc(tLabel(curTeam()))}</b>.</p>`}")
rep("  else for(const c of COLS)for(const d of b.docs[c]){const ex=T[c].find(x=>x.id===d.id);if(ex&&JSON.stringify(ex)===JSON.stringify(d))continue;save(c,d);n++}\n  S.bbusy=0;",
    "  else if(b.fromSV&&teamInUse()){flushPending();await kvQ;const id=uid(),d={};COLS.forEach(c=>d[c]=b.docs[c]);const t={id,name:'',team:'',c1:'#0a6a38',created:Date.now()};teamStats(t,d);TEAMS.list.push(t);\n    await kvSet('data:'+id,d);await kvSet('teams',TEAMS);S.bbusy=0;await teamSwitch(id,'data');S.bflash=`Made a new team, ${tLabel(t)}, with ${b.counts.players} player${b.counts.players===1?'':'s'} and ${b.counts.fixtures} fixture${b.counts.fixtures===1?'':'s'}. You’re now on that team.`;render();return}\n  else for(const c of COLS)for(const d of b.docs[c]){const ex=T[c].find(x=>x.id===d.id);if(ex&&JSON.stringify(ex)===JSON.stringify(d))continue;save(c,d);n++}\n  S.bbusy=0;")
# show the result where the person is looking
rep("function bkLoad(txt,name){try{S.bimp=readBackup(txt,name);S.bflash=''}catch(e){S.bimp=null;S.bflash=e.message}render()}",
    "function bkLoad(txt,name){try{S.bimp=readBackup(txt,name);S.bflash=''}catch(e){S.bimp=null;S.bflash=e.message}render();setTimeout(()=>{const el=S.bflash?document.querySelector('main .banner [data-a=bOk]'):document.querySelector('[data-a=bGo]');if(el)el.closest('.banner,.card').scrollIntoView({behavior:'smooth',block:'center'})},30)}")
rep("S.bbusy=0;S.bflash=n?`Imported ${n} record${n===1?'':'s'}${added?", "S.bbusy=0;setTimeout(()=>window.scrollTo({top:0,behavior:'smooth'}),30);S.bflash=n?`Imported ${n} record${n===1?'':'s'}${added?")
