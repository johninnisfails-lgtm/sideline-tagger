# ---------------------------------------------------------------- one-off games: any two teams, typed-in players or just numbers
rep('/* ---------- live match tagging ---------- */', r'''/* ---------- one-off games: any two teams, players typed in or just numbers ---------- */
function rosterParse(txt){return String(txt||'').split(/\n|;/).map(l=>l.trim()).filter(Boolean).map(l=>{const x=l.match(/^#?(\d{1,2})(?:\s*[.):\-–]\s*|\s+|$)(.*)$/);return x?{num:x[1],name:x[2].trim()}:{num:'',name:l}}).filter(r=>r.num||r.name).slice(0,40)}
const fixHome=f=>f&&f.oneoff?(f.home||'Home team'):OWN()[1];
const fixLabel=f=>f.oneoff?`${f.home||'Home team'} v ${f.opp}`:'v '+f.opp;
const isOneoff=m=>!!(m&&m.oneoff);
const rosterOf=(m,f,side)=>m&&m.roster?(m.roster[side]||[]):rosterParse(f&&f[side==='us'?'rosterH':'rosterA']);
const OF=[{k:'home',l:'Home team',req:1},{k:'opp',l:'Away team',req:1},{k:'date',l:'Date',t:'date',req:1,def:today()},{k:'time',l:'Throw-in',t:'time'},{k:'comp',l:'Competition',ph:'e.g. Junior B championship'},{k:'venue',l:'Venue'},
 {k:'rosterH',l:'Home players (optional). One per line: number then name, e.g. 7 Seán Murphy. Leave empty to tag by number.',t:'textarea',w:1},{k:'rosterA',l:'Away players (optional). Same again, or leave empty to tag by number.',t:'textarea',w:1}];
function oneoffSave(f,o){save('fixtures',o);const m=liveDoc(f.id);if(!m||!f.oneoff)return;const m2=JSON.parse(JSON.stringify(m)),uo=m2.teams[0].name,to=m2.teams[1].name,un=o.home||'Home team',tn=o.opp;
  const nm=x=>x===uo?un:x===to?tn:x;m2.ev=m2.ev.map(e=>({...e,tm:nm(e.tm),...(e.win?{win:nm(e.win)}:{})}));m2.teams=[{name:un,tid:''},{name:tn,tid:''}];m2.roster={us:rosterParse(o.rosterH),them:rosterParse(o.rosterA)};m2.date=o.date;m2.comp=o.comp||'';save('matches',m2)}
/* ---------- live match tagging ---------- */''')

# starting a game
rep("teams:[{name:OWN()[1],tid:OWN()[0]},{name:f.opp,tid:o?o[0]:''}],ev:[],unk:{}",
    "teams:f.oneoff?[{name:f.home||'Home team',tid:''},{name:f.opp,tid:''}]:[{name:OWN()[1],tid:OWN()[0]},{name:f.opp,tid:o?o[0]:''}],...(f.oneoff?{oneoff:true,roster:{us:rosterParse(f.rosterH),them:rosterParse(f.rosterA)}}:{}),ev:[],unk:{}")

# live page
rep("const m=liveDoc(f.id),usN=OWN()[1];", "const m=liveDoc(f.id),usN=m?m.teams[0].name:fixHome(f);")
rep("<p>Tag scores, wides, kickouts, turnovers and frees as they happen. The game then appears in Analysis with shot maps, kickout trends and key players, the same as an imported XML.</p>",
    "${f.oneoff?'<p>A one-off game between any two teams. Players are the ones you typed in, or just numbers. It has its own summaries, maps and report, and isn’t counted in your team’s Analysis.</p>':'<p>Tag scores, wides, kickouts, turnovers and frees as they happen. The game then appears in Analysis with shot maps, kickout trends and key players, the same as an imported XML.</p>'}")
