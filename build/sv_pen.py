# Penalties, off the woodwork, Sub in video tagging, filters on the tags map, and 45 entry to shot %.
import sys
path=sys.argv[1]
H=open(path,encoding='utf-8').read()
def rep(a,b,n=1):
    global H
    c=H.count(a)
    if c!=n: raise SystemExit('anchor found %d times: %r'%(c,a[:100]))
    H=H.replace(a,b)
if 'function e45F(' in H: raise SystemExit('already added')
# off the woodwork: a shot outcome
rep("short:['Short / saved','shot'],","short:['Short / saved','shot'],post:['Off the woodwork','shot'],")
rep("return c==='hurling'?['point','goal','wide','short']:['point','two','goal','wide','short']}","return c==='hurling'?['point','goal','wide','short','post']:['point','two','goal','wide','short','post']}")
rep("post:'Off the post',","post:'Off the woodwork',")
# from a penalty: a shot source like a free or a 45
rep("src:S.lfree?'Free':S.l45?PBK():'Play'};","src:S.lfree?'Free':S.l45?PBK():S.lpen?'Penalty':'Play'};")
rep("S.lfree=false;S.l45=false;","S.lfree=false;S.l45=false;S.lpen=false;")
rep(" lfree:()=>{S.lfree=!S.lfree;if(S.lfree)S.l45=false;render()},"," lfree:()=>{S.lfree=!S.lfree;if(S.lfree){S.l45=false;S.lpen=false}render()},")
rep(" l45:()=>{S.l45=!S.l45;if(S.l45)S.lfree=false;render()},"," l45:()=>{S.l45=!S.l45;if(S.l45){S.lfree=false;S.lpen=false}render()},")
rep("const srcTag=e=>e.src==='Free'?' (free)':isPB(e)?' ('+e.src+')':'';","const srcTag=e=>e.src==='Free'?' (free)':e.src==='Penalty'?' (penalty)':isPB(e)?' ('+e.src+')':'';")
rep("""${S.l45?'✓ ':''}From a ${PBK()}</button></div>""","""${S.l45?'✓ ':''}From a ${PBK()}</button><button class="lbtn tog ${S.lpen?'on':''}" data-a="lpen" aria-pressed="${!!S.lpen}">${S.lpen?'✓ ':''}From a penalty</button></div>""")
rep("if(mine)P.src[e.src==='Free'?'Free':isPB(e)?'PB':'Play']+=v}","if(mine)P.src[e.src==='Free'||e.src==='Penalty'?'Free':isPB(e)?'PB':'Play']+=v}")
rep("${bar('Frees',P.src.Free)}","${bar('Frees, penalties',P.src.Free)}")
# 45 entry to shot % (and to score %)
rep("e45:ev.filter(e=>e.k==='e45'&&e.tm===tm).length,","e45:ev.filter(e=>e.k==='e45'&&e.tm===tm).length,...e45F(ev,tm),")
rep("e45:ev.filter(e=>e.k==='e45'&&e.tm===n).length,","e45:ev.filter(e=>e.k==='e45'&&e.tm===n).length,...e45F(ev,n),")
rep("['45 entries',a.e45,b.e45,a.e45,b.e45],","['45 entries',a.e45,b.e45,a.e45,b.e45],['45 entry to shot',a.e45?a.e45s+'/'+a.e45+' · '+pc(a.e45s,a.e45):'–',b.e45?b.e45s+'/'+b.e45+' · '+pc(b.e45s,b.e45):'–',a.e45?a.e45s/a.e45:0,b.e45?b.e45s/b.e45:0],")
rep("['45 entries',R.a.e45,R.b.e45],","['45 entries',R.a.e45,R.b.e45],['45 entry to shot',R.a.e45?`${R.a.e45s??0}/${R.a.e45} (${Math.round((R.a.e45s??0)/R.a.e45*100)}%)`:'–',R.b.e45?`${R.b.e45s??0}/${R.b.e45} (${Math.round((R.b.e45s??0)/R.b.e45*100)}%)`:'–'],")
rep("""<tr><th scope="row">Scores per 45 entry</th><td>${U.e45?Math.round(U.scores/U.e45*100)+'%':'—'}</td><td>${O.e45?Math.round(O.scores/O.e45*100)+'%':'—'}</td></tr>""",
    """<tr><th scope="row">45 entry to shot</th><td>${U.e45?`${U.e45s} of ${U.e45} (${Math.round(U.e45s/U.e45*100)}%)`:'—'}</td><td>${O.e45?`${O.e45s} of ${O.e45} (${Math.round(O.e45s/O.e45*100)}%)`:'—'}</td></tr><tr><th scope="row">45 entry to score</th><td>${U.e45?`${U.e45g} of ${U.e45} (${Math.round(U.e45g/U.e45*100)}%)`:'—'}</td><td>${O.e45?`${O.e45g} of ${O.e45} (${Math.round(O.e45g/O.e45*100)}%)`:'—'}</td></tr>""")
rep("if(U.e45>=4){const pe=Math.round(U.scores/U.e45*100);pts.push({t:pe>=50?'good':pe<35?'warn':'info',x:`45 entries: ${U.e45}, scoring from ${pe}% of them (${U.scores} scores)${O.e45?` · ${them} ${O.e45} entries`:''}.`})}",
    "if(U.e45>=4){const pe=Math.round(U.e45s/U.e45*100);pts.push({t:pe>=60?'good':pe<40?'warn':'info',x:`45 entries: ${U.e45}, a shot from ${pe}% of them (${U.e45s}) and a score from ${U.e45g}${O.e45?` · ${them} ${O.e45} entries, ${Math.round(O.e45s/O.e45*100)}% to a shot`:''}.`})}")
