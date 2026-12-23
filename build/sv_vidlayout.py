# Tag from video, full screen: the video fills the screen, the tag buttons sit over it (see-through), and the map pops up after each tag.
import sys
path=sys.argv[1]
H=open(path,encoding='utf-8').read()
def rep(a,b):
    global H
    n=H.count(a)
    if n!=1: raise SystemExit('anchor found %d times: %r'%(n,a[:100]))
    H=H.replace(a,b)
if 'function vidHideT(' in H: raise SystemExit('already added')
CSS=r'''<style id="vidfull">
body.vidmode{padding-top:0!important;overflow:hidden}
body.vidmode .vidbox{inset:0!important;left:0!important;padding:0!important;background:#000;box-shadow:none}
body.vidmode .vidin{max-width:none;display:block;height:100vh;height:100dvh;position:relative}
body.vidmode .vidbox video{width:100vw;height:100vh;height:100dvh;max-height:none;border-radius:0;object-fit:contain;background:#000}
body.vidmode .vidc{position:absolute;top:0;left:0;right:0;z-index:2;padding:8px 14px 26px;gap:6px;background:linear-gradient(rgba(0,0,0,.55),rgba(0,0,0,.25) 70%,rgba(0,0,0,0));text-shadow:0 1px 3px rgba(0,0,0,.6);pointer-events:none}
body.vidmode .vidc>*{pointer-events:auto}
body.vidmode .vidc{display:flex;flex-wrap:wrap;align-items:center;column-gap:18px;row-gap:6px}body.vidmode .vidc .vidrow{flex:0 1 auto}body.vidmode .vidc .vidrow .sp{display:none}body.vidmode .vidkeys .vidkg{position:absolute;left:14px;right:14px;background:rgba(0,0,0,.85);padding:10px;border-radius:12px;margin-top:8px}
body.vidmode .vidc .btn{min-height:36px;padding:0 12px;font-size:14px;background:rgba(0,0,0,.35);color:#fff;border-color:rgba(255,255,255,.45)}
body.vidmode .vidc .btn:not(.ghost){background:rgba(31,209,122,.85);color:#06281a;border-color:transparent}
body.vidmode .vidc .vidchk{min-height:36px}
body.vidmode .ltag{position:fixed!important;left:max(1.5vw,10px);right:max(1.5vw,10px);bottom:62px;margin:0 auto!important;max-width:1180px;z-index:31;max-height:46vh;overflow:auto;
  background:rgba(8,16,12,.16);border:1px solid rgba(255,255,255,.14);border-left-width:1px;border-radius:16px;padding:8px 10px;box-shadow:none;}
body.vidmode .ltag .lvoice,body.vidmode .ltag .lwho,body.vidmode .ltag .lsec,body.vidmode .ltag .subbar,body.vidmode .ltag .hint1,body.vidmode .ltag>p{display:none!important}
body.vidmode .ltag .ltabs{margin:0 0 6px;gap:6px}body.vidmode .ltag .ltab{opacity:calc(var(--vbo,.55) + .25);min-height:36px;font-size:15px;background:rgba(255,255,255,.08);color:#fff;border-color:rgba(255,255,255,.3)}
body.vidmode .ltag .ltab.on{background:rgba(255,255,255,.6);color:#14211a}
body.vidmode .ltag .pchips{display:flex!important;flex-wrap:wrap;gap:5px;margin:0 0 6px}
body.vidmode .ltag .pchip{opacity:calc(var(--vbo,.55) + .25);min-width:38px;min-height:34px;padding:0 6px;background:rgba(255,255,255,.08);color:#fff;border-color:rgba(255,255,255,.3);text-shadow:0 1px 2px rgba(0,0,0,.5)}
body.vidmode .ltag .pchip.on{background:#f2b81d;color:#14211a}body.vidmode .ltag .pchip span{display:none}
body.vidmode .ltag .lgrid{display:flex!important;flex-wrap:wrap;gap:6px;margin:6px 0 0!important}
body.vidmode .ltag .lbtn{flex:1 1 110px;min-height:40px!important;font-size:14px!important;padding:2px 8px;opacity:var(--vbo,.55);text-shadow:0 1px 2px rgba(0,0,0,.35)}
body.vidmode .ltag .lbtn:hover,body.vidmode .ltag .lbtn:focus-visible{opacity:1}
body.vidmode .ltag .lbtn.tog{background:rgba(255,255,255,.06);color:#fff;border-color:rgba(255,255,255,.4)}body.vidmode .ltag .lbtn.tog.on{background:#f2b81d;color:#14211a;opacity:1}
body.vidmode.vidhide .ltag{display:none!important}
body.vidmode .vidop{display:inline-flex;align-items:center;gap:8px;font-size:14px}body.vidmode .vidop input{width:110px;accent-color:#1fd17a}
body.vidmode .lsheet{background:rgba(0,0,0,.28)}body.vidmode .lsheet-in{width:min(720px,94vw)}
@media(max-width:820px){body.vidmode .ltag{bottom:54px;max-height:50vh}body.vidmode .ltag .lbtn{flex-basis:90px}}
</style>
</head>'''
rep('</head>',CSS)
rep('<span class="sp"></span><button type="button" class="btn ghost" data-a="vidClose">Close video</button></div>',
    '<span class="sp"></span><label class="vidop" for="vidop">See-through<input id="vidop" type="range" min="0" max="85" step="5" value="${Math.round((100-(S.vidOp??55)))}" aria-valuetext="${Math.round(100-(S.vidOp??55))}% see-through"></label><button type="button" class="btn ghost" data-a="vidHide" aria-pressed="${!!S.vidHide}">${S.vidHide?\'Show buttons\':\'Hide buttons\'}</button><button type="button" class="btn ghost" data-a="vidClose">Close video</button></div>')
rep("['Z','undo the last tag']];","['Z','undo the last tag'],['B','hide or show the buttons']];")
rep("else if(lk==='f')A.lfree();","else if(lk==='b')vidHideT();else if(lk==='f')A.lfree();")
JS=r'''/* tag from video, full screen: hide or show the buttons over the video */
function vidHideT(){S.vidHide=!S.vidHide;document.body.classList.toggle('vidhide',!!S.vidHide);render()}
S.vidOp=(()=>{try{const v=+localStorage.getItem('vidOp');return v>=0&&v<=100&&localStorage.getItem('vidOp')!==null?v:55}catch(e){return 55}})();
const vidOpSet=()=>document.body.style.setProperty('--vbo',(Math.max(0,Math.min(100,S.vidOp))/100).toFixed(2));
document.addEventListener('input',e=>{if(e.target.id!=='vidop')return;S.vidOp=100-(+e.target.value);try{localStorage.setItem('vidOp',S.vidOp)}catch(x){}vidOpSet()});
const _renderV=render;render=function(){_renderV();try{vidOpSet();document.body.classList.toggle('vidhide',!!S.vidHide&&document.body.classList.contains('vidmode'))}catch(e){}};
Object.assign(A,{vidHide:()=>vidHideT()});
'''
rep("render();init();\n}\n</script>", JS+"\nrender();init();\n}\n</script>")
open(path,'w',encoding='utf-8').write(H)
print('full-screen video tagging added to',path)
