# Steps that turn Sideline View's index.html into the standalone tagger.
# Uses rep() and cut() from build_tagger.py.
import re

def grab_line(prefix):
    i = H.index('\n' + prefix) + 1
    return H[i:H.index('\n', i)]

TIP_LINES = {k: grab_line(' ' + k + ':') for k in ['shots', 'kto', 'where', 'xml']}
VRES_LINE = grab_line('const VRES=')
ICON_SRC = grab_line('const ICON=')
ICO_LINE = grab_line('const ico=')

# ---------------------------------------------------------------- head and shell
rep('<meta name="apple-mobile-web-app-title" content="Sideline View">', '<meta name="apple-mobile-web-app-title" content="SV Tagger">')
rep('<script src="config.js"></script>\n<script src="vendor/supabase.js"></script>\n<script src="backend.js"></script>\n', '')
rep('<title>Sideline View</title>', '<title>Sideline View Tagger</title>')
rep('<div><h1 id="clubH1">Sideline View</h1><p>Management &amp; Analysis Hub</p></div>', '<div><h1 id="clubH1">Sideline View Tagger</h1><p>Live match tagger</p></div>')
rep('<div class="sync" id="sync">Connecting…</div>', '<div class="sync" id="sync">Saved on this phone</div>')
rep('<main id="main"><div class="empty">Loading the squad…</div></main>', '<main id="main"><div class="empty">Loading…</div></main>')

# nav: only the tagger's pages, tagging first
nav_start = H.index('<nav id="nav"')
nav_end = H.index('</nav>', nav_start) + len('</nav>')
anchors = dict(re.findall(r'<a href="#(\w+)">(.*?)</a>', H[nav_start:nav_end]))
order = [('live', 'Live tagging'), ('fixtures', 'Matches'), ('analysis', 'Analysis'), ('squad', 'Squad'), ('club', 'Club settings'), ('data', 'Send &amp; backup')]
links = ''.join('<a href="#%s">%s</a>' % (k, re.sub(r'<span>.*?</span>', '<span>%s</span>' % lab, anchors[k])) for k, lab in order)
H = H[:nav_start] + '<nav id="nav" aria-label="Sections">' + links + '</nav>' + H[nav_end:]

# ---------------------------------------------------------------- data and storage
rep("const COLS=['players','sessions','injuries','tests','fixtures','boards','matches','oppteams','videos','results','selections','plans','drills','minutes','settings'];",
    "const COLS=['players','fixtures','matches','oppteams','videos','results','settings'];\nconst LSKEY='svtagger-data';")
rep("function persistLocal(){try{localStorage.setItem('sidelineview-data',JSON.stringify({...T,mraw:undefined}))}catch(e){}}",
    "function persistLocal(){try{const o={};COLS.forEach(c=>o[c]=T[c]);localStorage.setItem(LSKEY,JSON.stringify(o))}catch(e){status('This phone is out of storage space. Download a backup, then delete old games.')}}")
cut('async function init(){', '\n/* ---------- derived ---------- */', '''async function init(){
  mode='local';S.setLoaded=true;
  try{const j=JSON.parse(localStorage.getItem(LSKEY)||'null');if(j)COLS.forEach(c=>T[c]=Array.isArray(j[c])?j[c]:[])}catch(e){}
  T.mraw=null;T.matches=mergeM(T.matches);status('Saved on this phone');render();
  try{if(navigator.storage&&navigator.storage.persist)navigator.storage.persist()}catch(e){}
  if('serviceWorker' in navigator&&/^https?:$/.test(location.protocol))navigator.serviceWorker.register('sw.js').catch(()=>{});
}''')
rep("const XLS=k=>'sv-x-'+k;", "const XLS=k=>'svt-x-'+k;")

# ---------------------------------------------------------------- banners and empty states
cut('function noteBanner(){', '\nfunction emptySquad(){', "function noteBanner(){return (S.svflash?`<div class=\"banner\"><span>${S.svflash}</span><span class=\"sp\" style=\"flex:1\"></span><button class=\"btn ghost\" data-a=\"svOk\">OK</button></div>`:'')+(['live','fixtures'].includes(view())?installCard():'')}")
cut('function emptySquad(){', '\n\nV.dashboard=()=>{', "function emptySquad(){return `<div class=\"head\"><h2>Squad</h2></div><div class=\"card empty\"><h3 style=\"font-size:28px;color:var(--ink)\">No players yet</h3><p>A squad is optional. Without one you tap squad numbers. Add your players and their numbers and surnames show on the tag buttons, so summaries, maps and Sideline View show who did what.</p><button class=\"btn\" data-a=\"addPlayer\">Add player</button><button class=\"btn ghost\" data-a=\"sqImport\">Import from a spreadsheet</button></div>`}")

