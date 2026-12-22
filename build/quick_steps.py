# ---------------------------------------------------------------- pick up and tag: one screen from opening the app to tagging
# no forced club setup any more: the quick start creates what's needed
rep("const view=()=>{const h=location.hash.slice(1),v=VIEWS.includes(h)?h:'live';return S.setLoaded&&!CLUB.set&&v!=='data'&&v!=='teams'?'club':v};",
    "const view=()=>{const h=location.hash.slice(1);return VIEWS.includes(h)?h:'live'};")
rep("await teamSwitch(id,'club')}", "await teamSwitch(id,'live')}")

rep('/* ---------- live match tagging ---------- */', r'''/* ---------- quick start: two names and go ---------- */
const realClub=()=>CLUB.set&&clubDoc().name!=='One-off games';
function quickStart(f){const set=realClub(),one=!!S.qsOne,q=S.qsv||(S.qsv={us:'',opp:'',home:'',away:'',code:CODE()});
  return `<form class="card qs" id="qsf" autocomplete="off"><h2 style="font-size:clamp(28px,6vw,38px)">${set?'Tag a match':'Tag a match in seconds'}</h2>
   <p class="muted" style="margin:6px 0 14px">${one?'Two other teams? Type both names, then start.':set?`Your team: <b>${esc(CLUB.short)}</b> · <a href="#teams">switch team</a>. Type the opposition and start.`:'Type the two teams and start. Players, colours and the rest are optional, for later.'}</p>
   <div class="fields">${one?`<div><label for="qs_home">Home team</label><input id="qs_home" data-qs="home" value="${esc(q.home)}" placeholder="e.g. Kilmeen"></div><div><label for="qs_away">Away team</label><input id="qs_away" data-qs="away" value="${esc(q.away)}" placeholder="e.g. Dohenys"></div>`
     :`${set?'':`<div><label for="qs_us">Your team</label><input id="qs_us" data-qs="us" value="${esc(q.us)}" placeholder="e.g. Ballymore"></div>`}<div class="${set?'w':''}"><label for="qs_opp">Opposition</label><input id="qs_opp" data-qs="opp" value="${esc(q.opp)}" placeholder="e.g. Glenfinn"></div>`}</div>
   ${set&&!one?'':`<div class="lsec">Code</div><div class="vf" role="group" aria-label="Code">${Object.entries(CODES).map(([k,v])=>`<button type="button" class="chipb ${(q.code||'football')===k?'on':''}" data-a="qsCode" data-id="${k}" aria-pressed="${(q.code||'football')===k}">${v}</button>`).join('')}</div>`}
   ${S.qsErr?`<p class="small s-out" role="alert" style="margin:8px 0 0">${esc(S.qsErr)}</p>`:''}
   <button class="btn qsgo" style="width:100%;min-height:58px;font-size:20px;margin-top:14px">Start tagging</button>
   <p class="small" style="margin:12px 0 0;display:flex;gap:4px 12px;flex-wrap:wrap"><button type="button" class="lnkb" data-a="qsOne">${one?'Tagging your own team? Go back':'Tagging two other teams? One-off game'}</button>${f&&S.qs?'<button type="button" class="lnkb" data-a="qsX">Cancel</button>':''}${isStandalone()?'':'<button type="button" class="lnkb" data-a="install">Install on this phone</button>'}</p></form>`}
function qsGo(){const q=S.qsv||{},one=!!S.qsOne,set=realClub(),t=v=>String(v||'').trim();S.qsErr='';
  if(one&&(!t(q.home)||!t(q.away))){S.qsErr='Type both team names.';render();return}
  if(!one&&!set&&!t(q.us)){S.qsErr='Type your team’s name.';render();const i=$('#qs_us');if(i)i.focus();return}
  if(!one&&!t(q.opp)){S.qsErr='Type the opposition.';render();const i=$('#qs_opp');if(i)i.focus();return}
  if(!CLUB.set||(!one&&!set)){const nm=one?'One-off games':t(q.us),d=clubDoc();save('settings',{...d,id:'club',name:nm,team:d.team||'',short:one?'One-off':nm,c1:d.c1||'#0a6a38',code:q.code||d.code||'football'})}
  const id=uid();save('fixtures',one?{id,oneoff:true,home:t(q.home),opp:t(q.away),date:today()}:{id,opp:t(q.opp),date:today()});
  S.liveF=id;S.qs=false;S.qsOne=false;S.qsv=null;S.lt='us';S.lpl='';A.liveStart('single');window.scrollTo(0,0)}
/* ---------- live match tagging ---------- */''')
cut("  if(!f)return startList()+`<div class=\"head\"><h2>Live match tagging</h2></div>", "\n  const m=liveDoc(f.id)", "  if(!f||S.qs)return quickStart(f);")
rep('<div class="head"><h2>Live match tagging</h2><span class="sp"></span><select id="livefix"', '<div class="head"><h2>Live match tagging</h2><span class="sp"></span><button class="btn ghost" data-a="qsNew">+ New match</button><select id="livefix"')
# first-time hint on the tagging card
rep('<div class="card ltag ${side===\'us\'?\'us\':\'opp\'}">', '<div class="card ltag ${side===\'us\'?\'us\':\'opp\'}">${xGet(\'hint1\')===\'1\'?\'\':`<div class="drule" role="note"><div class="drh"><b>How to tag</b><button type="button" class="lnkb" data-a="hint1">Got it</button></div><p>1. Tap the team with the ball. 2. Tap the player’s number if you know it (you can skip this). 3. Tap what happened.</p><p>If the pitch pops up, tap where it happened or tap Skip. Made a mistake? Tap Undo.</p></div>`}')
# install banner only off the tagging screen
rep("+(['live','fixtures'].includes(view())?installCard():'')}", "+(['fixtures','teams'].includes(view())?installCard():'')}")
# actions and inputs
rep(" install:()=>installGo(),", r''' install:()=>installGo(),
 qsGo:()=>qsGo(),
 qsNew:()=>{S.qs=true;S.qsErr='';S.qsv=null;render();window.scrollTo(0,0)},
 qsX:()=>{S.qs=false;S.qsErr='';render()},
 qsOne:()=>{S.qsOne=!S.qsOne;S.qsErr='';render()},
 qsCode:k=>{(S.qsv=S.qsv||{}).code=k;render()},
 hint1:()=>{xSet('hint1','1');render()},''')
