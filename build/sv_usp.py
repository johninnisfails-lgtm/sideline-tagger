# Adds two phones, scouting file, tagging from video and player cards to Sideline View.
# The standalone tagger is built from Sideline View, so it gets them too (build/usp_steps.py adds the tagger-only bits).
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__))
path=sys.argv[1]
H=open(path,encoding='utf-8').read()
def rep(a,b):
    global H
    n=H.count(a)
    if n!=1: raise SystemExit('anchor found %d times: %r'%(n,a[:90]))
    H=H.replace(a,b)
if 'function pairOpen(' in H: raise SystemExit('already added')
JS=open(os.path.join(HERE,'usp.js'),encoding='utf-8').read()
CSS=r'''<style>
.pairb{display:grid;gap:10px;grid-template-columns:1fr 1fr;margin:0 0 6px}.pairb .btn{min-height:56px;justify-content:center}
@media(max-width:480px){.pairb{grid-template-columns:1fr}}
.pairqr{background:#fff;border-radius:12px;padding:8px;max-width:360px;margin:0 auto}.pairqr svg{display:block;width:100%;height:auto}
.pairv{background:#000;border-radius:12px;overflow:hidden;aspect-ratio:4/3;max-width:420px;margin:0 auto}.pairv video{width:100%;height:100%;object-fit:cover;display:block}
.vidbox{position:fixed;top:0;left:0;right:0;z-index:30;background:#0b1a12;padding:8px max(2vw,8px);box-shadow:0 4px 14px rgba(0,0,0,.3)}body.vidmode{padding-top:var(--vidh,0px)}body.vidmode .lbar{display:none!important}@media(min-width:900px){.vidbox{left:210px}body.vidmode nav{top:var(--vidh,0px);height:calc(100vh - var(--vidh,0px))}}.vidin{max-width:1280px;margin:auto;display:grid;gap:8px;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);align-items:start}
.vidbox video{width:100%;max-height:52vh;background:#000;border-radius:10px;display:block}
.vidc{color:#fff;display:grid;gap:8px;font-size:15px}.vidc .btn.ghost{color:#fff;border-color:rgba(255,255,255,.45)}.vidc .lnkb{color:#9fe3b9}.vidc .muted{color:rgba(255,255,255,.7)}
.vidrow{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.vidclk{font:800 22px 'Barlow Condensed',sans-serif}.vidsc{font:800 20px 'Barlow Condensed',sans-serif;color:#9fe3b9}.vidnum{background:#f2b81d;color:#14211a;border-radius:8px;padding:2px 10px;font-weight:800}
.vidchk{display:inline-flex;gap:8px;align-items:center;min-height:44px;white-space:nowrap}.vidchk input{width:22px!important;height:22px!important;min-height:0!important;margin:0;flex:none}.vidkeys summary{cursor:pointer;min-height:32px;font-weight:600}.vidkg{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:4px 12px;margin-top:6px;font-size:14px}
.vidkg kbd{display:inline-block;min-width:22px;padding:1px 6px;border-radius:6px;background:#fff;color:#14211a;font:700 13px Barlow,sans-serif;text-align:center}
@media(max-width:820px){.vidin{grid-template-columns:1fr}.vidbox video{max-height:34vh}.vidkeys{display:none}}
.plcg{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}.btn.plcb{display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:0;min-height:56px;text-align:left}.plcb b,.plcb span{display:block}
.scsrc{display:grid;grid-template-columns:90px 1fr auto;gap:10px;align-items:center;margin:8px 0}.scbar{height:14px;border-radius:7px;background:#e6ece8;overflow:hidden}.scbar i{display:block;height:100%;background:#0a6a38}
.schead h2{font-family:'Barlow Condensed',sans-serif;font-weight:800}
@media print{body.pscout .top,body.pscout #nav,body.pscout .noprint,body.pscout .banner,body.pscout .vidbox,body.pscout footer{display:none!important}body.pscout .card{break-inside:avoid;box-shadow:none;border:1px solid #c9d2cc}body.pscout{background:#fff}}
</style>
</head>'''
rep('</head>', CSS)
rep('x:null,y:null,at:Date.now()};', 'x:null,y:null,at:Date.now(),...vidStamp()};')
rep('<span>Grid</span></button></div>${vBar()}', '<span>Grid</span></button><button class="btn ghost lvb" data-a="pairOpen">Two phones</button><button class="btn ghost lvb" data-a="vidOpen">Tag from video</button></div>${vBar()}')
rep('<div class="lvoice">', '${S.pairFlash?`<div class="banner"><span>${esc(S.pairFlash)}</span><span class="sp" style="flex:1"></span><button class="btn ghost" data-a="pairOk">OK</button></div>`:\'\'}<div class="lvoice">')
rep('<p class="small" id="cardmsg" role="status"></p>', '${plCardList(C)}<p class="small" id="cardmsg" role="status"></p>')
rep("(CARDS.find(c=>c[0]===which)||[,''])[1]", "(CARDS.find(c=>c[0]===which)||[,String(which).startsWith('pl:')?plLabel(which):''])[1]")
rep("'Pitch Y (0–90)']];", "'Pitch Y (0–90)','Video time']];")
rep("e.y==null?'':Math.round(e.y*10)/10])});", "e.y==null?'':Math.round(e.y*10)/10,e.vt==null?'':vtFmt(e.vt)])});")
rep('<h2>Analysis</h2><span class="sp"></span>', '<h2>Analysis</h2><span class="sp"></span><a class="btn" href="#scout">Scouting file</a>')
rep("render();init();\n}\n</script>", JS+"\nrender();init();\n}\n</script>")
open(path,'w',encoding='utf-8').write(H)
print('added extras to',path)
