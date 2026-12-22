# Roomier tagging screen for Sideline View (the tagger is built from it): match mode, More menu, optional player numbers, tighter buttons.
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__))
path=sys.argv[1]
H=open(path,encoding='utf-8').read()
def rep(a,b):
    global H
    n=H.count(a)
    if n!=1: raise SystemExit('anchor found %d times: %r'%(n,a[:100]))
    H=H.replace(a,b)
if 'function moreOpen(' in H: raise SystemExit('already added')
JS=open(os.path.join(HERE,'compact.js'),encoding='utf-8').read()
DOTS='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="5" cy="12" r="2" fill="currentColor"/><circle cx="12" cy="12" r="2" fill="currentColor"/><circle cx="19" cy="12" r="2" fill="currentColor"/></svg>'
EXIT='<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>'
CSS=r'''<style>
.ltag .lvoice{flex-wrap:nowrap}.ltag .lvoice .lvb{flex:1 1 0;justify-content:center;min-width:0;padding-left:8px;padding-right:8px}
.ltag .lbtn{min-height:52px}
.lgrid.lg3{grid-template-columns:repeat(3,minmax(0,1fr))}
.lgrid.lgtog{grid-template-columns:repeat(2,minmax(0,1fr));margin-top:8px!important}.ltag .lgtog .lbtn{min-height:44px;font-size:15px}
.ltag.nopl .pchips,.ltag.nopl .lsec:has(+ .pchips){display:none}
@media(max-width:560px){.ltag .pchips{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:5px}.ltag .pchip{min-width:0;padding:0 1px}.ltag .pchip span{max-width:100%}.ltag .lbtn{font-size:16px;padding:4px}.ltag .ltab{min-height:48px}}
body.lfocus>header,body.lfocus>nav,body.lfocus #main>.head,body.lfocus .lscore{display:none!important}
body.lfocus{display:block!important;padding-top:58px}
body.lfocus .lbar{display:flex!important}
.lbx{flex:none;width:40px;height:38px;border-radius:10px;border:0;background:rgba(255,255,255,.16);color:#fff;display:grid;place-items:center;cursor:pointer}.lbx svg{width:20px;height:20px}
.lfocb{background:var(--g);color:#fff}
.mgrid{display:grid;grid-template-columns:1fr 1fr;gap:8px}.mgrid .btn{display:flex;align-items:center;justify-content:center;text-align:center;min-height:48px}
.msw{display:flex;align-items:center;gap:12px;width:100%;text-align:left;background:none;border:0;border-top:1px solid var(--line);padding:10px 0;min-height:56px;cursor:pointer;color:var(--ink);font:inherit}
.msw span{flex:1;display:flex;flex-direction:column}.msw small{color:var(--mut);font-size:13px}
.msw i{flex:none;width:46px;height:28px;border-radius:14px;background:#c9d2cc;position:relative;transition:background .15s}.msw i::after{content:"";position:absolute;top:3px;left:3px;width:22px;height:22px;border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.3);transition:left .15s}
.msw[aria-checked="true"] i{background:var(--g)}.msw[aria-checked="true"] i::after{left:21px}
@media(prefers-reduced-motion:reduce){.msw i,.msw i::after{transition:none}}
</style>
</head>'''
rep('</head>',CSS)
# tools row: Voice, Grid, More
rep('<span>${S.voice?\'Voice on\':\'Voice tagging\'}</span>','<span>${S.voice?\'Voice on\':\'Voice\'}</span>')
rep('<button class="btn ghost lvb" data-a="pairOpen">Two phones</button><button class="btn ghost lvb" data-a="vidOpen">Tag from video</button></div>${vBar()}',
    '<button class="btn ghost lvb" data-a="lmore" aria-haspopup="dialog">'+DOTS+'<span>More</span></button></div>${vBar()}')
# player numbers can be switched off
rep('<div class="card ltag ${side===\'us\'?\'us\':\'opp\'}">','<div class="card ltag ${side===\'us\'?\'us\':\'opp\'}${tagPl()?\'\':\' nopl\'}">')
# settings move into More
rep("""<label class="lask"><input type="checkbox" data-a="lask" ${ask?'checked':''}> Ask where on the pitch after each tag</label>${tip('where')}${!dual||mySide==='both'?`<div class="lqopt"><label class="lask"><input type="checkbox" data-a="xTog" data-id="autoSw" ${xGet('autoSw')!=='0'?'checked':''}> Switch team automatically when the ball changes hands</label></div>`:''}""",'')
# shots three to a row, with the free and 45 toggles on their own row
rep('<div class="lgrid">${codeShots()','<div class="lgrid lg3">${codeShots()')
rep("${LEV[k][0]}</button>`).join('')}\n     <button class=\"lbtn tog ${S.lfree","${LEV[k][0]}</button>`).join('')}</div>\n     <div class=\"lgrid lgtog\"><button class=\"lbtn tog ${S.lfree")
rep("<div class=\"lgrid\">${['fc','yc','rc']","<div class=\"lgrid lg3\">${['fc','yc','rc']")
# slim scoreboard bar: reachable in match mode, with a way back to the full view
rep("""<button class="btn ${c.run?'ghost':''}" data-a="lclock" tabindex="-1">${c.run?'Pause':'Start'}</button></div>""",
    """<button class="btn ${c.run?'ghost':''}" data-a="lclock"${S.lfoc?'':' tabindex="-1"'}>${c.run?'Pause':'Start'}</button>${S.lfoc?'<button type="button" class="lbx" data-a="lfoc" aria-label="Leave match mode" title="Leave match mode">"""+EXIT+"""</button>':''}</div>""")
rep('<button class="btn ghost sumb" data-a="ltalGo">Live stats ↓</button></div>','<button class="btn sumb lfocb" data-a="lfoc">Match mode</button></div>')
rep("const on=sc.getBoundingClientRect().bottom<0;","const on=document.body.classList.contains('lfocus')||sc.getBoundingClientRect().bottom<0;")
rep("render();init();\n}\n</script>", JS+"\nrender();init();\n}\n</script>")
open(path,'w',encoding='utf-8').write(H)
print('roomier tagging screen added to',path)