# ---------------------------------------------------------------- views: squad and matches; the management views go
NEW_VIEWS = r'''
V.squad=()=>{
  if(!T.players.length)return emptySquad();
  const q=S.q.toLowerCase(),rows=squad().filter(p=>!q||(p.name+' '+(p.num||'')).toLowerCase().includes(q));
  return `<div class="head"><h2>Squad · ${T.players.length}</h2><span class="sp"></span><button class="btn" data-a="addPlayer">Add player</button><button class="btn ghost" data-a="sqImport">Import</button>${S.sqflash?`<span class="small" role="status" style="align-self:center">${esc(S.sqflash)}</span>`:''}</div>
  <p class="small muted" style="margin:-6px 0 12px">Your players show on the tag buttons by number and surname. Tap a player to change their details.</p>
  <input id="q" placeholder="Search name or number" value="${esc(S.q)}" aria-label="Search squad" style="margin-bottom:12px">
  <div class="card" style="padding:4px 12px"><table class="stack"><thead><tr><th class="n">#</th><th>Player</th><th>Position</th></tr></thead><tbody>
  ${rows.map(p=>`<tr class="click" data-a="editPlayer" data-id="${esc(p.id)}"><td class="n cond" style="font-size:20px;font-weight:800;color:var(--g)">${esc(p.num||'')}</td><td><b>${esc(p.name)}</b></td><td>${esc(p.pos||'')}</td></tr>`).join('')||'<tr><td colspan="3" class="empty">No players match.</td></tr>'}
  </tbody></table></div>`;
};
const dOf=ms=>{const d=new Date(ms);return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())};
V.fixtures=()=>{
  const t=today(),all=[...T.fixtures].sort((a,b)=>((b.date||'')+(b.time||'')).localeCompare((a.date||'')+(a.time||''))),up=all.filter(f=>f.date>=t).reverse(),past=all.filter(f=>f.date<t);
  const row=f=>{const m=liveDoc(f.id),sc=m?liveScore(m):null,x=resOf(f);
    return `<div class="li" style="cursor:default;flex-wrap:wrap"><div style="flex:1;min-width:12em"><b>v ${esc(f.opp)}</b> <span class="muted small">${esc(f.ha||'')}</span><div class="small muted">${fD(f.date)}${f.time?' · '+esc(f.time):''}${f.comp?' · '+esc(f.comp):''}${f.venue?' · '+esc(f.venue):''}</div>
     <div class="small">${m?`${m.ev.length} tag${m.ev.length===1?'':'s'} · ${esc(sc[0].txt)} – ${esc(sc[1].txt)}${m.sentAt?` · <span class="s-ok">sent to Sideline View ${fD(dOf(m.sentAt))}</span>`:''}`:x?`Result ${score(f.fg,f.fp)} – ${score(f.ag,f.ap)} · not tagged`:'<span class="muted">Not tagged yet</span>'}</div></div>
     <div style="display:flex;gap:6px;flex-wrap:wrap"><button class="btn" style="min-height:40px" data-a="goTag" data-id="${esc(f.id)}">${m?'Open':'Tag live'}</button>${m&&m.ev.length?`<button class="btn ghost" style="min-height:40px" data-a="svSend" data-id="${esc(m.id)}">Send to Sideline View</button>`:''}<button class="btn ghost" style="min-height:40px" data-a="editFix" data-id="${esc(f.id)}">Edit</button></div></div>`};
  const sec=(h,l)=>l.length?`<h3 style="font-size:24px;margin-bottom:10px">${h}</h3><div class="card" style="padding:4px 12px;margin-bottom:22px"><div class="list">${l.map(row).join('')}</div></div>`:'';
  return startList()+`<div class="head"><h2>Matches</h2><span class="sp"></span><button class="btn" data-a="addFix">New match</button></div>
   ${all.length?sec('Coming up',up)+sec('Played',past):`<div class="card empty"><h3 style="font-size:26px;color:var(--ink)">No matches yet</h3><p>Add the match you’re tagging. The opposition and the date are enough.</p><button class="btn" data-a="addFix">New match</button><button class="btn ghost" data-a="sample">Try it with a sample match</button></div>`}`;
};
'''
cut('\nV.dashboard=()=>{', '\n/* ---------- render ---------- */', NEW_VIEWS)

# tactics board: keep only the icons the live page uses and the jersey variables club settings set
ICON_KEEP = re.search(r"grid:'.*?',mic:'.*?'", ICON_SRC).group(0)
cut('/* ---------- tactics board ---------- */', '/* ---------- extras:', "let JERSEY_URI='',JERSEY_GK_URI='';\nconst ICON={" + ICON_KEEP + "};\n" + ICO_LINE + "\n\n")

# ---------------------------------------------------------------- extras
cut('function startList(){', '\n/* ----- 2. sample data', r'''function startList(){if(xGet('startHide')==='1')return'';
  const it=[[CLUB.set,'Add your club name, colour and crest','#club','Club settings'],[real(T.players).length>0,'Add your squad, so tags carry player names (optional)','#squad','Squad'],
   [real(T.fixtures).length>0,'Add the match you’re tagging','#fixtures','Matches'],[real(T.matches).some(m=>m.live&&(m.ev||[]).length),'Tag it live, by tapping or by voice','#live','Live tagging'],
   [real(T.matches).some(m=>m.sentAt),'Send the game to your team’s Sideline View app','#data','Send']];
  const done=it.filter(x=>x[0]).length;if(done===it.length)return'';
  return `<div class="card gstart"><div class="head" style="margin:0 0 6px"><h3 style="font-size:24px;margin:0">Getting started</h3><span class="small muted" style="margin-left:10px">${done} of ${it.length} done</span><span class="sp"></span><button class="btn ghost" data-a="gsHide">Hide</button></div>
  <div class="gsbar" aria-hidden="true"><i style="width:${Math.round(done/it.length*100)}%"></i></div>
  <ol class="gslist">${it.map(([ok,t,h,l])=>`<li class="${ok?'ok':''}"><span class="gsk" aria-hidden="true">${ok?'✓':''}</span><span class="gst">${t}<span class="vh">${ok?' (done)':''}</span></span>${ok?'':`<a class="btn ghost" href="${h}">${l}</a>`}</li>`).join('')}</ol></div>`}
''')
rep("  return[['matches',[m]],['drills',dr],['plans',[plan]]]}", "  return[['matches',[m]]]}")
cut('  const dr=[{id:\'s_d1\'', "  return[['matches',[m]]]}", '')
cut('/* ----- 4. calendar file ----- */', '/* ----- 5. share to WhatsApp ----- */', '')
cut('function planTxt(p){', '/* ----- 6. full-time match report (PDF) ----- */', '')
cut('/* ----- 7. start a new season ----- */', '/* ----- 8. send feedback ----- */', '')
rep("'mailto:info@sidelineview.ie?subject='+encodeURIComponent('Sideline View feedback'", "'mailto:info@sidelineview.ie?subject='+encodeURIComponent('Sideline View Tagger feedback'")
rep('''const feedbackFoot=()=>`<div class="fbfoot"><button type="button" class="lnkb" data-a="feedback">Send feedback</button><span aria-hidden="true">·</span><a class="lnkb" href="https://sidelineview.ie/guide.html" target="_blank" rel="noopener">How-to guide</a></div>`;''',
    '''const feedbackFoot=()=>`<div class="fbfoot"><button type="button" class="lnkb" data-a="feedback">Send feedback</button><span aria-hidden="true">·</span><a class="lnkb" href="https://sidelineview.ie" target="_blank" rel="noopener">Sideline View</a>${isStandalone()?'':'<span aria-hidden="true">·</span><button type="button" class="lnkb" data-a="install">Install on this phone</button>'}</div>`;''')