rep("const chips=side==='us'&&ids.length?",
    "const ro=isOneoff(m)?rosterOf(m,f,side):null;const chips=ro&&ro.length?ro.map(r=>{const id=r.name?'~'+r.name:'#'+r.num,key=r.name||'#'+r.num;return `<button class=\"pchip ${S.lpl===id?'on':''}${disc[key]&&disc[key].card==='r'?' off':''}\" data-a=\"lpl\" data-id=\"${esc(id)}\" title=\"${esc(key)}\">${esc(r.num||'–')}${r.name?`<span>${esc(surname(r.name))}</span>`:''}${badge(key)}</button>`}).join(''):side==='us'&&!ro&&ids.length?")
rep("plName=S.lpl?(S.lpl.startsWith('#')?S.lpl:((P(S.lpl)||{}).name||'')):'';", "plName=S.lpl?(S.lpl.startsWith('#')?S.lpl:S.lpl.startsWith('~')?S.lpl.slice(1):((P(S.lpl)||{}).name||'')):'';")
rep("const pl=S.lpl?(S.lpl.startsWith('#')?S.lpl:(P(S.lpl)||{}).name||''):''", "const pl=S.lpl?(S.lpl.startsWith('#')?S.lpl:S.lpl.startsWith('~')?S.lpl.slice(1):(P(S.lpl)||{}).name||''):''")
rep('<div class="lsec">Player <span class="muted">(optional, tap before the action)</span></div>',
    '<div class="lsec">Player <span class="muted">(optional, tap before the action)</span>${isOneoff(m)?` <button class="lnkb" data-a="editFix" data-id="${esc(f.id)}">Edit teams and players</button>`:\'\'}</div>')
rep('''<button class="btn ghost" data-a="svSend" data-id="${esc(m.id)}" ${m.ev.length?'':'disabled'}>Send to Sideline View</button>''',
    '''${isOneoff(m)?'':`<button class="btn ghost" data-a="svSend" data-id="${esc(m.id)}" ${m.ev.length?'':'disabled'}>Send to Sideline View</button>`}''')
rep('''Tagged games appear in Analysis for ${esc(usN)}${m.teams[1].tid?' and '+esc(them):''}. Send a game to Sideline View to add it to your team’s app.''',
    '''${isOneoff(m)?'One-off games aren’t counted in Analysis or sent to Sideline View. Use the summaries, the PDF report or Export XML.':`Tagged games appear in Analysis for ${esc(usN)}${m.teams[1].tid?' and '+esc(them):''}. Send a game to Sideline View to add it to your team’s app.`}''')
rep('''<button class="btn ghost" data-a="svSend" data-id="${esc(m.id)}">Send to Sideline View</button>`:''}''', '''${isOneoff(m)?'':`<button class="btn ghost" data-a="svSend" data-id="${esc(m.id)}">Send to Sideline View</button>`}`:''}''')
rep("esc(fD(f.date)+' · v '+f.opp+", "esc(fD(f.date)+' · '+fixLabel(f)+")

# matches page and empty states
rep('<b>v ${esc(f.opp)}</b> <span class="muted small">${esc(f.ha||\'\')}</span>', '<b>${esc(fixLabel(f))}</b> ${f.oneoff?\'<span class="chip">One-off</span>\':`<span class="muted small">${esc(f.ha||\'\')}</span>`}')
rep('${m&&m.ev.length?`<button class="btn ghost" style="min-height:40px" data-a="svSend"', '${m&&m.ev.length&&!m.oneoff?`<button class="btn ghost" style="min-height:40px" data-a="svSend"')
rep('<h2>Matches</h2><span class="sp"></span><button class="btn" data-a="addFix">New match</button></div>', '<h2>Matches</h2><span class="sp"></span><button class="btn ghost" data-a="addOne">One-off game</button><button class="btn" data-a="addFix">New match</button></div>')
rep('<p>Add the match you’re tagging. The opposition and the date are enough.</p><button class="btn" data-a="addFix">New match</button><button class="btn ghost" data-a="sample">',
    '<p>Add the match you’re tagging. The opposition and the date are enough. Tagging two other teams? Make it a one-off game.</p><button class="btn" data-a="addFix">New match</button><button class="btn ghost" data-a="addOne">One-off game</button><button class="btn ghost" data-a="sample">', count=2)

