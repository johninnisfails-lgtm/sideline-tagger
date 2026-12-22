/* ================= tagger extras: two phones, scouting file, tagging from video, player cards ================= */

/* ---------- small helpers ---------- */
const libLoad=src=>new Promise((res,rej)=>{if(document.querySelector('script[data-lib="'+src+'"]'))return res();const s=document.createElement('script');s.src=src;s.dataset.lib=src;s.onload=()=>res();s.onerror=()=>rej(new Error('lib'));document.head.appendChild(s)});
const b64e=u8=>{let s='';for(let i=0;i<u8.length;i+=0x8000)s+=String.fromCharCode.apply(null,u8.subarray(i,i+0x8000));return btoa(s)};
const b64d=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
async function zip64(str){const u=new TextEncoder().encode(str);if(typeof CompressionStream==='undefined')return'p'+b64e(u);
  const st=new Blob([u]).stream().pipeThrough(new CompressionStream('deflate-raw'));return'z'+b64e(new Uint8Array(await new Response(st).arrayBuffer()))}
async function unzip64(s){const u=b64d(s.slice(1));if(s[0]==='p')return new TextDecoder().decode(u);
  if(typeof DecompressionStream==='undefined')throw new Error('This phone’s browser is too old to read that code. Use “Send as a file” on the other phone instead.');
  const st=new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw'));return await new Response(st).text()}
const xsafe=t=>String(t||'').replace(/[^A-Za-z0-9 \-]/g,'').replace(/\s+/g,' ').trim();
const plTxt=pl=>!pl?'Not named':pl.startsWith('#')?'No. '+pl.slice(1):pl;
const gp=(g,p)=>g+'-'+p;
function modal(html,wide){$('#mdl').innerHTML=`<div class="mod"${wide?' style="max-width:760px"':''} role="dialog">${html}</div>`;$('#mdl').classList.add('show')}

/* ---------- two phones: join up two phones’ tags for one game, no internet needed ---------- */
const PAIR={frames:[],i:0,timer:null,stream:null,got:{},sid:'',n:0,loop:0,det:null,cv:null};
function pairStop(){clearInterval(PAIR.timer);PAIR.timer=null;cancelAnimationFrame(PAIR.loop);PAIR.loop=0;if(PAIR.stream){PAIR.stream.getTracks().forEach(t=>t.stop());PAIR.stream=null}}
const _closeM=closeM;closeM=function(){pairStop();_closeM()};
function pairGame(){const f=pickFix('liveF');return f&&liveDoc(f.id)}
function pairPack(m){return{app:'svt-pair',v:1,code:CODE(),date:m.date||today(),comp:m.comp||'',teams:m.teams.map(t=>t.name),oneoff:!!m.oneoff,roster:m.roster||null,
  ev:(m.ev||[]).map(e=>{const o={...e};delete o._src;return o})}}
function pairOpen(){pairStop();const m=pairGame();
  modal(`<h3>Tag with two phones</h3>
   <p style="margin:0 0 10px">Two people can tag the same game on two phones and join the tags up afterwards. No internet or account is needed.</p>
   <ol class="small" style="margin:0 0 14px;padding-left:20px;line-height:1.5"><li>Agree who tags what. For example, one phone tags shots and the other tags kickouts and turnovers, or one phone tags each team.</li><li>Both phones start their clock at the throw-in.</li><li>At half time or full time, one phone taps <b>Send my tags</b> and the other taps <b>Get the other phone’s tags</b>.</li></ol>
   <div class="pairb"><button type="button" class="btn" data-a="pairSend"${m&&m.ev.length?'':' disabled'}>Send my tags</button><button type="button" class="btn" data-a="pairScan">Get the other phone’s tags</button></div>
   ${m&&m.ev.length?'':'<p class="small muted">Tag something in this game first, then you can send it.</p>'}
   <div class="acts"><span class="sp"></span><button type="button" class="btn ghost" data-a="closeM">Close</button></div>`)}
async function pairSend(){const m=pairGame();if(!m||!m.ev.length)return;pairStop();
  modal(`<h3>Send my tags</h3><p class="small muted" id="pairmsg" style="margin:-6px 0 10px">Getting the code ready…</p><div id="pairqr" class="pairqr" aria-label="Code for the other phone to scan"></div>
   <p class="small" id="pairstep" role="status" style="text-align:center;margin:8px 0 0"></p>
   <p class="small muted" style="margin:12px 0 0">On the other phone, tap <b>Two phones</b>, then <b>Get the other phone’s tags</b>, and point it at this screen. Keep this screen bright. It takes a few seconds.</p>
   <div class="acts"><button type="button" class="btn ghost" data-a="pairFile">Send as a file instead</button><span class="sp"></span><button type="button" class="btn ghost" data-a="closeM">Done</button></div>`);
  try{await libLoad('libs/qrcode.min.js')}catch(e){const el=$('#pairmsg');if(el)el.textContent='The code maker didn’t load. Use “Send as a file instead”.';return}
  const data=await zip64(JSON.stringify(pairPack(m))),size=420,sid=Math.random().toString(36).slice(2,6),n=Math.ceil(data.length/size);
  PAIR.frames=Array.from({length:n},(_,i)=>`SVT1|${sid}|${i+1}|${n}|${data.slice(i*size,(i+1)*size)}`);PAIR.i=0;
  const draw=()=>{const box=$('#pairqr');if(!box){pairStop();return}const q=window.qrcode(0,'L');q.addData(PAIR.frames[PAIR.i],'Byte');q.make();box.innerHTML=q.createSvgTag({cellSize:4,margin:4,scalable:true});
    const st=$('#pairstep');if(st)st.textContent=n>1?`Code ${PAIR.i+1} of ${n}, changing by itself`:'';PAIR.i=(PAIR.i+1)%n};
  const msg=$('#pairmsg');if(msg)msg.textContent=`${m.ev.length} tag${m.ev.length===1?'':'s'} from ${m.teams[0].name} v ${m.teams[1].name}.`;
  draw();if(n>1)PAIR.timer=setInterval(draw,450)}
async function pairFile(){const m=pairGame();if(!m)return;const p=pairPack(m),nm=xsafe(`Tags ${m.teams[0].name} v ${m.teams[1].name}`)+'.json',txt=JSON.stringify(p);
  try{const file=new File([txt],nm,{type:'application/json'});if(navigator.canShare&&navigator.canShare({files:[file]})){await navigator.share({files:[file],title:'Tags for the other phone'});return}}catch(e){if(e&&e.name==='AbortError')return}
  await xDownload(nm,new TextEncoder().encode(txt),'application/json')}
async function pairScan(){pairStop();PAIR.got={};PAIR.sid='';PAIR.n=0;
  modal(`<h3>Get the other phone’s tags</h3><p class="small muted" style="margin:-6px 0 10px">Point this phone’s camera at the code on the other phone.</p>
   <div class="pairv"><video id="pairv" playsinline muted autoplay></video></div><p id="pairst" role="status" style="font-weight:700;margin:10px 0 0">Starting the camera…</p>
   <div class="acts"><label class="btn ghost" for="pairf" style="cursor:pointer">Open a file instead</label><input id="pairf" type="file" accept=".json,application/json" style="position:absolute;width:1px;height:1px;opacity:0"><span class="sp"></span><button type="button" class="btn ghost" data-a="closeM">Cancel</button></div>`);
  const st=t=>{const e=$('#pairst');if(e)e.textContent=t};
  try{PAIR.stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'},audio:false})}catch(e){st('The camera isn’t available. Allow the camera for this site, or on the other phone tap “Send as a file instead”.');return}
  const v=$('#pairv');if(!v){pairStop();return}v.srcObject=PAIR.stream;try{await v.play()}catch(e){}
  PAIR.det=null;try{if('BarcodeDetector' in window&&(await window.BarcodeDetector.getSupportedFormats()).includes('qr_code'))PAIR.det=new window.BarcodeDetector({formats:['qr_code']})}catch(e){}
  if(!PAIR.det){try{await libLoad('libs/jsqr.min.js')}catch(e){st('The code reader didn’t load. Use “Open a file instead”.');return}}
  st('Looking for the code…');PAIR.cv=document.createElement('canvas');let last=0,busy=false;
  const tick=async ts=>{if(!PAIR.stream)return;PAIR.loop=requestAnimationFrame(tick);if(busy||ts-last<110||v.readyState<2)return;last=ts;busy=true;
    try{let txt=null;if(PAIR.det){const r=await PAIR.det.detect(v);txt=r[0]&&r[0].rawValue}
      else{const w=Math.min(720,v.videoWidth),h=Math.round(v.videoHeight*w/v.videoWidth);PAIR.cv.width=w;PAIR.cv.height=h;const x=PAIR.cv.getContext('2d',{willReadFrequently:true});x.drawImage(v,0,0,w,h);const r=window.jsQR(x.getImageData(0,0,w,h).data,w,h,{inversionAttempts:'dontInvert'});txt=r&&r.data}
      if(txt)await pairFrame(txt,st)}catch(e){}busy=false};
  PAIR.loop=requestAnimationFrame(tick)}
async function pairFrame(txt,st){const m=/^SVT1\|(\w+)\|(\d+)\|(\d+)\|(.*)$/s.exec(txt);if(!m){st('That isn’t a code from the tagger.');return}
  const[,sid,i,n,chunk]=m;if(sid!==PAIR.sid){PAIR.sid=sid;PAIR.got={};PAIR.n=+n}PAIR.got[i]=chunk;const have=Object.keys(PAIR.got).length;
  if(have<PAIR.n){st(`Got ${have} of ${PAIR.n} codes. Keep pointing at the other phone…`);return}
  pairStop();st('Got them all. Reading the tags…');let data='';for(let k=1;k<=PAIR.n;k++)data+=PAIR.got[k];
  try{pairReceive(JSON.parse(await unzip64(data)))}catch(e){st(e.message&&e.message.includes('too old')?e.message:'Those codes couldn’t be read. Try again, or send a file instead.')}}
function pairSniff(txt){try{const p=JSON.parse(txt);if(p&&p.app==='svt-pair'){pairReceive(p);return true}}catch(e){}return false}
const sameGame=(m,p)=>{const a=m.teams.map(t=>slug(t.name)),b=p.teams.map(slug);return a.includes(b[0])&&a.includes(b[1])};
function pairReceive(p){if(!p||p.app!=='svt-pair'||!Array.isArray(p.ev)||!Array.isArray(p.teams)||p.teams.length!==2){S.pairErr='That isn’t a tags file from the tagger.';modal(`<h3>Two phones</h3><p>${S.pairErr}</p><div class="acts"><span class="sp"></span><button type="button" class="btn ghost" data-a="closeM">Close</button></div>`);return}
  pairStop();S.pairIn=p;const games=T.matches.filter(m=>m.live).sort((a,b)=>(b.date||'').localeCompare(a.date||''));const cur=pairGame();
  const def=(cur&&sameGame(cur,p)&&cur)||games.find(m=>sameGame(m,p)&&m.date===p.date)||games.find(m=>sameGame(m,p))||null;
  const sc=n=>{let g=0,q=0;p.ev.forEach(e=>{if(e.k==='shot'&&e.tm===n){if(e.o==='goal')g++;else q+=PTS[e.o]||0}});return gp(g,q)};
  const lab=m=>`${fD(m.date)} · ${m.teams[0].name} v ${m.teams[1].name} (${m.ev.length} tag${m.ev.length===1?'':'s'})`;
  modal(`<h3>Add the other phone’s tags</h3>
   <p style="margin:0 0 6px"><b>${esc(p.teams[0])} ${sc(p.teams[0])} v ${esc(p.teams[1])} ${sc(p.teams[1])}</b></p><p class="small muted" style="margin:0 0 14px">${p.ev.length} tag${p.ev.length===1?'':'s'} from the other phone. Tags this phone already has are skipped, so it’s safe to do this again at full time.</p>
   <label class="small" for="pairto"><b>Add them to</b></label><select id="pairto" style="width:100%;margin:6px 0 4px">${games.map(m=>`<option value="${esc(m.id)}" ${def&&def.id===m.id?'selected':''}>${esc(lab(m))}</option>`).join('')}<option value="new" ${def?'':'selected'}>A new game on this phone</option></select>
   <div class="acts"><button type="button" class="btn" data-a="pairMerge">Add the tags</button><span class="sp"></span><button type="button" class="btn ghost" data-a="closeM">Cancel</button></div>`)}
function pairMerge(){const p=S.pairIn;if(!p)return;const sel=$('#pairto'),to=sel?sel.value:'new';let m0=to==='new'?null:T.matches.find(m=>m.id===to);
  if(!m0){const one=p.oneoff||!CLUB.set,fx=one?{id:uid(),oneoff:true,home:p.teams[0],opp:p.teams[1],date:p.date||today(),comp:p.comp||''}:{id:uid(),opp:p.teams[1],date:p.date||today(),comp:p.comp||''};
    save('fixtures',fx);S.liveF=fx.id;A.liveStart('single');m0=liveDoc(fx.id);if(!m0)return;if(p.roster&&one){m0=JSON.parse(JSON.stringify(m0));m0.roster=p.roster}}
  const m=JSON.parse(JSON.stringify(m0)),[pa,pb]=p.teams,[ta,tb]=m.teams.map(t=>t.name),swap=slug(pa)===slug(tb)||slug(pb)===slug(ta),map=n=>n===pa?(swap?tb:ta):n===pb?(swap?ta:tb):n;
  const key=e=>[e.at||'',e.k,e.tm,perOf(e),e.t||0,e.pl||'',e.o||''].join('|'),have=new Set(m.ev.map(key));let add=0,dup=0;
  p.ev.forEach(e0=>{const e={...e0,tm:map(e0.tm)};if(e.win)e.win=map(e.win);delete e._src;if(have.has(key(e))){dup++;return}have.add(key(e));m.ev.push(e);add++});
  liveSave(m,true);S.liveF=m.fid;S.pairIn=null;closeM();S.pairFlash=add?`Added ${add} tag${add===1?'':'s'} from the other phone${dup?` (${dup} were already here)`:''}.`:'Nothing new: this phone already had all of those tags.';
  if(location.hash!=='#live')location.hash='#live';render();window.scrollTo(0,0)}
document.addEventListener('change',async e=>{if(e.target.id!=='pairf')return;const f=e.target.files&&e.target.files[0];if(!f)return;const txt=await f.text();if(!pairSniff(txt)){pairStop();modal(`<h3>Two phones</h3><p>That isn’t a tags file from the tagger.</p><div class="acts"><span class="sp"></span><button type="button" class="btn ghost" data-a="closeM">Close</button></div>`)}});

/* ---------- scouting file: everything you’ve tagged about one team, from every team on this phone ---------- */
/* where the scouting file looks: this team's games (the standalone tagger also looks in every other team on the phone) */
async function scoutSources(){return[{label:CLUB.short||CLUB.name||'This team',ms:T.matches}]}
async function scoutLoad(){if(S.scBusy)return;S.scBusy=1;await new Promise(r=>setTimeout(r,0));const all=[];
  for(const src of await scoutSources())(src.ms||[]).forEach(m=>{if((m.ev||[]).length&&(m.teams||[]).length===2)all.push({m,team:src.label})});
  S.scAll=all;S.scBusy=0;render()}
function scoutNames(){const by={};(S.scAll||[]).forEach(({m})=>m.teams.forEach(t=>{const k=slug(t.name);if(!k)return;const o=by[k]=by[k]||{k,n:0,nm:{}};o.n++;o.nm[t.name]=(o.nm[t.name]||0)+1}));
  return Object.values(by).map(o=>({k:o.k,n:o.n,name:Object.entries(o.nm).sort((a,b)=>b[1]-a[1])[0][0]})).sort((a,b)=>b.n-a.n||a.name.localeCompare(b.name))}
const SEGL=['0–10','10–20','20–30','30+'];
const segOf=e=>(perOf(e)==='2'?4:0)+Math.min(3,Math.floor((e.t||0)/600));
function scoutProfile(key){const P={games:[],forS:[],agS:[],ownKO:[],oppKO:[],pl:{},tow:0,tol:0,fc:0,yc:0,rc:0,segF:Array(8).fill(0),segA:Array(8).fill(0),src:{Play:0,Free:0,PB:0},nm:{}};
  const pl=(n,mid)=>{const q=P.pl[n]=P.pl[n]||{n,g:0,p:0,two:0,sh:0,fsc:0,games:new Set()};q.games.add(mid);return q};
  (S.scAll||[]).forEach(({m,team})=>{const me=m.teams.find(t=>slug(t.name)===key);if(!me)return;const meN=me.name,themN=(m.teams.find(t=>t!==me)||{name:'Opponent'}).name,dir=mDir(m);P.nm[meN]=(P.nm[meN]||0)+1;
    const a=mScore(m,meN),b=mScore(m,themN);P.games.push({m,team,me:meN,them:themN,a,b,res:a.t>b.t?'W':a.t<b.t?'L':'D'});
    m.ev.forEach(e=>{const mine=e.tm===meN,pos=npos(e,dir[e.tm]||'R');
      if(e.k==='shot'){(mine?P.forS:P.agS).push({...e,pos,me:mine});const v=PTS[e.o]||0;if(v){(mine?P.segF:P.segA)[segOf(e)]+=v;if(mine)P.src[e.src==='Free'?'Free':isPB(e)?'PB':'Play']+=v}
        if(mine){const q=pl(e.pl||'',m.id);q.sh++;if(e.o==='goal')q.g++;else if(e.o==='point')q.p++;else if(e.o==='two'){q.p+=2;q.two++}if(e.src==='Free'&&v)q.fsc++}}
      else if(e.k==='ko'){(mine?P.ownKO:P.oppKO).push({...e,pos,won:e.win===e.tm,us:mine})}
      else if(mine&&['tow','tol','fc','yc','rc'].includes(e.k))P[e.k]++})});
  P.games.sort((a,b)=>(b.m.date||'').localeCompare(a.m.date||''));P.name=(Object.entries(P.nm).sort((a,b)=>b[1]-a[1])[0]||[key])[0];return P}
function segChart(F,A,nF,nA){const mx=Math.max(1,...F,...A),W=440,H=214,bw=17,gap=6,x0=10,cw=(W-x0-10)/8;let s='';
  for(let i=0;i<8;i++){const cx=x0+i*cw+cw/2,hF=F[i]/mx*140,hA=A[i]/mx*140;
    s+=`<rect x="${cx-bw-gap/4}" y="${170-hF}" width="${bw}" height="${hF}" fill="#0a6a38"><title>${esc(nF)} ${F[i]}</title></rect><rect x="${cx+gap/4}" y="${170-hA}" width="${bw}" height="${hA}" fill="#c9862a"><title>${esc(nA)} ${A[i]}</title></rect>`;
    s+=`<text x="${cx-bw/2-gap/4}" y="${164-hF}" text-anchor="middle" font-size="13" font-weight="700" fill="#14211a">${F[i]||''}</text><text x="${cx+bw/2+gap/4}" y="${164-hA}" text-anchor="middle" font-size="13" font-weight="700" fill="#14211a">${A[i]||''}</text>`;
    s+=`<text x="${cx}" y="190" text-anchor="middle" font-size="13" fill="#4a5a50">${SEGL[i%4]}</text>`}
  s+=`<line x1="${x0}" y1="170" x2="${W-10}" y2="170" stroke="#9aa8a0"/><text x="${x0+cw*2}" y="208" text-anchor="middle" font-size="13" font-weight="700" fill="#14211a">1st half (minutes)</text><text x="${x0+cw*6}" y="208" text-anchor="middle" font-size="13" font-weight="700" fill="#14211a">2nd half (minutes)</text><line x1="${x0+cw*4}" y1="20" x2="${x0+cw*4}" y2="190" stroke="#c9d2cc" stroke-dasharray="4 4"/>`;
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Points scored and conceded in each 10-minute spell" style="width:100%;height:auto;display:block">${s}</svg><div class="legend small"><span><i style="background:#0a6a38"></i>${esc(nF)} scored</span><span><i style="background:#c9862a"></i>Conceded</span></div>`}
V.scout=()=>{const head=sel=>`<div class="head noprint"><h2>Scouting file</h2><span class="sp"></span>${sel||''}</div>`;
  if(!S.scAll){scoutLoad();return head()+'<div class="card empty"><p>Gathering every game you’ve tagged…</p></div>'}
  const names=scoutNames();if(!names.length)return head()+`<div class="card empty"><h3 style="font-size:26px;color:var(--ink)">Nothing tagged yet</h3><p>Tag a few games and the scouting file builds a report on any team you’ve tagged against, from every team on this phone.</p><a class="btn" href="#live">Start tagging</a></div>`;
  if(!S.scK||!names.some(x=>x.k===S.scK)){const m=pairGame(),o=m&&slug(m.teams[1].name);S.scK=o&&names.some(x=>x.k===o)?o:names[0].k}
  const P=scoutProfile(S.scK),n=P.games.length,nm=P.name,rec={W:0,D:0,L:0};P.games.forEach(g=>rec[g.res]++);
  const per=(v,d)=>d?(Math.round(v/d*10)/10).toString():'—',pc=(a,b)=>b?Math.round(a/b*100)+'%':'—',scd=s=>PTS[s.o]?1:0;
  const sumF=P.games.reduce((a,g)=>a+g.a.t,0),sumA=P.games.reduce((a,g)=>a+g.b.t,0),goals=P.forS.filter(s=>s.o==='goal').length,koW=P.ownKO.filter(k=>k.won).length,srcT=P.src.Play+P.src.Free+P.src.PB;
  const teams=[...new Set(P.games.map(g=>g.team))],players=Object.values(P.pl).filter(q=>q.n).map(q=>({...q,tot:q.g*3+q.p})).sort((a,b)=>b.tot-a.tot||b.sh-a.sh).slice(0,10);
  const sel=`<select id="scsel" aria-label="Team to scout" style="width:auto;max-width:100%">${names.map(x=>`<option value="${esc(x.k)}" ${x.k===S.scK?'selected':''}>${esc(x.name)} (${x.n} game${x.n===1?'':'s'})</option>`).join('')}</select><button class="btn" data-a="scPrint">Print or save as PDF</button>`;
  const bar=(l,v)=>`<div class="scsrc"><span>${l}</span><div class="scbar"><i style="width:${srcT?Math.round(v/srcT*100):0}%"></i></div><b>${v} (${pc(v,srcT)})</b></div>`;
  return head(sel)+`<div class="scfile">
   <div class="card schead"><div class="small muted">SCOUTING FILE · ${esc(CODES[CODE()]||'')}</div><h2 style="margin:2px 0 4px;font-size:34px">${esc(nm)}</h2><p class="small muted" style="margin:0">From ${n} game${n===1?'':'s'} tagged${teams.length>1?` across ${teams.map(esc).join(', ')}`:''}. Made ${fDY(today())}.</p></div>
   <div class="atiles">${[['Games',n,`${rec.W}W ${rec.D}D ${rec.L}L`],['Avg scored',per(sumF,n),'points per game'],['Avg conceded',per(sumA,n),'points per game'],['Shot conversion',pc(P.forS.filter(scd).length,P.forS.length),`${P.forS.length} shots`],['Goals',goals,`${per(goals,n)} per game`],[isStick()?'Puck-out retention':'Kickout retention',pc(koW,P.ownKO.length),`${P.ownKO.length} of their own`],['Turnovers',`+${P.tow} / −${P.tol}`,'won / lost'],['Frees conceded',per(P.fc,n),`per game${P.yc+P.rc?` · ${P.yc} yellow, ${P.rc} red`:''}`]].map(([l,v,s])=>`<div class="card"><div class="small muted">${l}</div><b class="cond">${v}</b><div class="small muted">${s}</div></div>`).join('')}</div>
   <div class="grid g2" style="margin-top:16px">
    <div class="card"><h3 style="font-size:24px">How they score</h3><p class="small muted" style="margin:2px 0 10px">Points from each source, all games.</p>${bar('From play',P.src.Play)}${bar('Frees',P.src.Free)}${bar(isStick()?'65s':'45s',P.src.PB)}</div>
    <div class="card"><h3 style="font-size:24px">When they score</h3><p class="small muted" style="margin:2px 0 6px">Points in each 10-minute spell, all games added up.</p>${segChart(P.segF,P.segA,nm,'Opponents')}</div>
   </div>
   <div class="grid g2" style="margin-top:16px">
    ${shotCard(P.forS,'Where '+esc(nm)+' shoot from','Every shot they took, attacking right.')}
    ${shotCard(P.agS,'Where they concede from','Opposition shots against '+esc(nm)+', attacking right.')}
    ${koCard(P.ownKO,esc(nm)+(isStick()?' puck-outs':' kickouts'),'Where their own restarts landed and who won them, from left to right.',true,esc(nm))}
    ${koCard(P.oppKO,(isStick()?'Puck-outs':'Kickouts')+' against them','Where opponents’ restarts landed against '+esc(nm)+'.',false,esc(nm))}
   </div>
   <div class="card" style="margin-top:16px"><h3 style="font-size:24px">Danger players</h3><p class="small muted" style="margin:2px 0 8px">Players are named or shown by number as they were tagged. Numbers can change from game to game.</p>
    ${players.length?`<div class="scroll"><table><thead><tr><th>Player</th><th class="n">Games</th><th class="n">Scored</th><th class="n">Total</th><th class="n">Shots</th><th class="n">Conv.</th><th class="n">Frees scored</th></tr></thead><tbody>${players.map(q=>`<tr><td><b>${esc(plTxt(q.n))}</b></td><td class="n">${q.games.size}</td><td class="n">${gp(q.g,q.p)}</td><td class="n"><b>${q.tot}</b></td><td class="n">${q.sh}</td><td class="n">${pc(q.g+q.p-q.two,q.sh)}</td><td class="n">${q.fsc}</td></tr>`).join('')}</tbody></table></div>`:'<p class="muted">No players tagged on their shots yet.</p>'}</div>
   <div class="card" style="margin-top:16px"><h3 style="font-size:24px">Games in this file</h3><div class="scroll"><table><thead><tr><th>Date</th><th>Opponent</th><th class="n">Score</th><th>Result</th><th>Tagged in</th></tr></thead><tbody>${P.games.map(g=>`<tr><td>${esc(fDY(g.m.date))}</td><td>${esc(g.them)}</td><td class="n">${g.a.g}-${g.a.p} v ${g.b.g}-${g.b.p}</td><td>${{W:'Won',D:'Drew',L:'Lost'}[g.res]}</td><td class="small">${esc(g.team)}</td></tr>`).join('')}</tbody></table></div></div>
  </div>`};
document.addEventListener('change',e=>{if(e.target.id==='scsel'){S.scK=e.target.value;render()}});

/* ---------- tag from video: the clock follows the video, with keyboard shortcuts ---------- */
const vidEl=()=>document.getElementById('vidv');
const vtFmt=s=>{s=Math.max(0,Math.floor(s||0));const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;return(h?h+':'+String(m).padStart(2,'0'):m)+':'+String(x).padStart(2,'0')};
const vidOn=m=>!!(S.vid&&S.vid.url&&m&&S.vid.mid===m.id&&view()==='live');
function vidStamp(){const f=pickFix('liveF'),m=f&&liveDoc(f.id),v=vidEl();return vidOn(m)&&v?{vt:Math.round(v.currentTime*10)/10}:{}}
const _clockSecs=clockSecs;clockSecs=function(m){const v=vidEl();if(v&&vidOn(m)&&m.vid){const h=String((m.clock&&m.clock.half)||1),o=h==='2'?m.vid.o2:m.vid.o1;if(o!=null)return Math.max(0,Math.floor(v.currentTime-o))}return _clockSecs(m)};
function vidBox(){let b=document.getElementById('vidbox');if(!b){b=document.createElement('div');b.id='vidbox';b.className='vidbox';b.hidden=true;
    b.innerHTML=`<div class="vidin"><video id="vidv" controls playsinline preload="metadata"></video><div class="vidc" id="vidc"></div></div>`;$('#main').before(b);
    if(window.ResizeObserver)new ResizeObserver(()=>document.body.style.setProperty('--vidh',(b.hidden?0:b.offsetHeight)+'px')).observe(b);const v=b.querySelector('video');v.addEventListener('timeupdate',vidTick);v.addEventListener('pause',vidTick);v.addEventListener('seeked',vidTick)}return b}
function vidHalfAt(m,t){const o=m.vid||{};return o.o2!=null&&t>=o.o2?'2':'1'}
function vidTick(){const f=pickFix('liveF'),m=f&&liveDoc(f.id),v=vidEl();if(!v||!vidOn(m))return;
  if(m.vid&&(m.vid.o1!=null||m.vid.o2!=null)){const h=vidHalfAt(m,v.currentTime);if(String((m.clock||{}).half||1)!==h){const c=JSON.parse(JSON.stringify(m));c.clock={...(c.clock||{}),half:+h,run:false,base:0,at:0};liveSave(c);render()}}
  const ck=document.getElementById('vidclk');if(ck)ck.textContent=vidClock(m);const lk=document.getElementById('lclock');if(lk)lk.textContent=mmss(clockSecs(m));}
function vidClock(m){const v=vidEl(),o=m.vid||{},t=v?v.currentTime:0,h=vidHalfAt(m,t),base=h==='2'?o.o2:o.o1;return base==null?`Video ${vtFmt(t)} · set the throw-in below`:`${h==='2'?'2nd':'1st'} half ${vtFmt(t-base)} · video ${vtFmt(t)}`}
function vidCtl(m){const o=m.vid||{},keys=[['Space','play or pause'],['← →','back or forward 5 s'],[', .','back or forward 1 s'],['H / A','team with the ball: '+esc(m.teams[0].name)+' / '+esc(m.teams[1].name)],['0–9','player number, then the tag'],['P G W S','point, goal, wide, short'],...(codeShots().includes('two')?[['T','2-pointer']]:[]),['F','next shot is from a free'],['K J',(isStick()?'puck-out':'kickout')+' won / lost'],['N M','turnover won / lost'],['C','free conceded'],['E','45 entry'],['Y R','yellow / red card'],['Z','undo the last tag']];
  const recent=[...m.ev].filter(e=>e.vt!=null).sort((a,b)=>(b.at||0)-(a.at||0)).slice(0,5);
  const[sa,sb]=liveScore(m);return `<div class="vidrow"><b class="vidsc">${esc(m.teams[0].name)} ${sa.g}-${sa.p} · ${esc(m.teams[1].name)} ${sb.g}-${sb.p}</b></div><div class="vidrow"><b id="vidclk" class="vidclk">${vidClock(m)}</b>${S.vidNum?`<span class="vidnum">No. ${esc(S.vidNum)}</span>`:''}<span class="sp"></span><button type="button" class="btn ghost" data-a="vidClose">Close video</button></div>
   <div class="vidrow"><button type="button" class="btn ${o.o1!=null?'ghost':''}" data-a="vidSet" data-id="1">1st half throw-in is here${o.o1!=null?' ('+vtFmt(o.o1)+')':''}</button><button type="button" class="btn ${o.o2!=null?'ghost':''}" data-a="vidSet" data-id="2">2nd half throw-in is here${o.o2!=null?' ('+vtFmt(o.o2)+')':''}</button>
    <label class="small vidchk"><input type="checkbox" id="vidpause" ${S.vidPause!==false?'checked':''}> Pause while I place each tag</label></div>
   ${recent.length?`<div class="vidrow small"><span class="muted">Jump to:</span>${recent.map(e=>`<button type="button" class="lnkb" data-a="vidSeek" data-id="${e.vt}">${esc(tLab(perOf(e),e.t))} ${esc(e.k==='shot'?(OUTL[e.o]||e.o):e.k==='ko'?(isStick()?'Puck-out':'Kickout'):(LEV[e.k]||[e.k])[0])}${e.pl?' · '+esc(plTxt(e.pl)):''}</button>`).join('')}</div>`:''}
   <details class="vidkeys" ${S.vidKO?'open':''}><summary>Keyboard shortcuts</summary><div class="vidkg">${keys.map(([k,l])=>`<span><kbd>${k}</kbd> ${l}</span>`).join('')}</div></details>`}
function vidSync(){const b=vidBox(),f=pickFix('liveF'),m=f&&liveDoc(f.id),on=vidOn(m);b.hidden=!on;document.body.classList.toggle('vidmode',on);document.body.style.setProperty('--vidh',(on?b.offsetHeight:0)+'px');if(!on)return;
  const v=vidEl();if(v.dataset.url!==S.vid.url){v.src=S.vid.url;v.dataset.url=S.vid.url}const c=document.getElementById('vidc');if(c)c.innerHTML=vidCtl(m);
  if(S.lplace&&!S.vidWas&&!v.paused&&S.vidPause!==false){v.pause();S.vidResume=1}if(!S.lplace&&S.vidResume){S.vidResume=0;v.play().catch(()=>{})}S.vidWas=!!S.lplace}
const _render=render;render=function(){if(view()!=='scout')S.scAll=null;_render();try{vidSync()}catch(e){}};
function vidOpen(){const m=pairGame();if(!m){S.pairFlash='Start a match first, then you can tag it from a video.';render();return}
  modal(`<h3>Tag from a video</h3><p style="margin:0 0 10px">Pick a match video on this device. The clock then follows the video: pause it and the clock stops, skip ahead and the clock jumps with it. Each tag also keeps its time in the video, so you can jump back to it.</p>
   <p class="small muted" style="margin:0 0 14px">Works best on a laptop or tablet with a keyboard. Download your Veo, Pixellot or phone footage first, then open it here. The video stays on this device.${m.vid&&m.vid.name?` Last time you used <b>${esc(m.vid.name)}</b>.`:''}</p>
   <div class="acts"><label class="btn" for="vidf" style="cursor:pointer">Choose a video</label><input id="vidf" type="file" accept="video/*" style="position:absolute;width:1px;height:1px;opacity:0"><span class="sp"></span><button type="button" class="btn ghost" data-a="closeM">Cancel</button></div>`)}
document.addEventListener('change',e=>{if(e.target.id==='vidpause'){S.vidPause=e.target.checked;return}if(e.target.id!=='vidf')return;const file=e.target.files&&e.target.files[0],m=pairGame();if(!file||!m)return;
  if(S.vid&&S.vid.url)URL.revokeObjectURL(S.vid.url);S.vid={url:URL.createObjectURL(file),mid:m.id};const c=JSON.parse(JSON.stringify(m));c.vid={...(c.vid||{}),name:file.name};liveSave(c);closeM();render();window.scrollTo(0,0)});
function vidSet(h){const m=pairGame(),v=vidEl();if(!m||!v)return;const c=JSON.parse(JSON.stringify(m));c.vid={...(c.vid||{}),['o'+h]:Math.round(v.currentTime*10)/10};c.clock={...(c.clock||{}),half:+vidHalfAt(c,v.currentTime),run:false,base:0,at:0};liveSave(c);render()}
function vidKey(e){if(e.ctrlKey||e.metaKey||e.altKey)return;const t=e.target;if(t&&(t.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)))return;if($('#mdl').classList.contains('show'))return;
  const m=pairGame(),v=vidEl();if(!v||!vidOn(m))return;const k=e.key,lk=k.length===1?k.toLowerCase():k;let done=true;
  const ev=x=>{if(x==='two'&&!codeShots().includes('two'))return;if(S.vidNum){const n=S.vidNum,side=S.lt||'us';if(m.oneoff){const r=((m.roster||{})[side]||[]).find(q=>String(q.num)===n);S.lpl=r&&r.name?'~'+r.name:'#'+n}else if(side==='us'){const p=squad().find(q=>String(q.num||'')===n);S.lpl=p?p.id:'#'+n}else S.lpl='#'+n;S.vidNum=''}A.lev(x)};
  if(k===' '){v.paused?v.play().catch(()=>{}):v.pause()}else if(k==='ArrowLeft')v.currentTime=Math.max(0,v.currentTime-(e.shiftKey?15:5));else if(k==='ArrowRight')v.currentTime+=e.shiftKey?15:5;
  else if(k===',')v.currentTime=Math.max(0,v.currentTime-1);else if(k==='.')v.currentTime+=1;
  else if(/^[0-9]$/.test(k)){S.vidNum=((S.vidNum||'')+k).slice(-2);clearTimeout(S.vidNT);S.vidNT=setTimeout(()=>{S.vidNum='';render()},3000);render()}
  else if(lk==='h'){S.lt='us';render()}else if(lk==='a'){S.lt='them';render()}
  else if({p:'point',g:'goal',w:'wide',s:'short',t:'two',k:'kow',j:'kol',n:'tow',m:'tol',c:'fc',e:'e45',y:'yc',r:'rc'}[lk])ev({p:'point',g:'goal',w:'wide',s:'short',t:'two',k:'kow',j:'kol',n:'tow',m:'tol',c:'fc',e:'e45',y:'yc',r:'rc'}[lk]);
  else if(lk==='f')A.lfree();else if(lk==='z')A.lundo();else done=false;
  if(done)e.preventDefault()}
window.addEventListener('keydown',vidKey);
document.addEventListener('toggle',e=>{if(e.target.classList&&e.target.classList.contains('vidkeys'))S.vidKO=e.target.open},true);

/* ---------- player cards: one share image per player ---------- */
function plCardList(C){const by={};C.s.ev.forEach(e=>{if(!e.pl||!(e.k==='shot'||e.k==='tow'||(e.k==='ko'&&e.win===e.tm)))return;const k=e.tm+'\u0001'+e.pl,o=by[k]=by[k]||{tm:e.tm,pl:e.pl,g:0,p:0,n:0};o.n++;if(e.k==='shot'&&PTS[e.o]){if(e.o==='goal')o.g++;else o.p+=PTS[e.o]}});
  S.plCards=Object.values(by).sort((a,b)=>(a.tm===C.usN?0:1)-(b.tm===C.usN?0:1)||(b.g*3+b.p)-(a.g*3+a.p)||b.n-a.n);
  if(!S.plCards.length)return'';const grp=tm=>S.plCards.map((q,i)=>q.tm===tm?`<button type="button" class="btn ghost plcb" data-a="cardGo" data-id="pl:${i}"><b>${esc(plTxt(q.pl))}</b><span class="small muted">${q.g||q.p?gp(q.g,q.p):'—'}</span></button>`:'').join('');
  return `<h4 style="margin:16px 0 4px">Player cards</h4><p class="small muted" style="margin:0 0 8px">An image for each player, with their scores and shot map. Tap a player to share it.</p>
   ${[C.usN,C.them].map(tm=>{const h=grp(tm);return h?`<div class="small" style="font-weight:700;margin:8px 0 4px">${esc(tm)}</div><div class="plcg">${h}</div>`:''}).join('')}`}
const plLabel=w=>{const q=(S.plCards||[])[+w.slice(3)];return q?'player card '+plTxt(q.pl):'player card'};
function cardMap(x,W,oy,k,sh,goalX,us){const pw=90*k,ph=72.5*k,ox=(W-pw)/2,P=(d,a)=>[ox+a*k,oy+d*k];
  x.fillStyle='#3f9c52';x.fillRect(ox,oy,pw,ph);for(let i=1;i<6;i+=2){x.fillStyle='#46a85a';x.fillRect(ox,oy+i*ph/6,pw,ph/6)}
  x.strokeStyle='rgba(255,255,255,.92)';x.lineWidth=3;x.strokeRect(ox,oy,pw,ph);[13,20,45,...(isStick()?[65]:[])].filter(v=>v<72.5).forEach(dd=>{x.beginPath();x.moveTo(ox,oy+dd*k);x.lineTo(ox+pw,oy+dd*k);x.stroke()});
  x.strokeRect(...P(0,38),14*k,4.5*k);x.strokeRect(...P(0,35.5),19*k,13*k);x.beginPath();x.arc(ox+45*k,oy+20*k,13*k,0,Math.PI);x.stroke();
  if(codeShots().includes('two')){x.save();x.setLineDash([12,9]);x.beginPath();x.arc(ox+45*k,oy,40*k,0,Math.PI);x.stroke();x.restore()}
  x.lineWidth=6;x.beginPath();x.moveTo(...P(0,41.75));x.lineTo(...P(0,48.25));x.stroke();
  sh.forEach(e=>{const dd=Math.min(72.5,Math.abs(goalX-e.x)),a=us?e.y:90-e.y,[cx,cy]=P(dd,a);
    if(PTS[e.o]){x.beginPath();x.arc(cx,cy,e.o==='goal'?17:12,0,Math.PI*2);x.fillStyle=e.o==='goal'?'#f2b81d':'#fff';x.fill();x.lineWidth=3;x.strokeStyle='#0b2a17';x.stroke();if(e.o==='two'){x.fillStyle='#0b2a17';x.font='800 15px Barlow,sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText('2',cx,cy+1)}}
    else{x.strokeStyle='#ffd23f';x.lineWidth=5;x.beginPath();x.moveTo(cx-10,cy-10);x.lineTo(cx+10,cy+10);x.moveTo(cx+10,cy-10);x.lineTo(cx-10,cy+10);x.stroke()}});return oy+ph}
async function plCardDraw(kind,which){const C=cardCtx(kind),q=(S.plCards||[])[+which.slice(3)];if(!C||!q)return null;await cardFonts();
  const cv=document.createElement('canvas');cv.width=1080;cv.height=1350;const x=cv.getContext('2d'),W=1080,H=1350,us=q.tm===C.usN;cardBg(x,W,H,us?C.c1:C.c2);cardHead(x,W,C,kind==='ht'?'HALF-TIME PLAYER CARD':'PLAYER CARD');
  const ev=C.s.ev.filter(e=>e.tm===q.tm&&e.pl===q.pl),sh=ev.filter(e=>e.k==='shot'),sc=sh.filter(e=>PTS[e.o]);let g=0,p=0;sc.forEach(e=>{if(e.o==='goal')g++;else p+=PTS[e.o]});
  const fs=sc.filter(e=>e.src==='Free').length,won=ev.filter(e=>e.k==='tow').length+ev.filter(e=>e.k==='ko'&&e.win===e.tm).length,conv=sh.length?Math.round(sc.length/sh.length*100)+'%':'—';
  const sq=!q.pl.startsWith('#')&&T.players.find(z=>z.name===q.pl),num=q.pl.startsWith('#')?q.pl.slice(1):sq&&sq.num?String(sq.num):'',name=q.pl.startsWith('#')?'Number '+q.pl.slice(1):q.pl;
  x.textBaseline='alphabetic';let nx=60;if(num){x.fillStyle='#fff';x.beginPath();x.arc(120,290,60,0,Math.PI*2);x.fill();x.fillStyle='#14211a';x.font='800 64px "Barlow Condensed",sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(num,120,294);x.textBaseline='alphabetic';nx=210}
  x.textAlign='left';x.fillStyle='#fff';x.fillText(cardFit(x,name,W-nx-60,'800 76px "Barlow Condensed",sans-serif'),nx,300);
  x.fillStyle='rgba(255,255,255,.8)';x.fillText(cardFit(x,`${q.tm} v ${us?C.them:C.usN}`,W-nx-60,'600 34px Barlow,sans-serif'),nx,346);
  x.fillStyle='#fff';x.font='800 170px "Barlow Condensed",sans-serif';x.fillText(sc.length?gp(g,p):'0-00',60,540);const sw=x.measureText(sc.length?gp(g,p):'0-00').width;
  x.fillStyle='rgba(255,255,255,.85)';x.font='600 36px Barlow,sans-serif';x.fillText(sc.length?`${g*3+p} point${g*3+p===1?'':'s'} in total`:'No scores this time',90+sw,480);x.fillText(fs?`${fs} from frees`:`from ${sh.length} shot${sh.length===1?'':'s'}`,90+sw,528);
  const tiles=[['Shots',String(sh.length)],['Conversion',conv],[isStick()?'Won back':'Won back',String(won)]],tw=(W-120-2*24)/3;
  tiles.forEach(([l,v],i)=>{const tx=60+i*(tw+24);x.fillStyle='rgba(255,255,255,.12)';x.beginPath();x.roundRect?x.roundRect(tx,580,tw,140,18):x.rect(tx,580,tw,140);x.fill();x.fillStyle='#fff';x.textAlign='center';x.font='800 64px "Barlow Condensed",sans-serif';x.fillText(v,tx+tw/2,660);x.fillStyle='rgba(255,255,255,.75)';x.font='600 26px Barlow,sans-serif';x.fillText(l.toUpperCase(),tx+tw/2,700)});
  const placed=sh.filter(e=>e.x!=null);x.textAlign='left';
  if(placed.length){const dir=mDir(C.m),goalX=(dir[q.tm]||(us?'R':'L'))==='R'?145:0;x.fillStyle='rgba(255,255,255,.85)';x.font='600 30px Barlow,sans-serif';x.fillText('Shot map',60,780);cardMap(x,W,800,6.2,placed,goalX,goalX===145)}
  else{x.fillStyle='rgba(255,255,255,.7)';x.font='400 32px Barlow,sans-serif';x.fillText(sh.length?'Shots weren’t placed on the pitch, so there’s no map.':(won?`Won the ball back ${won} time${won===1?'':'s'}.`:''),60,800)}
  cardFoot(x,W,H);return cv}
const _cardDraw=cardDraw;cardDraw=function(kind,which){return String(which).startsWith('pl:')?plCardDraw(kind,which):_cardDraw(kind,which)};

/* ---------- actions ---------- */
Object.assign(A,{pairOpen,pairSend,pairFile,pairScan,pairMerge,pairOk:()=>{S.pairFlash='';render()},scPrint:()=>{document.body.classList.add('pscout');setTimeout(()=>{window.print();setTimeout(()=>document.body.classList.remove('pscout'),500)},50)},
  vidOpen,vidSet:h=>vidSet(h),vidSeek:t=>{const v=vidEl();if(v){v.currentTime=Math.max(0,+t-5);v.play().catch(()=>{})}},vidClose:()=>{const v=vidEl();if(v){v.pause();v.removeAttribute('src');v.dataset.url='';v.load()}if(S.vid&&S.vid.url)URL.revokeObjectURL(S.vid.url);S.vid=null;render()}});

/* the scouting page, and tags files from the other phone opened from Send & backup */
VIEWS.push('scout');
const _bkLoad=bkLoad;bkLoad=function(txt,name){if(pairSniff(txt))return;return _bkLoad(txt,name)};