# explainers
cut('const TIPS={', '\nfunction tip(k,label)', 'const TIPS={\n' + '\n'.join(TIP_LINES.values()) + r'''
 backup:['Your tags live on this phone','<p>Everything you tag is saved on this phone, and it works with no signal at the pitch.</p><p>Clearing your browser’s data, or losing the phone, deletes it. Download a backup every few games and keep it somewhere safe, such as your email or a cloud drive.</p>'],
 send:['Sending to Sideline View','<p>Pick the games and tap <b>Send</b>. Your phone’s share menu opens, so you can send the file on WhatsApp, by email or by AirDrop to whoever runs your team’s Sideline View app.</p><p>In Sideline View they open <b>Analysis</b> and tap <b>Import from Tagger</b>. Each game goes onto the right fixture, with its shot maps, half-time and full-time summaries and key players.</p><p>You can send a game again after fixing it. Sideline View updates its copy instead of adding a second one.</p>']
};''')

# ---------------------------------------------------------------- voice: only the live-tagging commands
cut('/* chessboard grid:', 'const VCOLS=', "const VGL='ABCDEF';\nfunction vGridSet(on){S.grid=!!on;try{localStorage.setItem('tactics-grid',S.grid?'1':'0')}catch(e){}}\ntry{S.grid=localStorage.getItem('tactics-grid')==='1'}catch(e){}\n")
cut('const VK_WORDS=', 'let vk={model:null', '')
rep("JSON.stringify(view()==='live'?vkGrammarLive():vkGrammar())", "JSON.stringify(vkGrammarLive())")
cut('/* names → #N (on the board) or @id (not on the board) */', '/* ---------- voice tagging for live matches ---------- */', VRES_LINE + '\n')
rep("if(has(/ (help|commands|what can i say) /)){vHelp();return'Showing voice commands.'}", "if(has(/ (help|commands|what can i say) /)){vHelpLive();return'Showing voice commands.'}")
rep("if(side==='us'){const p=squad().find(p=>String(p.num||'')===n);pl=p?p.id:''}else pl='#'+n}}", "if(side==='us'){const p=squad().find(p=>String(p.num||'')===n);pl=p?p.id:'#'+n}else pl='#'+n}}")
cut('function vSeq(a){', '/* act on a complete-sounding command', '')
cut('/* act on a complete-sounding command', 'function vStart(){', r'''function vPartial(text){if(vUttT==null&&view()==='live'){const m=vLiveM();if(m)vUttT=clockSecs(m)}document.querySelectorAll('.vc-vheard').forEach(x=>x.textContent='“'+text+'…”')}
function vFinal(alts){try{vDo(alts)}finally{vUttT=null}}
function vDo(alts){if(view()!=='live'){vStop();return false}for(const a of alts){const r=vRunLive(a);if(r){vSet(a,r,false);try{render()}catch(e){}vSet(a,r,false);return true}}
  const w=String(alts[0]).replace(/\[unk\]/g,'').trim();if(w.split(/\s+/).filter(Boolean).length<2){if(w)document.querySelectorAll('.vc-vheard').forEach(x=>x.textContent='“'+w+'”');return false}
  vSet(alts[0],'Didn’t catch a tag there. Try “point seven”, or say “help”.',true);return false}
''')
cut('function vHelp(){', "document.addEventListener('submit',e=>{if(e.target.id!=='vc-vform')", '')
rep("placeholder=\"${view()==='live'?'Or type a tag, e.g. point seven':'Or type a command, e.g. 8 passes to 11'}\"", 'placeholder="Or type a tag, e.g. point seven"')
cut('let animId=null;', '/* ---------- analysis (XML', '')

# ---------------------------------------------------------------- analysis wording
rep('<p>Export a game as XML from your XML-supported software and tap <b>Import XML</b>.', '<p>Tag a match live and it shows up here. You can also export a game as XML from your XML-supported software and tap <b>Import XML</b>.')
rep('<p class="small muted" style="margin:2px 0 8px">Shared with the management team.</p>', '<p class="small muted" style="margin:2px 0 8px">Saved on this phone.</p>')
rep(" Ask Claude to add them if they matter.", "")

# ---------------------------------------------------------------- selection goes; fixture helpers stay
cut('/* ---------- team selection ---------- */', '/* ---------- live match tagging ---------- */', r'''const OWN=()=>ATEAMS()[0];
const fixList=()=>[...T.fixtures].sort((a,b)=>((a.date||'')+(a.time||'')).localeCompare((b.date||'')+(b.time||'')));
function pickFix(key){const fs=fixList();if(!fs.length)return null;let f=fs.find(x=>x.id===S[key]);if(!f){const t=today();f=fs.find(x=>x.date>=t)||fs[fs.length-1];S[key]=f.id}return f}
const fixOpts=cur=>fixList().map(f=>`<option value="${esc(f.id)}" ${f.id===cur?'selected':''}>${esc(fD(f.date)+' · v '+f.opp+(f.comp?' ('+f.comp+')':''))}</option>`).join('');
''')

