# Switch ends on the tagging map: show your team attacking left, flipping by itself at half time. Positions are still saved as if attacking right.
import sys
path=sys.argv[1]
H=open(path,encoding='utf-8').read()
def rep(a,b,n=1):
    global H
    c=H.count(a)
    if c!=n: raise SystemExit('anchor found %d times: %r'%(c,a[:100]))
    H=H.replace(a,b)
if 'const endsFlip=' in H: raise SystemExit('already added')
rep("${esc(usN)} attack →","${esc(usN)} attack ${endsFlip(m)?'←':'→'} <button type=\"button\" class=\"lnkb\" data-a=\"lends\">Switch ends</button>",2)
rep("const q=pt.matrixTransform(s.getScreenCTM().inverse());\n  last.x=","const q=pt.matrixTransform(s.getScreenCTM().inverse());if(endsFlip(m)){q.x=145-q.x;q.y=90-q.y}\n  last.x=")
JS=r'''/* ---------- switch ends on the tagging map ---------- */
const endsFlip=m=>{if(!m)return false;const h=+((m.clock||{}).half||1),b=!!(m.ends&&m.ends.flip1);return h%2?b:!b};
function endsSync(){const f=view()==='live'&&pickFix('liveF'),m=f&&liveDoc(f.id);if(!m||!endsFlip(m))return;
  document.querySelectorAll('#lpitch svg, #lplace svg').forEach(s=>{if(s.dataset.flip)return;s.dataset.flip='1';const g=document.createElementNS('http://www.w3.org/2000/svg','g');g.setAttribute('transform','rotate(180 72.5 45)');
    [...s.childNodes].forEach(n=>{if(n.nodeName!=='defs'&&n.nodeName!=='title')g.appendChild(n)});s.appendChild(g);
    g.querySelectorAll('text').forEach(t=>{const x=+t.getAttribute('x')||0,y=+t.getAttribute('y')||0;t.setAttribute('transform',((t.getAttribute('transform')||'')+` rotate(180 ${x} ${y})`).trim())})})}
const _renderE=render;render=function(){_renderE();try{endsSync()}catch(e){}};
Object.assign(A,{lends:()=>{const f=pickFix('liveF'),m0=f&&liveDoc(f.id);if(!m0)return;const m=JSON.parse(JSON.stringify(m0)),h=+((m.clock||{}).half||1),now=endsFlip(m0),want=!now;m.ends={flip1:h%2?want:!want};liveSave(m);render()}});
'''
rep("render();init();\n}\n</script>", JS+"\nrender();init();\n}\n</script>")
open(path,'w',encoding='utf-8').write(H)
print('switch ends added to',path)