# sending: one-off games aren't your team's, so they stay out
H_before = H
H = H.replace("const ms=T.matches.filter(m=>m.live&&ids.includes(m.id)&&(m.ev||[]).length)", "const ms=T.matches.filter(m=>m.live&&!m.oneoff&&ids.includes(m.id)&&(m.ev||[]).length)")
n_lv = H.count("T.matches.filter(m=>m.live&&(m.ev||[]).length)")
if H == H_before or n_lv < 2:
    raise SystemExit('oneoff: send filters not found (%d)' % n_lv)
H = H.replace("T.matches.filter(m=>m.live&&(m.ev||[]).length)", "T.matches.filter(m=>m.live&&!m.oneoff&&(m.ev||[]).length)")

# voice: one-off players come from the typed-in list
rep("  squad().forEach(p=>{const nm=String(p.name||'')", "  (isOneoff(m)?[]:squad()).forEach(p=>{const nm=String(p.name||'')")
rep("if(side==='us'){const p=squad().find(p=>String(p.num||'')===n);pl=p?p.id:'#'+n}else pl='#'+n}}",
    "if(isOneoff(m)){const r=((m.roster||{})[side]||[]).find(x=>String(x.num)===n);pl=r&&r.name?'~'+r.name:'#'+n}else if(side==='us'){const p=squad().find(p=>String(p.num||'')===n);pl=p?p.id:'#'+n}else pl='#'+n}}")
rep("const P0=pl&&!pl.startsWith('#')?P(pl):null;", "const P0=pl&&!pl.startsWith('#')&&!pl.startsWith('~')?P(pl):null;if(pl.startsWith('~'))pl=pl.slice(1);")

# actions
rep("editFix:id=>form('Match',FF,T.fixtures.find(f=>f.id===id),o=>save('fixtures',o),()=>del('fixtures',id)),",
    "editFix:id=>{const f=T.fixtures.find(x=>x.id===id);if(!f)return;f.oneoff?form('One-off game',OF,f,o=>oneoffSave(f,o),()=>del('fixtures',id)):form('Match',FF,f,o=>save('fixtures',o),()=>del('fixtures',id))},\n addOne:()=>form('One-off game',OF,{},o=>{const id=uid();S.liveF=id;save('fixtures',{...o,id,oneoff:true});if(location.hash!=='#live')location.hash='live'}),\n cfSkip:()=>{S.cfFirst=false;save('settings',{id:'club',name:'One-off games',team:'',short:'One-off',c1:'#0a6a38',crest:'',jersey:'',gk:'',code:(S.cf&&S.cf.code)||'football'});S.cf=null;location.hash='fixtures';setTimeout(()=>A.addOne(),60)},")

# first-time setup: analysts who only tag one-off games can skip the club
rep("'Welcome! Add your club’s name, colour and crest to get started. You can change any of this later under <b>Club settings</b>. Tagging for several teams? Add them under <b>Teams</b>.'",
    "'Welcome! Add your club’s name, colour and crest to get started. You can change any of this later under <b>Club settings</b>. Tagging for several teams? Add them under <b>Teams</b>.'}${'' }</span><span class=\"sp\" style=\"flex:1\"></span><button class=\"btn ghost\" data-a=\"cfSkip\">Skip: I only tag one-off games</button><span hidden>${''")
rep("'<p class=\"muted\">No tagged games yet. Tag a match, then send it from here or from the match itself.</p>'",
    "(T.matches.some(m=>m.oneoff&&(m.ev||[]).length)?'<p class=\"muted\">One-off games aren’t sent to Sideline View, because neither side is your team. Tag a match for this team to send it.</p>':'<p class=\"muted\">No tagged games yet. Tag a match, then send it from here or from the match itself.</p>')")