# ---------------------------------------------------------------- live tagging page
rep('''if(!f)return `<div class="head"><h2>Live match tagging</h2></div><div class="card empty"><h3 style="font-size:26px;color:var(--ink)">No fixtures yet</h3><p>Add the fixture first, then tag it live from here.</p><button class="btn" data-a="addFix">Add fixture</button></div>`;''',
    '''if(!f)return startList()+`<div class="head"><h2>Live match tagging</h2></div><div class="card empty"><h3 style="font-size:26px;color:var(--ink)">No match yet</h3><p>Add the match you’re tagging. The opposition and the date are enough.</p><button class="btn" data-a="addFix">New match</button><button class="btn ghost" data-a="sample">Try it with a sample match</button></div>`;''')
rep('''<p style="margin:0 0 6px">${tip('mode','Single or dual: which should I use?')}</p><div class="lstart"><button class="btn" data-a="liveStart" data-id="single"><b>Single tagger</b><span>One phone tags both teams</span></button><button class="btn ghost" data-a="liveStart" data-id="dual" ${mode==='db'?'':'disabled'}><b>Dual tagging</b><span>${mode==='db'?'One phone tags us, another tags the opposition':'Needs the shared app'}</span></button></div><p class="small muted" style="margin-top:8px">You can change this during the game.</p></div>`;''',
    '''<div class="lstart"><button class="btn" data-a="liveStart" data-id="single"><b>Start tagging</b><span>This phone tags both teams</span></button></div></div>`;''')
rep("const chips=side==='us'?ids.map(P)", "const chips=side==='us'&&ids.length?ids.map(P)")
rep('''    <p class="small" style="margin:4px 0 0"><button class="lnkb" data-a="lmode" data-id="${dual?'single':'dual'}" ${!dual&&mode!=='db'?'disabled':''}>${dual?'Switch to single tagger':'Switch to dual tagging'}</button>${!dual&&mode!=='db'?' <span class="muted">(needs the shared app)</span>':''}</p></div>''', '    </div>')
rep('''<button class="btn ghost" data-a="xmlOut" data-id="${esc(m.id)}" ${m.ev.length?'':'disabled'}>Export XML</button>''',
    '''<button class="btn ghost" data-a="xmlOut" data-id="${esc(m.id)}" ${m.ev.length?'':'disabled'}>Export XML</button><button class="btn ghost" data-a="svSend" data-id="${esc(m.id)}" ${m.ev.length?'':'disabled'}>Send to Sideline View</button>''')
rep('''<p class="small muted" style="margin:8px 0 0">Tagged games appear in Analysis for ${esc(usN)}${m.teams[1].tid?' and '+esc(them):''}.</p></div>
   ${liveMinsCard(f,m)}</div>''', '''<p class="small muted" style="margin:8px 0 0">Tagged games appear in Analysis for ${esc(usN)}${m.teams[1].tid?' and '+esc(them):''}. Send a game to Sideline View to add it to your team’s app.</p></div>
   </div>''')
rep('''${kind==='ft'?`<button class="btn ghost" data-a="matchPdf" ${S.repBusy?'disabled':''}>${S.repBusy?'Making PDF…':'Match report (PDF)'}</button>`:''}''',
    '''${kind==='ft'?`<button class="btn ghost" data-a="matchPdf" ${S.repBusy?'disabled':''}>${S.repBusy?'Making PDF…':'Match report (PDF)'}</button><button class="btn ghost" data-a="svSend" data-id="${esc(m.id)}">Send to Sideline View</button>`:''}''')

# ---------------------------------------------------------------- club settings
rep('<span>Management &amp; Analysis Hub</span></div></div>', '<span>Live match tagger</span></div></div>')
rep('''   <div class="cpj"><div><div class="cpshirt" style="background-image:url('${esc(j)}')"><b>4</b></div><span class="small muted">Outfield</span></div><div><div class="cpshirt" style="background-image:url('${esc(g)}')"><b>1</b></div><span class="small muted">Goalkeeper</span></div>
   <div class="cpbtn"><span style="background:${cc}">Buttons and highlights</span></div></div>`}''',
    '''   <div class="cpj"><div class="cpbtn"><span style="background:${cc}">Buttons and highlights</span></div></div>`}''')
rep("  const j=f.jersey||plainShirt(c,lum(c)>.6?'#333333':'#ffffff'),g=f.gk||plainShirt('#2b2b2b','#ffffff');\n", '')
rep('<span class="small muted">Used for the header, buttons and your players on the tactics board.</span>', '<span class="small muted">Used for the header, buttons and your team on the tag buttons.</span>')
rep('''<div class="card"><h3>Crest and jerseys</h3>${img('crest','Crest','A square image works best.')}${img('jersey','Outfield jersey','A front-on photo of the jersey.')}${img('gk','Goalkeeper jersey','Shown for goalkeepers on the dashboard and tactics board.')}</div></div>''',
    '''<div class="card"><h3>Crest</h3>${img('crest','Crest','A square image works best.')}</div></div>''')
rep("document.title=t||'Sideline View';", "document.title=t?t+' · Tagger':'Sideline View Tagger';")
rep("if(h)h.textContent=t||'Sideline View';", "if(h)h.textContent=t||'Sideline View Tagger';")

# ---------------------------------------------------------------- send & backup page; planner, minutes and PDFs go
cut('/* ---------- PDF attachments ---------- */', '/* ---------- backup ---------- */', '')
cut('/* ---------- session planner ---------- */', 'const VIEWS=', '')
rep("const APPKEY='sidelineview',APPNAMES={aghada:'Aghada',corkminor:'Cork Minor',dingle:'Daingean Uí Chúis',youghal:'Youghal',sidelineview:'Sideline View'};let BKNAME='Team';",
    "const APPKEY='sideline-tagger',SVKEEP=['players','fixtures','oppteams','settings'];let BKNAME='Team';")