rep("document.addEventListener('input',e=>{const ti=e.target;\n", "document.addEventListener('input',e=>{const ti=e.target;\n  if(ti.dataset&&ti.dataset.qs){(S.qsv=S.qsv||{})[ti.dataset.qs]=ti.value;return}\n")
rep("document.addEventListener('submit',e=>{e.preventDefault();", "document.addEventListener('submit',e=>{e.preventDefault();if(e.target.id==='qsf')qsGo();")
# small tidy-ups from trying it on a phone
rep(".stack td:empty{display:none}.sync{display:none}", ".stack td:empty{display:none}.sync{opacity:1}.top .crest{width:56px;height:56px}")
rep("${isStandalone()?'':'<button type=\"button\" class=\"lnkb\" data-a=\"install\">Install on this phone</button>'}</p></form>`}", "</p></form>`}")
rep("<p>1. Tap the team with the ball. 2. Tap the player’s number if you know it (you can skip this). 3. Tap what happened.</p>", "<p>1. Tap the team with the ball.<br>2. Tap the player’s number if you know it (you can skip this).<br>3. Tap what happened.</p>")
# printable grid map, opened from beside the Grid button
rep('<span>Grid</span></button><button class="btn ghost lvb" data-a="pairOpen">', '<span>Grid</span></button><a class="btn ghost lvb" href="grid-map.html?sport=${isStick()?\'h\':\'f\'}" target="_blank" rel="noopener" style="text-decoration:none">Print grid map</a><button class="btn ghost lvb" data-a="pairOpen">')
