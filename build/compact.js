/* ---------- roomier tagging screen: match mode, the More menu and optional player numbers ---------- */
const MOREX=[];
const tagPl=()=>xGet('tagPl')!=='0';
S.lfoc=(()=>{try{return localStorage.getItem('lfocus')==='1'}catch(e){return false}})();
function lfocSet(on){S.lfoc=!!on;if(!on)S.lfocNo=1;try{localStorage.setItem('lfocus',on?'1':'0')}catch(e){}render();window.scrollTo(0,0)}
function lfocSync(){const f=view()==='live'&&pickFix('liveF'),m=f&&liveDoc(f.id),on=!!(S.lfoc&&m&&!(m.mode==='dual'&&!tagSide(m)));
  document.body.classList.toggle('lfocus',on);lbarUpd()}
const _renderC=render;render=function(){_renderC();try{lfocSync()}catch(e){}};
function moreOpen(){const f=pickFix('liveF'),m=f&&liveDoc(f.id);if(!m)return;const half=(m.clock||{}).half||1,dual=m.mode==='dual',mySide=tagSide(m);
  const b=(k,l)=>`<button type="button" class="btn ghost" data-a="lmoreGo" data-id="${k}">${l}</button>`;
  const sw=(k,on,l,sub)=>`<button type="button" class="msw" data-a="lmoreT" data-id="${k}" role="switch" aria-checked="${on}"><span><b>${l}</b><small>${sub}</small></span><i aria-hidden="true"></i></button>`;
  modal(`<h3>More</h3>
   <div class="lsec" style="margin-top:0">This match</div><div class="mgrid">${b('lhalf',half===1?'Start 2nd half':'Back to 1st half')}${b('ht','Half-time summary')}${b('ft','Full-time summary')}${b('stats','Live stats')}${b('rclock','Reset clock')}${b('rscore','Reset score')}${b('names','Name the numbers')}${b('tags','Edit tags')}</div>
   <div class="lsec">Tools</div><div class="mgrid">${b('pair','Two phones')}${b('vid','Tag from video')}${MOREX.map(fn=>fn(m)).join('')}</div>
   <div class="lsec">Settings</div>
   ${sw('focus',!!S.lfoc,'Match mode','Hides the menus and keeps a slim scoreboard at the top')}
   ${sw('tagPl',tagPl(),'Tag players','Show player numbers to tap before each tag')}
   ${sw('ask',askWhere(),'Ask where on the pitch','After each tag, tap where it happened')}
   ${!dual||mySide==='both'?sw('autoSw',xGet('autoSw')!=='0','Switch team automatically','When the ball changes hands'):''}
   <div class="acts"><span class="sp"></span><button type="button" class="btn" data-a="closeM">Done</button></div>`)}
function moreGo(k){closeM();const go={lhalf:()=>A.lhalf(),ht:()=>A.lsum('ht'),ft:()=>A.lsum('ft'),stats:()=>A.ltalGo(),rclock:()=>A.lrstClock(),rscore:()=>A.lrstScore(),pair:()=>A.pairOpen(),vid:()=>A.vidOpen(),names:()=>A.nmOpen(),tags:()=>A.tagsOpen()}[k];if(go)go()}
function moreT(k){if(k==='focus')lfocSet(!S.lfoc);
  else if(k==='tagPl'){const on=tagPl();xSet('tagPl',on?'0':'1');if(on)S.lpl=null}
  else if(k==='ask'){try{localStorage.setItem('tagAskWhere',askWhere()?'0':'1')}catch(e){}}
  else if(k==='autoSw')xSet('autoSw',xGet('autoSw')!=='0'?'0':'1');
  render();moreOpen()}
const _lclockC=A.lclock;
Object.assign(A,{lmore:()=>moreOpen(),lmoreGo:k=>moreGo(k),lmoreT:k=>moreT(k),lfoc:()=>lfocSet(!S.lfoc),
  lclock:(...a)=>{const f=pickFix('liveF'),m=f&&liveDoc(f.id),was=!!(m&&m.clock&&m.clock.run);_lclockC(...a);
    if(m&&!was&&!S.lfoc&&!S.lfocNo&&window.matchMedia&&matchMedia('(max-width: 820px)').matches)lfocSet(true)}});
