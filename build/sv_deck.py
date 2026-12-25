# Post-match presentation: slides from the tagged game, shared as a PDF or PowerPoint.
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__))
path=sys.argv[1]
H=open(path,encoding='utf-8').read()
def rep(a,b,n=1):
    global H
    c=H.count(a)
    if c!=n: raise SystemExit('anchor found %d times: %r'%(c,a[:100]))
    H=H.replace(a,b)
if 'function dkOpen(' in H: raise SystemExit('already added')
JS=open(os.path.join(HERE,'deck.js'),encoding='utf-8').read()
rep('</head>','''<style>
.dkview{position:relative;background:#000;border-radius:12px;overflow:hidden;aspect-ratio:16/9;display:flex;align-items:center;justify-content:center}
.dkview img{width:100%;height:100%;object-fit:contain;display:block}
.dknav{position:absolute;top:50%;transform:translateY(-50%);width:48px;height:64px;border:0;border-radius:12px;background:rgba(0,0,0,.45);color:#fff;font:700 36px Barlow,sans-serif;cursor:pointer}
.dknav.prev{left:8px}.dknav.next{right:8px}.dknav:disabled{opacity:.25;cursor:default}
.dkview:fullscreen{border-radius:0}.dkview:fullscreen .dknav{width:64px;height:96px}
</style>
</head>''')
rep("""<button class="btn ghost" data-a="nmOpen" ${empty?'disabled':''}>Name players</button>""","""${kind==='ft'?`<button class="btn" data-a="dkOpen" ${empty?'disabled':''}>Presentation</button>`:''}<button class="btn ghost" data-a="nmOpen" ${empty?'disabled':''}>Name players</button>""")
rep("${b('tags','Edit tags')}","${b('tags','Edit tags')}${b('deck','Match presentation')}")
rep("tags:()=>A.tagsOpen()}[k]","tags:()=>A.tagsOpen(),deck:()=>A.dkOpen()}[k]")
rep("render();init();\n}\n</script>", JS+"\nrender();init();\n}\n</script>")
open(path,'w',encoding='utf-8').write(H)
print('presentation added to',path)