rep("const BLAB={players:'Players',sessions:'Sessions',injuries:'Injuries',tests:'S&C tests',fixtures:'Fixtures',boards:'Shared plays',matches:'XML matches',oppteams:'Opposition teams',videos:'Videos',results:'Results',selections:'Team selections',plans:'Session plans',drills:'Drills',minutes:'Minutes logs',settings:'Club settings'};",
    "const BLAB={players:'Players',fixtures:'Matches',matches:'Tagged and imported games',oppteams:'Opposition teams',videos:'Videos',results:'Results',settings:'Club settings'};")
cut("  const OWNID={aghada:'aghada'", "  const docs={},counts={};let n=0;",
    "  const SVAPPS={sidelineview:'Sideline View',aghada:'Aghada',corkminor:'Cork Minor',dingle:'Daingean Uí Chúis',youghal:'Youghal'},fromSV=!!SVAPPS[o.app],fromName=SVAPPS[o.app]||'';if(o.app!==APPKEY&&!fromSV)throw new Error('That file isn’t a backup from this app, from Sideline View or from a club’s own Sideline View app.');\n")
rep("  COLS.forEach(c=>{const v=Array.isArray(o.data[c])", "  COLS.forEach(c=>{const v=fromSV&&!SVKEEP.includes(c)?[]:Array.isArray(o.data[c])")
rep("  return{docs,counts,n,name:name||'Pasted backup',exported:o.exported||''}}", "  return{docs,counts,n,name:name||'Pasted backup',exported:o.exported||'',fromSV,fromName}}")
cut('V.data=()=>{', 'const VIEWS=', r'''/* ---------- install on the phone ---------- */
let instEv=null;
addEventListener('beforeinstallprompt',e=>{e.preventDefault();instEv=e;try{render()}catch(x){}});
addEventListener('appinstalled',()=>{instEv=null;xSet('installed','1');try{render()}catch(x){}});
const isStandalone=()=>{try{return matchMedia('(display-mode: standalone)').matches||navigator.standalone===true}catch(e){return false}};
const isIOS=()=>/iPhone|iPad|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
function installCard(){if(isStandalone()||xGet('installHide')==='1'||xGet('installed')==='1')return'';
  return `<div class="banner"><span><b>Install the tagger on this phone.</b> It opens from your home screen like an app and works with no signal.</span><span class="sp" style="flex:1"></span><button class="btn" data-a="install">Install</button><button class="btn ghost" data-a="installHide">Not now</button></div>`}
async function installGo(){if(instEv){const ev=instEv;instEv=null;try{ev.prompt();const r=await ev.userChoice;if(r&&r.outcome==='accepted')xSet('installed','1')}catch(e){}render();return}
  const ios=isIOS(),safari=ios&&!/CriOS|FxiOS|EdgiOS|OPiOS/.test(navigator.userAgent);
  const steps=ios?(safari?['Tap the <b>Share</b> button in Safari: the square with an arrow pointing up.','Scroll down and tap <b>Add to Home Screen</b>.','Tap <b>Add</b>. The tagger’s icon appears on your home screen.']
     :['On iPhone the tagger installs from <b>Safari</b>. Open <b>tagger.sidelineview.ie</b> in Safari.','Tap the <b>Share</b> button, then <b>Add to Home Screen</b>.','Tap <b>Add</b>. The tagger’s icon appears on your home screen.'])
   :['Open your browser’s menu: <b>⋮</b> at the top right in Chrome.','Tap <b>Install app</b> or <b>Add to Home screen</b>.','Tap <b>Install</b>. The tagger’s icon appears on your home screen.'];
  $('#mdl').innerHTML=`<div class="mod tipm"><h3>Install the tagger</h3><ol style="padding-left:22px;margin:0 0 12px">${steps.map(x=>`<li style="margin-bottom:8px">${x}</li>`).join('')}</ol><p class="small muted">Then open it from your home screen. It works offline, and your tags stay on this phone.</p><div class="acts"><span class="sp"></span><button type="button" class="btn" data-a="closeM">Got it</button></div></div>`;$('#mdl').classList.add('show')}
/* ---------- send games to Sideline View ---------- */
function svPack(ids){const ms=T.matches.filter(m=>m.live&&ids.includes(m.id)&&(m.ev||[]).length),fx=ms.map(m=>T.fixtures.find(f=>f.id===m.fid)).filter(Boolean);
  return{app:APPKEY,kind:'games',format:1,exported:new Date().toISOString(),from:{club:CLUB.name,team:CLUB.team,short:CLUB.short,code:CODE()},matches:JSON.parse(JSON.stringify(ms)).map(m=>{delete m.sentAt;return m}),fixtures:JSON.parse(JSON.stringify(fx))}}
const fsafe=s=>String(s||'').replace(/[^A-Za-z0-9 \-]/g,'').replace(/\s+/g,' ').trim();
async function svSend(ids){const p=svPack(ids);if(!p.matches.length){S.svflash='There’s nothing tagged in that game yet.';render();return}
  const m0=p.matches[0],base=p.matches.length===1?`Tagged game ${fsafe(m0.teams[0].name)} v ${fsafe(m0.teams[1].name)} ${m0.date||today()}`:`Tagged games ${fsafe(BKNAME)} ${today()}`,txt=JSON.stringify(p);
  const what=p.matches.length===1?'The game':`The ${p.matches.length} games`;let r='failed';
  try{if(navigator.canShare){let file=new File([txt],base+'.json',{type:'application/json'});if(!navigator.canShare({files:[file]}))file=new File([txt],base+'.txt',{type:'text/plain'});
    if(navigator.canShare({files:[file]})){await navigator.share({files:[file],title:base,text:'Tagged with Sideline View Tagger. Import it in Sideline View: Analysis → Import from Tagger.'});r='shared'}}}
  catch(e){if(e&&e.name==='AbortError'){S.svflash='Sending cancelled.';render();return}}
  if(r!=='shared')r=await xDownload(base+'.json',txt,'application/json');
  if(r==='shared'||r==='saved'||r==='zipped'){const at=Date.now();ids.forEach(id=>{const m=(T.mraw||T.matches).find(x=>x.id===id);if(m&&m.live)save('matches',{...m,sentAt:at})});S.svSel={};
    S.svflash=r==='shared'?`${what} sent. In Sideline View, open <b>Analysis</b> and tap <b>Import from Tagger</b>.`:`${esc(base)}.json is in your Downloads. Send it to whoever runs your Sideline View app. They import it on the <b>Analysis</b> page with <b>Import from Tagger</b>.`}
  else S.svflash='The file couldn’t be saved on this device.';render()}
V.data=()=>{const cnt=COLS.reduce((a,c)=>a+T[c].length,0),b=S.bimp,sel=S.svSel||(S.svSel={});
  const lv=T.matches.filter(m=>m.live&&(m.ev||[]).length).sort((a,c)=>(c.date||'').localeCompare(a.date||'')),nSel=lv.filter(m=>sel[m.id]).length;
  const imp=S.bbusy?'<p>Importing…</p>':b?`<p><b>${esc(b.name)}</b>${b.exported?` <span class="small muted">· exported ${esc(fDY(b.exported.slice(0,10)))}</span>`:''}</p>
     ${b.fromSV?'<p class="small">This is a Sideline View backup. Only its squad, fixtures, opposition teams and club settings come in.</p>':''}
     <div class="bkc">${COLS.filter(c=>b.counts[c]).map(c=>`<span><b>${b.counts[c]}</b> ${esc(BLAB[c])}</span>`).join('')}</div>
     <p class="small muted">Records already here with the same ID are replaced by the file’s version. Nothing is deleted.</p>
     <div class="acts"><button class="btn" data-a="bGo">Import ${b.n} record${b.n===1?'':'s'}</button><button class="btn ghost" data-a="bCancel">Cancel</button></div>`
    :`<p class="muted">Restore a backup from this app. A Sideline View backup works too: it brings in your squad, fixtures and club settings, so you don’t have to type them again.</p>
     <div class="acts" style="margin-top:8px"><label class="btn" for="bkfile">Choose file</label><input id="bkfile" type="file" accept=".json,.txt,application/json,text/plain" data-bk="1" class="vh"></div>
     <details class="bkd"><summary>Or paste a backup</summary><textarea id="bkpaste" class="bkt" placeholder="Paste the copied backup here"></textarea><button class="btn ghost" data-a="bPaste">Check pasted backup</button></details>`;
  return `${bflash()}<div class="head"><h2>Send &amp; backup</h2></div>
  <div class="card" style="margin-bottom:16px"><h3>Send games to Sideline View ${tip('send')}</h3><p class="muted" style="margin:4px 0 10px">Pick the games, then share the file with whoever runs your team’s Sideline View app. They import it on the Analysis page.</p>
   ${lv.length?`<div class="list">${lv.map(m=>{const[a,c]=liveScore(m);return `<label class="li" style="cursor:pointer"><input type="checkbox" data-svsel="${esc(m.id)}" ${sel[m.id]?'checked':''} style="width:22px;height:22px;min-height:0;flex:none"><div style="flex:1;min-width:0"><b>${esc(m.teams[0].name)} v ${esc(m.teams[1].name)}</b><div class="small muted">${fD(m.date)} · ${esc(a.txt)} – ${esc(c.txt)} · ${m.ev.length} tags${m.sentAt?` · <span class="s-ok">sent ${fD(dOf(m.sentAt))}</span>`:''}</div></div></label>`}).join('')}</div>
   <div class="acts"><button class="btn" data-a="svSendSel" ${nSel?'':'disabled'}>${nSel?`Send ${nSel} game${nSel===1?'':'s'}`:'Pick games to send'}</button><button class="btn ghost" data-a="svAll">${nSel===lv.length?'Clear':'Pick all'}</button></div>`
   :'<p class="muted">No tagged games yet. Tag a match, then send it from here or from the match itself.</p>'}</div>
  <div class="grid g2"><div class="card"><h3>Back up this phone ${tip('backup')}</h3><p class="muted">Your squad, matches, tags and club settings as one file. <b>${cnt}</b> records right now. Tags are saved on this phone only, so download a backup every few games.</p>
   <div class="acts"><button class="btn" data-a="bExport">Download backup</button><button class="btn ghost" data-a="bCopy">Copy backup</button></div>
   ${S.bshow?`<textarea class="bkt" readonly aria-label="Backup text">${esc(JSON.stringify(backupObj()))}</textarea>`:''}</div>
  <div class="card"><h3>Import</h3>${imp}</div></div>`};
''')
rep("S.bflash=n?`Imported ${n} record${n===1?'':'s'}.${mode==='db'?' They’re syncing to the rest of management now.':''}`:'Nothing to import: everything in that backup is already here.';",
    "S.bflash=n?`Imported ${n} record${n===1?'':'s'}.`:'Nothing to import: everything in that file is already here.';")
