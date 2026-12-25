# Export XML: say clearly that it worked (a message pops up where you are, not at the top of the page), and use the phone's share sheet where downloads don't work.
import sys
path=sys.argv[1]
H=open(path,encoding='utf-8').read()
def rep(a,b):
    global H
    c=H.count(a)
    if c!=1: raise SystemExit('anchor found %d times: %r'%(c,a[:100]))
    H=H.replace(a,b)
if 'function xToast(' in H: raise SystemExit('already added')
rep("""  try{const u=URL.createObjectURL(new Blob([txt],{type:'application/xml'})),a=document.createElement('a');a.href=u;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),5000);S.xflash='Saved '+name+' to your Downloads.'}
  catch(e){S.xflash='Couldn’t save the file here.'}render()}""",
"""  try{const file=new File([txt],name,{type:'application/xml'});if(matchMedia('(pointer:coarse)').matches&&navigator.canShare&&navigator.canShare({files:[file]})){await navigator.share({files:[file],title:name});xToast('XML shared: '+name);return}}catch(e){if(e&&e.name==='AbortError')return}
  try{const u=URL.createObjectURL(new Blob([txt],{type:'application/xml'})),a=document.createElement('a');a.href=u;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),5000);xToast('Saved '+name+' to your Downloads')}
  catch(e){xToast('Couldn’t save the file here.')}}
function xToast(t){let el=document.getElementById('xtoast');if(!el){el=document.createElement('div');el.id='xtoast';el.className='xtoast';el.setAttribute('role','status');document.body.appendChild(el)}el.textContent='✓ '+t;el.classList.add('show');clearTimeout(xToast.t);xToast.t=setTimeout(()=>el.classList.remove('show'),5000)}""")
rep('</head>','''<style>.xtoast{position:fixed;left:50%;bottom:24px;transform:translate(-50%,20px);background:#14211a;color:#fff;padding:12px 18px;border-radius:12px;font:600 15px Barlow,sans-serif;box-shadow:0 8px 24px rgba(0,0,0,.3);z-index:80;opacity:0;pointer-events:none;transition:opacity .2s,transform .2s;max-width:92vw}.xtoast.show{opacity:1;transform:translate(-50%,0)}@media(prefers-reduced-motion:reduce){.xtoast{transition:none}}</style>
</head>''')
open(path,'w',encoding='utf-8').write(H)
print('XML export fix added to',path)
