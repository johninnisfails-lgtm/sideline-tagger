# Substitutions for Sideline View, the club apps and (via the build) the tagger.
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__))
path=sys.argv[1]
H=open(path,encoding='utf-8').read()
def rep(a,b):
    global H
    n=H.count(a)
    if n!=1: raise SystemExit('anchor found %d times: %r'%(n,a[:110]))
    H=H.replace(a,b)
if 'function subOpen(' in H: raise SystemExit('already added')
JS=open(os.path.join(HERE,'subs.js'),encoding='utf-8').read()
rep('</head>','''<style>
.subbar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0 2px}.subbar .subb{min-height:40px;padding:0 12px;gap:6px}.subb svg{width:18px;height:18px}
.ltag .pchip.bench{opacity:.45;order:1}.ltag .pchip.subbed{text-decoration:line-through}.ltag .pchip.came{box-shadow:inset 0 0 0 2px #f2b81d}
.ltag.nopl .subbar{display:none}
.subk{border:0;padding:0;margin:12px 0 0;display:flex;gap:16px;flex-wrap:wrap}.subk legend{margin-bottom:6px}.subk label{display:inline-flex;gap:6px;align-items:center;min-height:40px}
</style>
</head>''')
rep('ue:\'Unforced error\'};','ue:\'Unforced error\',sub:\'Substitution\'};')
rep('<div class="pchips">${chips}</div>','<div class="pchips">${chips}</div>${subBar(m,side)}')
rep('<div class="card"><h3>Coach’s notes</h3>','${subCard(f,m,pers)}<div class="card"><h3>Coach’s notes</h3>')
# exports
rep("e.k==='shot'?'Shot':e.k==='ko'?KO:(LEV[e.k]||[e.k])[0],\n      e.k==='shot'?(OUTL[e.o]||e.o||''):","e.k==='shot'?'Shot':e.k==='ko'?KO:e.k==='sub'?'Substitution':(LEV[e.k]||[e.k])[0],\n      e.k==='sub'?subTxt(e):e.k==='shot'?(OUTL[e.o]||e.o||''):")
rep("else if(e.k==='att')inst(st,10,'Team Attack',[['team',e.tm],['Period',per]])});","else if(e.k==='att')inst(st,10,'Team Attack',[['team',e.tm],['Period',per]]);\n      else if(e.k==='sub')inst(st,5,'Substitution',[['team',e.tm],['Period',per],['Player On',plTxt(e.on)],['Player Off',plTxt(e.off)]])});")
rep("'Yellow cards','Red cards']];","'Yellow cards','Red cards','Came on','Went off']];")
rep(",o.fc,o.y,o.r])});",",o.fc,o.y,o.r,o.per==='M'&&o.pl&&o.pl!==' TOTAL'?subTimes(m,o.tm,o.pl).on:'',o.per==='M'&&o.pl&&o.pl!==' TOTAL'?subTimes(m,o.tm,o.pl).off:''])});")
# player cards say when they came on or went off
rep("x.fillText(cardFit(x,`${q.tm} v ${us?C.them:C.usN}`,W-nx-60,'600 34px Barlow,sans-serif'),nx,346);",
    "x.fillText(cardFit(x,`${q.tm} v ${us?C.them:C.usN}`,W-nx-60,'600 34px Barlow,sans-serif'),nx,346);{const sb=subNote(C.m,q.tm,q.pl);if(sb){x.fillStyle='#f2b81d';x.font='700 28px Barlow,sans-serif';x.fillText(sb,nx,390)}}")
# naming numbers covers subs too; the tag list shows subs but doesn't edit them as a player
rep("m.ev.forEach(e=>{if(e.tm===tm&&e.pl&&e.pl.startsWith('#'))c[e.pl.slice(1)]=(c[e.pl.slice(1)]||0)+1});",
    "m.ev.forEach(e=>{if(e.tm!==tm)return;[e.pl,e.k==='sub'?e.on:'',e.k==='sub'?e.off:''].forEach(v=>{if(v&&v.startsWith('#'))c[v.slice(1)]=(c[v.slice(1)]||0)+1})});")
rep("m.ev.forEach(e=>{if(e.tm===tm[side]&&e.pl==='#'+num){e.pl=name;e.pnum=num;n++}});",
    "m.ev.forEach(e=>{if(e.tm!==tm[side])return;if(e.pl==='#'+num){e.pl=name;e.pnum=num;n++}if(e.k==='sub'){if(e.on==='#'+num){e.on=name;n++}if(e.off==='#'+num){e.off=name;n++}}});")
rep("""<button type="button" class="tgrow" data-a="tagEdit" data-id="${i}"><span class="small muted">${esc(tLab(perOf(e),e.t))}</span><span><b>${esc(tgLab(e))}</b> · ${esc(e.tm)}</span><span class="${e.pl?'':'muted'}">${esc(e.pl?plTxt(e.pl):'No player')}</span></button>""",
    """${e.k==='sub'?`<div class="tgrow" style="cursor:default"><span class="small muted">${esc(tLab(perOf(e),e.t))}</span><span><b>Sub</b> · ${esc(e.tm)}</span><span>${esc(subTxt(e))}</span></div>`:`<button type="button" class="tgrow" data-a="tagEdit" data-id="${i}"><span class="small muted">${esc(tLab(perOf(e),e.t))}</span><span><b>${esc(tgLab(e))}</b> · ${esc(e.tm)}</span><span class="${e.pl?'':'muted'}">${esc(e.pl?plTxt(e.pl):'No player')}</span></button>`}""")
# scouting file: off the bench
rep('<div class="card" style="margin-top:16px"><h3 style="font-size:24px">Games in this file</h3>','${scoutSubCard(S.scK)}<div class="card" style="margin-top:16px"><h3 style="font-size:24px">Games in this file</h3>')
rep("render();init();\n}\n</script>", JS+"\nrender();init();\n}\n</script>")
open(path,'w',encoding='utf-8').write(H)
print('subs added to',path)
