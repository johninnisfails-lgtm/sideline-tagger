# Name the numbers + edit single tags, for Sideline View, the club apps and (via the build) the tagger.
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__))
path=sys.argv[1]
H=open(path,encoding='utf-8').read()
def rep(a,b):
    global H
    n=H.count(a)
    if n!=1: raise SystemExit('anchor found %d times: %r'%(n,a[:100]))
    H=H.replace(a,b)
if 'function nmOpen(' in H: raise SystemExit('already added')
JS=open(os.path.join(HERE,'names.js'),encoding='utf-8').read()
rep('</head>','''<style>
.nmrows{display:grid;grid-template-columns:minmax(90px,auto) 1fr;gap:8px 12px;align-items:center;margin-bottom:6px}
.nmrow{display:flex;flex-direction:column;line-height:1.2}.nmrows input{width:100%;min-height:44px}
.tglist{display:flex;flex-direction:column;max-height:60vh;overflow:auto;border-top:1px solid var(--line)}
.tgrow{display:grid;grid-template-columns:58px 1fr auto;gap:10px;align-items:center;text-align:left;background:none;border:0;border-bottom:1px solid var(--line);padding:10px 4px;min-height:48px;cursor:pointer;color:var(--ink);font:inherit}
.tgrow:hover{background:rgba(10,106,56,.06)}
</style>
</head>''')
rep("${b('rscore','Reset score')}</div>","${b('rscore','Reset score')}${b('names','Name the numbers')}${b('tags','Edit tags')}</div>")
rep("vid:()=>A.vidOpen()}[k]","vid:()=>A.vidOpen(),names:()=>A.nmOpen(),tags:()=>A.tagsOpen()}[k]")
rep("""<button class="btn ghost" data-a="cardOpen" data-id="${kind}" ${empty?'disabled':''}>Share image</button>""",
    """<button class="btn ghost" data-a="nmOpen" ${empty?'disabled':''}>Name players</button><button class="btn ghost" data-a="cardOpen" data-id="${kind}" ${empty?'disabled':''}>Share image</button>""")
rep("render();init();\n}\n</script>", JS+"\nrender();init();\n}\n</script>")
open(path,'w',encoding='utf-8').write(H)
print('names added to',path)