rep("S.bflash='Backup copied. Paste it into Import on the other app, or into a text file saved as .json.'", "S.bflash='Backup copied. Paste it into Import on another phone, or into a text file saved as .json.'")

# ---------------------------------------------------------------- views list and render
rep("const VIEWS=['dashboard','squad','attendance','planner','injuries','strength','fixtures','selection','live','tactics','analysis','data','club','access'];", "const VIEWS=['live','fixtures','analysis','squad','club','data'];")
rep("const view=()=>{const h=location.hash.slice(1),v=VIEWS.includes(h)?h:'dashboard';return S.setLoaded&&!CLUB.set&&v!=='data'&&v!=='access'?'club':v};",
    "const view=()=>{const h=location.hash.slice(1),v=VIEWS.includes(h)?h:'live';return S.setLoaded&&!CLUB.set&&v!=='data'?'club':v};")
rep("  const d=$('#drw');if(S.prof&&P(S.prof)){d.innerHTML=profile(S.prof);d.classList.add('show')}else{S.prof=null;d.classList.remove('show');d.innerHTML=''}\n", '')

# ---------------------------------------------------------------- forms
rep("const PF=[{k:'name',l:'Full name',req:1,w:1},{k:'num',l:'Squad number',t:'number'},{k:'pos',l:'Position',t:'select',o:['',...POS]},{k:'dob',l:'Date of birth',t:'date'},{k:'phone',l:'Phone',t:'tel'},{k:'ht',l:'Height (cm)',t:'number'},{k:'wt',l:'Weight (kg)',t:'number'},{k:'foot',l:'Kicking foot',t:'select',o:['','Right','Left','Both']},{k:'since',l:'Joined panel (year)'},{k:'notes',l:'Notes — role, medical history, contract with S&C, etc.',t:'textarea',w:1}];",
    "const PF=[{k:'name',l:'Full name',req:1,w:1},{k:'num',l:'Squad number',t:'number'},{k:'pos',l:'Position',t:'select',o:['',...POS]}];")