rep("['e45','45 entries','',1]];","['e45','45 entries','',1],['e45s','45 entry to shot','%',1]];")
rep("fc:U.fc,e45:U.e45}[k]??null}","fc:U.fc,e45:U.e45,e45s:U.e45?pctN(U.e45s,U.e45):null}[k]??null}")
rep("const TGTSUG={koOwn:66,koOpp:40,acc:66,pacc:60,wides:10,tol:15,fc:12};","const TGTSUG={koOwn:66,koOpp:40,acc:66,pacc:60,wides:10,tol:15,fc:12,e45s:60};")
# filters on the tags map
rep("const dots=m.ev.filter(e=>e.x!=null).map(","const mfOk=mapFilt(m),dots=m.ev.filter(e=>e.x!=null&&mfOk(e)).map(")
rep('    <div id="lpitch">','    ${mapBar(m)}<div id="lpitch">')
# video tagging: show the Sub button
rep("body.vidmode .ltag .subbar,","")
CSS='''<style>
.mfbar{display:flex;flex-direction:column;gap:6px;margin:4px 0 8px}.mfg{display:flex;flex-wrap:wrap;gap:6px}
.mfb{min-height:34px;padding:0 12px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:600 14px Barlow,sans-serif;cursor:pointer}
.mfb.on{background:var(--g);color:#fff;border-color:var(--g)}
body.vidmode .ltag .subbar{display:flex!important;margin:6px 0 0}body.vidmode .ltag .subbar>span{display:none}body.vidmode .ltag .subbar .subb{min-height:34px;background:rgba(255,255,255,.1);color:#fff;border-color:rgba(255,255,255,.35);opacity:calc(var(--vbo,.55) + .25)}
.lgrid.lgtog{grid-template-columns:repeat(3,minmax(0,1fr))!important}
</style>
</head>'''
rep('</head>',CSS)
# keyboard: U makes a sub in video tagging
rep("else if(lk==='b')vidHideT();","else if(lk==='b')vidHideT();else if(lk==='u')A.subOpen();")
rep("['B','hide or show the buttons']];","['B','hide or show the buttons'],['U','make a sub'],['O','off the woodwork']];")
rep("w:'wide',s:'short',t:'two',k:'kow'","w:'wide',s:'short',o:'post',t:'two',k:'kow'",2)
JS=r'''/* 45 entry to shot: after a team's 45 entry, did that team shoot before losing the ball? (within 45 seconds; turnovers, kickouts and the other team's play end it) */
function e45F(ev,tm){const l=[...ev].filter(e=>e.k!=='sub').sort((a,b)=>perOf(a).localeCompare(perOf(b))||(a.t||0)-(b.t||0)||(a.at||0)-(b.at||0));let s=0,g=0;
  l.forEach((e,i)=>{if(e.k!=='e45'||e.tm!==tm)return;for(let j=i+1;j<l.length;j++){const x=l[j];if(perOf(x)!==perOf(e)||(x.t||0)-(e.t||0)>45)break;
    if(x.k==='shot'){if(x.tm===tm){s++;if(PTS[x.o])g++}break}
    if(x.k==='ko'||(x.k==='e45'&&x.tm===tm)||(x.k==='tol'&&x.tm===tm)||(x.tm!==tm&&(x.k==='tow'||x.k==='e45')))break}});return{e45s:s,e45g:g}}
/* filters on the tags map */
function mapFilt(m){const f=S.mf||{},us=m.teams[0].name;return e=>(!f.tm||f.tm==='all'||(f.tm==='us')===(e.tm===us))&&(!f.per||f.per==='all'||perOf(e)===f.per)&&
  (!f.k||f.k==='all'||!!({sc:e.k==='shot'&&PTS[e.o],ms:e.k==='shot'&&!PTS[e.o],ko:e.k==='ko',to:e.k==='tow'||e.k==='tol',fc:['fc','yc','rc'].includes(e.k),e45:e.k==='e45'})[f.k])}
function mapBar(m){const f=S.mf||{},b=(g,v,l)=>{const on=(f[g]||'all')===v;return `<button type="button" class="mfb ${on?'on':''}" data-a="mf" data-id="${g}:${v}" aria-pressed="${on}">${l}</button>`};
  const pers=['1','2',...['3','4'].filter(p=>m.ev.some(e=>perOf(e)===p))],ok=mapFilt(m),all=m.ev.filter(e=>e.x!=null),shown=all.filter(ok).length,any=['tm','k','per'].some(g=>f[g]&&f[g]!=='all');
  return `<div class="mfbar" role="group" aria-label="Filter the map"><div class="mfg">${b('tm','all','Both teams')}${b('tm','us',esc(m.teams[0].name))}${b('tm','them',esc(m.teams[1].name))}</div>
   <div class="mfg">${b('k','all','Everything')}${b('k','sc','Scores')}${b('k','ms','Misses')}${b('k','ko',isStick()?'Puck-outs':'Kickouts')}${b('k','to','Turnovers')}${b('k','e45','45 entries')}${b('k','fc','Fouls &amp; cards')}</div>
   <div class="mfg">${b('per','all','Whole game')}${pers.map(p=>b('per',p,perShort(p))).join('')}${any?`<span class="small muted" style="align-self:center">Showing ${shown} of ${all.length}</span>`:''}</div></div>`}
Object.assign(A,{lpen:()=>{S.lpen=!S.lpen;if(S.lpen){S.lfree=false;S.l45=false}render()},mf:v=>{const[g,x]=String(v).split(':');S.mf={...(S.mf||{}),[g]:x};render()}});
'''
rep("render();init();\n}\n</script>", JS+"\nrender();init();\n}\n</script>")
open(path,'w',encoding='utf-8').write(H)
print('penalty, woodwork, video sub, map filters, 45 entry to shot added to',path)