cut('const IF=()=>[', 'const FF=[', '')
rep("const FF=[{k:'opp',l:'Opponent',req:1,w:1},{k:'date',l:'Date',t:'date',req:1},", "const FF=[{k:'opp',l:'Opponent',req:1,w:1},{k:'date',l:'Date',t:'date',req:1,def:today()},")
rep("{k:'notes',l:'Notes — scorers, team, report',t:'textarea',w:1}];", "{k:'notes',l:'Notes',t:'textarea',w:1}];")
cut('function testDay(id){', '/* ---------- actions ---------- */', '')
rep("document.addEventListener('submit',e=>{e.preventDefault();if(e.target.id==='impf')saveImp();if(e.target.id==='tagf_m')tagGo();if(e.target.id==='mnf')saveMinsForm();if(e.target.id==='frm'&&onSubmit)onSubmit();if(e.target.id==='tfrm')saveTestDay()});",
    "document.addEventListener('submit',e=>{e.preventDefault();if(e.target.id==='impf')saveImp();if(e.target.id==='frm'&&onSubmit)onSubmit()});")
rep("const playerOpts=()=>squad().map(p=>[p.id,(p.num?p.num+' · ':'')+p.name]);\n", '')

# ---------------------------------------------------------------- actions: keep the tagger's, add sending
a0 = H.index('const A={')
a1 = H.index("\n};\ndocument.addEventListener('click'", a0)
body = H[a0:a1]
first, rest = body.split('\n', 1)
for k in [",ics:()=>icsGo()", ",seasonGo:()=>seasonGo(),seasonNo:()=>{S.seasonArm=0;render()}"]:
    if k not in first:
        raise SystemExit('A first line: missing ' + k)
    first = first.replace(k, '')
first = first.replace("vHelp:()=>view()==='live'?vHelpLive():vHelp(),", "vHelp:()=>vHelpLive(),")
KEEP = set('''close closeM addPlayer editPlayer addFix editFix sample ateam liveStart lside lsum lsumCopy lpl lfree l45 cardOpen cardGo csvOpen csvGo tgtEdit lev lrstClock lrstScore lrstGo lrestore lmySide lmode
 cfSave cfReset cfClear cfBg lskip pheat xmlOut lask lundo ldel lclock lhalf lper lfinish bOk bPaste addRes editRes delRes addVid editVid delVid vidEvents vf vteam noAflash skipImp addTeam editMatch delMatch clearSample'''.split())
entries, cur = [], None
for line in rest.split('\n'):
    m = re.match(r'^ (\w+)[:,]', line)
    if m:
        cur = [m.group(1), [line]]
        entries.append(cur)
    elif line.startswith('  ') and cur:
        cur[1].append(line)
    else:
        raise SystemExit('A: unexpected line ' + line[:80])
kept = []
for k, ls in entries:
    txt = '\n'.join(ls)
    # some lines hold several short actions; keep the line if any of them is wanted
    keys = re.findall(r'(?:^ |,)(\w+):(?:\(|\w+=>|async|closeM)', txt)
    if k in KEEP or any(x in KEEP for x in keys):
        kept.append(txt if txt.rstrip().endswith(',') else txt.rstrip()+',')
NEW_A = first + '\n' + '\n'.join(kept) + r'''
 openP:id=>A.editPlayer(id),
 goTag:id=>{S.liveF=id;S.lpl='';location.hash='live'},
 svSend:id=>svSend([id]),
 svSendSel:()=>{const sel=S.svSel||{};svSend(Object.keys(sel).filter(k=>sel[k]))},
 svAll:()=>{const lv=T.matches.filter(m=>m.live&&(m.ev||[]).length),all=lv.every(m=>(S.svSel||{})[m.id]);S.svSel={};if(!all)lv.forEach(m=>S.svSel[m.id]=true);render()},
 svOk:()=>{S.svflash='';render()},
 install:()=>installGo(),
 installHide:()=>{xSet('installHide','1');render()}'''
H = H[:a0] + NEW_A + H[a1:]
rep("addFix:()=>form('Add fixture',FF,{},o=>save('fixtures',{...o,id:uid()})),", "addFix:()=>form('New match',FF,{},o=>{const id=uid();S.liveF=id;save('fixtures',{...o,id})}),")
rep("editFix:id=>form('Fixture',FF,", "editFix:id=>form('Match',FF,")
rep("const first=!CLUB.set;S.cf=null;S.cflash=first?'':'Club settings saved.';if(first)location.hash='#dashboard';render()},",
    "const first=!CLUB.set;S.cf=null;S.cflash=first?'':'Club settings saved.';if(first)location.hash='#live';render()},")

# ---------------------------------------------------------------- page-wide listeners
cut("document.addEventListener('input',e=>{const ti=e.target;", "document.addEventListener('change',e=>{const t=e.target;", r'''document.addEventListener('input',e=>{const ti=e.target;
  if(ti.dataset&&ti.dataset.cf&&S.cf){S.cf[ti.dataset.cf]=ti.value;const pv=document.querySelector('.cpv');if(pv&&pv.parentNode)pv.parentNode.innerHTML=clubPreview(S.cf);return}
  if(ti.id==='lsnotes'){const f=pickFix('liveF'),m0=f&&liveDoc(f.id);if(!m0||readOnly)return;liveSave({...m0,[S.lsum==='ft'?'notesFT':'notesHT']:ti.value});return}
  if(ti.id==='oppnotes'){const id=S.ateam;const cur=T.oppteams.find(t=>t.id===id)||{id,name:tnameA(id)};const o={...cur,notes:ti.value};const k='oppteams/'+id;pending[k]=o;const i=T.oppteams.findIndex(t=>t.id===id);i>=0?T.oppteams[i]=o:T.oppteams.push(o);clearTimeout(timers[k]);timers[k]=setTimeout(()=>save('oppteams',pending[k]),900);return}
  if(ti.id==='q'){S.q=ti.value;render()}});
''')
cut("document.addEventListener('change',e=>{const t=e.target;", "document.addEventListener('keydown',", r'''document.addEventListener('change',e=>{const t=e.target;
  if(t.dataset&&t.dataset.cimg&&t.files&&t.files[0]&&S.cf){const k=t.dataset.cimg,f=t.files[0];t.value='';if(f.size>15*1024*1024){S.cflash='That image is too big. Use one under 15 MB.';render();return}S.cbusy=k;render();procImg(f,k,k!=='crest'&&(S.cbg||{})[k]!==false).then(u=>{S.cf[k]=u;S.cflash=''}).catch(er=>{S.cflash=er.message||'That image couldn’t be used.'}).finally(()=>{S.cbusy='';render()});return}
  if(t.dataset&&t.dataset.bk&&t.files&&t.files[0]){const f=t.files[0];t.value='';if(f.size>30*1024*1024){S.bflash='That file is too big to be a backup.';render();return}f.text().then(x=>bkLoad(x,f.name));return}
  if(t.dataset&&t.dataset.svsel!=null){S.svSel=S.svSel||{};S.svSel[t.dataset.svsel]=t.checked;render();return}
  if(t.id==='livefix'){S.liveF=t.value;S.lpl='';render();return}
  if(t.id==='vlead'){S.lead=+t.value;vidEvents(S.vv);return}
  if(t.id==='xmlf'&&t.files.length){readFiles([...t.files]);t.value=''}});
''')
cut("document.addEventListener('keydown',", "['drw','mdl'].forEach(", r'''document.addEventListener('keydown',e=>{if(S.lplace&&e.key==='Escape'&&view()==='live'){S.lplace=false;render();return}if(S.lsum&&e.key==='Escape'&&view()==='live'){S.lsum='';render();return}if(e.key==='Escape'&&$('#mdl').classList.contains('show'))closeM()});
''')
rep("window.addEventListener('hashchange',()=>{S.present=false;if(S.playing){S.playing=false;if(animId)cancelAnimationFrame(animId)}window.scrollTo(0,0);render()});", "window.addEventListener('hashchange',()=>{window.scrollTo(0,0);render()});")

# ---------------------------------------------------------------- sample data: a squad, a few matches and one tagged game
cut("  const inj=[{id:'s_i1'", "  const fx=[{opp:'Drumahane'", '')
rep("  const all=[['players',pl],['injuries',inj],['sessions',ss],['tests',tst],['fixtures',fx],...sampleExtra(pl,fx)];", "  const all=[['players',pl],['fixtures',fx],...sampleExtra(pl,fx)];\n  S.liveF='s_f0';")
rep("  status('Loading sample squad…');for(const[c,a]of all)for(const o of a){await save(c,o)}status('Shared with management · live');\n", '')

# ---------------------------------------------------------------- tidy: helpers only the management views used
cut('function activeInj(pid){', 'function surname(n){', '')
cut('function away(pid){', 'const score=(g,p)=>', '')
cut('function jersey(num,k,gk){', '\n\n/* ---------- views ---------- */', '')
cut('const TESTS=[', 'const POS=', '')
cut("const MARKS={P:'Present'", "const COLS=", '')
cut('function vLev(a,b){', 'function vNorm(t){', '')
rep("const pname=id=>{const p=P(id);return p?p.name:'Removed player'};\n", '')

rep('.btn.danger{background:transparent;color:var(--red);box-shadow:inset 0 0 0 1.5px currentColor}', '.btn.danger{background:transparent;color:var(--red);box-shadow:inset 0 0 0 1.5px currentColor}\n.btn:disabled{opacity:.45;cursor:default}')

# ---------------------------------------------------------------- Sideline View's Import from Tagger isn't needed inside the tagger
cut('\n/* ---------- import from Sideline View Tagger', '\n/* ---------- analysis videos', '')
rep("""<label class="btn ghost" for="tagfile" style="cursor:pointer">Import from Tagger</label><input id="tagfile" type="file" accept=".json,.txt,application/json,text/plain" class="vh">${tip('tagger')}""", '')
rep("function bkLoad(txt,name){try{const o=JSON.parse(txt);if(o&&o.app==='sideline-tagger'){S.bimp=null;S.bflash='';location.hash='analysis';tagOpen(txt);return}}catch(e){}try{", "function bkLoad(txt,name){try{")
rep('<span class="muted">Names, injuries and results are made up so you can try things out.</span>', '<span class="muted">Names and results are made up so you can try things out.</span>')

# share cards carry the tagger's name
rep("const APPBRAND='Sideline View';", "const APPBRAND='Sideline View Tagger';")
