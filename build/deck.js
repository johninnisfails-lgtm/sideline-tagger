/* ---------- post-match presentation: slides drawn from the tagged game, shared as a PDF or PowerPoint ---------- */
const DK={W:1920,H:1080,slides:[],i:0,busy:false};
function dkWrap(x,t,maxW){const w=String(t).split(/\s+/),L=[];let l='';w.forEach(s=>{const n=l?l+' '+s:s;if(x.measureText(n).width>maxW&&l){L.push(l);l=s}else l=n});if(l)L.push(l);return L}
function dkText(x,t,X,Y,maxW,lh,font,col,maxLines){x.font=font;x.fillStyle=col;let L=dkWrap(x,t,maxW);if(maxLines&&L.length>maxLines){L=L.slice(0,maxLines);L[maxLines-1]=L[maxLines-1].replace(/\s*\S*$/,'')+'…'}L.forEach((l,i)=>x.fillText(l,X,Y+i*lh));return Y+L.length*lh}
function dkNew(C,title,kicker,n){const cv=document.createElement('canvas');cv.width=DK.W;cv.height=DK.H;const x=cv.getContext('2d');cardBg(x,DK.W,DK.H,C.c1);x.textBaseline='alphabetic';x.textAlign='left';
  x.fillStyle='rgba(255,255,255,.72)';x.font='600 30px Barlow,sans-serif';x.fillText(cardFit(x,(kicker||`${C.usN} v ${C.them} · ${[fD(C.f.date),C.f.comp].filter(Boolean).join(' · ')}`).toUpperCase(),DK.W-240,'600 30px Barlow,sans-serif'),90,92);
  if(title){x.fillStyle='#fff';x.fillText(cardFit(x,title,DK.W-180,'800 84px "Barlow Condensed",sans-serif'),90,180)}
  x.fillStyle='rgba(255,255,255,.55)';x.font='600 26px Barlow,sans-serif';x.textAlign='right';x.fillText(String(n),DK.W-90,DK.H-50);x.textAlign='left';
  x.fillStyle='rgba(255,255,255,.55)';x.fillText(APPBRAND||'Sideline View',90,DK.H-50);return{cv,x}}
function dkPanel(x,X,Y,w,h){x.fillStyle='rgba(255,255,255,.08)';x.beginPath();x.roundRect?x.roundRect(X,Y,w,h,22):x.rect(X,Y,w,h);x.fill()}
/* two-team comparison bars */
function dkBars(x,C,rows,X,Y,w){const rh=92;x.font='700 30px "Barlow Condensed",sans-serif';
  x.fillStyle='#fff';x.textAlign='left';x.fillText(C.usN.toUpperCase(),X,Y);x.textAlign='right';x.fillText(C.them.toUpperCase(),X+w,Y);x.textAlign='left';Y+=26;
  rows.forEach(([lab,a,b,va,vb])=>{Y+=rh;const tot=(+va||0)+(+vb||0),fa=tot?va/tot:.5;x.font='800 46px "Barlow Condensed",sans-serif';x.fillStyle='#fff';x.fillText(String(a),X,Y-30);x.textAlign='right';x.fillText(String(b),X+w,Y-30);
    x.textAlign='center';x.font='600 26px Barlow,sans-serif';x.fillStyle='rgba(255,255,255,.75)';x.fillText(lab,X+w/2,Y-34);x.textAlign='left';
    x.fillStyle='rgba(255,255,255,.14)';x.fillRect(X,Y-14,w,12);x.fillStyle=C.c1light;x.fillRect(X,Y-14,w*fa,12);x.fillStyle=C.c2;x.fillRect(X+w*fa+4,Y-14,w*(1-fa)-4,12)})
  return Y}
/* full pitch with dots (kickouts) */
function dkPitch(x,X,Y,w,dots){const k=w/145,h=90*k;x.fillStyle='#3f9c52';x.fillRect(X,Y,w,h);x.strokeStyle='rgba(255,255,255,.9)';x.lineWidth=3;x.strokeRect(X,Y,w,h);
  [13,20,45,72.5,100,125,132].forEach(d=>{x.beginPath();x.moveTo(X+d*k,Y);x.lineTo(X+d*k,Y+h);x.stroke()});
  dots.forEach(([px,py,col,ring])=>{x.beginPath();x.arc(X+px*k,Y+py*k,11,0,Math.PI*2);x.fillStyle=col;x.fill();x.lineWidth=3;x.strokeStyle=ring||'#0b2a17';x.stroke()});return Y+h}
async function dkWorm(m,C){const s=wormSVG(m,ftPers(m),C.usN,C.c1light,C.c2,false),a=s.indexOf('<svg'),b=s.indexOf('</svg>');if(a<0)return null;
  let svg=s.slice(a,b+6).replace(/currentColor/g,'#ffffff').replace(/var\(--[a-z0-9-]+\)/gi,'#ffffff');if(!/xmlns=/.test(svg))svg=svg.replace('<svg','<svg xmlns="http://www.w3.org/2000/svg"');
  return await new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg)})}
async function dkBuild(){const C0=cardCtx('ft');if(!C0)return[];await cardFonts();const m=C0.m,f=C0.f,pers=ftPers(m),s=C0.s,U=s.us,O=s.them,s1=sumStats(m,['1']),s2=sumStats(m,['2']);
  const C={...C0,c1light:lum(C0.c1)>.42?C0.c1:'#ffffff'};if(lum(C.c2)<.08)C.c2='#9ab0a4';const out=[];let n=1;const pc=(a,b)=>b?Math.round(a/b*100)+'%':'–';
  /* 1 title */
  {const{cv,x}=dkNew(C,'','',n++);const crest=await imgLoad(C.crest);if(crest){x.save();x.beginPath();x.arc(DK.W/2,300,110,0,Math.PI*2);x.fillStyle='#fff';x.fill();x.clip();x.drawImage(crest,DK.W/2-95,205,190,190);x.restore()}
    x.textAlign='center';x.fillStyle='rgba(255,255,255,.8)';x.font='700 40px "Barlow Condensed",sans-serif';x.fillText('POST-MATCH REPORT',DK.W/2,crest?480:330);
    x.fillStyle='#fff';x.fillText(cardFit(x,`${C.usN}  v  ${C.them}`,DK.W-200,'800 80px "Barlow Condensed",sans-serif'),DK.W/2,crest?575:435);x.fillText(cardFit(x,`${U.txt} (${U.t})  –  ${O.txt} (${O.t})`,DK.W-200,'800 120px "Barlow Condensed",sans-serif'),DK.W/2,crest?690:550);
    const d=U.t-O.t;x.font='600 44px Barlow,sans-serif';x.fillStyle='rgba(255,255,255,.85)';x.fillText(d?`${d>0?C.usN:C.them} won by ${Math.abs(d)}`:'A draw',DK.W/2,crest?770:630);
    x.font='600 34px Barlow,sans-serif';x.fillStyle='rgba(255,255,255,.65)';x.fillText([fDY(f.date),f.comp,f.venue].filter(Boolean).join(' · '),DK.W/2,crest?835:695);x.textAlign='left';out.push({cv,note:`${C.usN} ${U.txt} v ${O.txt} ${C.them}`})}
  /* 2 key takeaways */
  {const pts=sumPoints(m,s,pers,s1).slice(1).filter(p=>p&&p.x);const pick=[...pts.filter(p=>p.t!=='info'),...pts.filter(p=>p.t==='info')].slice(0,5);
    if(pick.length){const{cv,x}=dkNew(C,'Key takeaways','',n++);let y=310;pick.forEach(p=>{x.beginPath();x.arc(122,y-20,18,0,Math.PI*2);x.fillStyle=p.t==='good'?'#1fd17a':p.t==='warn'?'#ff7a5a':p.t==='amb'?'#f2b81d':'#cfd8d3';x.fill();y=dkText(x,p.x,170,y,DK.W-290,64,'600 50px Barlow,sans-serif','#fff',2)+44});out.push({cv,note:pick.map(p=>p.x).join('\n')})}}
  /* 3 how the game went */
  {const{cv,x}=dkNew(C,'How the game went','',n++);const img=await dkWorm(m,C);dkPanel(x,90,230,1100,620);if(img){const r=Math.min(1040/img.width,520/img.height);x.drawImage(img,120,270,img.width*r,img.height*r)}
    x.font='600 26px Barlow,sans-serif';x.fillStyle='rgba(255,255,255,.75)';x.fillText(`Above the line: ${C.usN} ahead · below: ${C.them} ahead`,120,820);
    const F=scoreFlow(m,s.ev,C.usN,C.them,false),L=flowLines(F,C.usN,C.them);let y=280;x.fillStyle='#fff';x.font='700 40px "Barlow Condensed",sans-serif';x.fillText('SCORING RUNS',1250,y);y+=56;
    (L.runs.length?L.runs:['No run of 2+ scores in a row']).forEach(t=>{y=dkText(x,t,1250,y,580,42,'600 32px Barlow,sans-serif','#fff',3)+22});y+=24;x.font='700 40px "Barlow Condensed",sans-serif';x.fillStyle='#fff';x.fillText('LONGEST WITHOUT A SCORE',1250,y);y+=56;
    (L.dry.length?L.dry:['No long spells without a score']).forEach(t=>{y=dkText(x,t,1250,y,580,42,'600 32px Barlow,sans-serif','rgba(255,255,255,.9)',3)+22});out.push({cv,note:[...L.runs,...L.dry].join('\n')})}
  /* 4 shooting */
  if(U.shots+O.shots){const{cv,x}=dkNew(C,'Shooting','',n++);const dir=mDir(m);
    [[U,C.usN,90],[O,C.them,990]].forEach(([T,nm,X])=>{x.textAlign='left';dkPanel(x,X,220,840,760);x.fillStyle='#fff';x.font='800 48px "Barlow Condensed",sans-serif';x.fillText(cardFit(x,`${nm} ${T.txt}`,600,'800 48px "Barlow Condensed",sans-serif'),X+30,285);
      x.font='600 28px Barlow,sans-serif';x.fillStyle='rgba(255,255,255,.85)';x.fillText(`${T.scores} from ${T.shots} shots · ${T.conv??'–'}${T.conv!=null?'%':''} · ${T.wide} wide${T.wide===1?'':'s'}`,X+30,330);
      x.fillText(`From play ${T.playPts} · Frees ${T.freePts}${T.pbPts?` · ${PBK()}s ${T.pbPts}`:''}`,X+30,370);
      const placed=T.sh.filter(e=>e.x!=null),goalX=(dir[nm]||(T.us?'R':'L'))==='R'?145:0;cardMap(x,2*(X+420),400,7.7,placed,goalX,goalX===145);
      if(!placed.length){x.fillStyle='rgba(255,255,255,.7)';x.font='600 28px Barlow,sans-serif';x.fillText('Shots weren’t placed on the pitch.',X+60,700)}});
    out.push({cv,note:`${C.usN}: ${U.scores}/${U.shots} (${U.conv??0}%). ${C.them}: ${O.scores}/${O.shots} (${O.conv??0}%).`})}
  /* 5 kickouts */
  if(U.ko+O.ko){const{cv,x}=dkNew(C,isStick()?'Puck-outs':'Kickouts','',n++);const KO=isStick()?'puck-outs':'kickouts';
    dkBars(x,C,[[`Own ${KO} won`,`${U.kow}/${U.ko} · ${pc(U.kow,U.ko)}`,`${O.kow}/${O.ko} · ${pc(O.kow,O.ko)}`,U.ko?U.kow/U.ko:0,O.ko?O.kow/O.ko:0],[`Won on the other team’s ${KO}`,U.okow,O.okow,U.okow,O.okow]],90,270,760);
    const dir=mDir(m),kos=s.ev.filter(e=>e.k==='ko'&&e.x!=null&&e.tm===C.usN);dkPanel(x,960,230,870,640);x.fillStyle='#fff';x.font='700 34px "Barlow Condensed",sans-serif';x.fillText(`WHERE ${C.usN.toUpperCase()} ${KO.toUpperCase()} LANDED`,990,285);
    dkPitch(x,990,320,810,kos.map(e=>[e.x,e.y,e.win===e.tm?'#1fd17a':'#ff5a5a']));x.font='600 26px Barlow,sans-serif';x.fillStyle='rgba(255,255,255,.8)';x.fillText(kos.length?'Green: won · Red: lost':'No landing spots placed.',990,850);
    out.push({cv,note:`Own ${KO}: ${C.usN} ${U.kow}/${U.ko}, ${C.them} ${O.kow}/${O.ko}.`})}
  /* 6 turnovers and attacks */
  if(U.tow+U.tol+U.e45+O.e45){const{cv,x}=dkNew(C,'Turnovers and attacks','',n++);
    dkBars(x,C,[['Turnovers won',U.tow,O.tow,U.tow,O.tow],['45 entries',U.e45,O.e45,U.e45,O.e45],['45 entry to shot',U.e45?`${U.e45s}/${U.e45} · ${pc(U.e45s,U.e45)}`:'–',O.e45?`${O.e45s}/${O.e45} · ${pc(O.e45s,O.e45)}`:'–',U.e45?U.e45s/U.e45:0,O.e45?O.e45s/O.e45:0],['45 entry to score',U.e45?`${U.e45g}/${U.e45} · ${pc(U.e45g,U.e45)}`:'–',O.e45?`${O.e45g}/${O.e45} · ${pc(O.e45g,O.e45)}`:'–',U.e45?U.e45g/U.e45:0,O.e45?O.e45g/O.e45:0]],90,270,1740);
    out.push({cv,note:`Turnovers won ${U.tow} v ${O.tow}. 45 entries ${U.e45} v ${O.e45}, to a shot ${pc(U.e45s,U.e45)} v ${pc(O.e45s,O.e45)}.`})}
  /* 7 players */
  {const scU=sumScorers(U.sc).slice(0,7),won={};s.ev.forEach(e=>{if(e.tm!==C.usN||!e.pl)return;if(e.k==='tow'||(e.k==='ko'&&e.win===e.tm))won[e.pl]=(won[e.pl]||0)+1});const wl=Object.entries(won).sort((a,b)=>b[1]-a[1]).slice(0,6),subs=subList(m,f,pers).filter(z=>z.tm===C.usN);
    if(scU.length||wl.length){const{cv,x}=dkNew(C,'Players','',n++);dkPanel(x,90,230,840,760);x.fillStyle='#fff';x.font='700 38px "Barlow Condensed",sans-serif';x.fillText(`${C.usN.toUpperCase()} SCORERS`,120,290);let y=350;
      scU.forEach(q=>{x.font='600 36px Barlow,sans-serif';x.fillStyle='#fff';x.fillText(cardFit(x,plTxt(q.n),560,'600 36px Barlow,sans-serif'),120,y);x.textAlign='right';x.font='800 44px "Barlow Condensed",sans-serif';x.fillText(`${q.g}-${q.p}${q.f?` (${q.f}f)`:''}`,890,y);x.textAlign='left';y+=62});
      if(!scU.length){x.font='600 30px Barlow,sans-serif';x.fillStyle='rgba(255,255,255,.75)';x.fillText('No scorers tagged.',120,y)}
      dkPanel(x,990,230,840,subs.length?420:760);x.fillStyle='#fff';x.font='700 38px "Barlow Condensed",sans-serif';x.fillText('MOST BALL WON',1020,290);y=350;
      (wl.length?wl:[['No turnovers or kickouts won by named players',0]]).forEach(([p,c])=>{x.font='600 34px Barlow,sans-serif';x.fillStyle='#fff';x.fillText(cardFit(x,plTxt(p),600,'600 34px Barlow,sans-serif'),1020,y);if(c){x.textAlign='right';x.font='800 42px "Barlow Condensed",sans-serif';x.fillText(String(c),1790,y);x.textAlign='left'}y+=56});
      if(subs.length){dkPanel(x,990,680,840,310);x.fillStyle='#fff';x.font='700 38px "Barlow Condensed",sans-serif';x.fillText('SUBS',1020,740);y=790;subs.slice(0,4).forEach(z=>{y=dkText(x,`${z.lab}  ${z.txt}`,1020,y,780,44,'600 30px Barlow,sans-serif','#fff',1)+4})}
      out.push({cv,note:scU.map(q=>`${plTxt(q.n)} ${q.g}-${q.p}`).join(', ')})}}
  /* 8 discipline */
  if(U.fc+O.fc+U.yc+U.rc+O.yc+O.rc){const{cv,x}=dkNew(C,'Discipline','',n++);dkBars(x,C,[['Frees conceded',U.fc,O.fc,U.fc,O.fc],['Yellow cards',U.yc,O.yc,U.yc,O.yc],['Red cards',U.rc,O.rc,U.rc,O.rc],['Points scored from frees',U.freeTxt,O.freeTxt,U.freePts,O.freePts]],90,270,1740);
    out.push({cv,note:`Frees conceded ${U.fc} v ${O.fc}. Cards ${U.yc}Y ${U.rc}R v ${O.yc}Y ${O.rc}R.`})}
  /* 9 targets */
  {const tl=tgtList(U,O,true);if(tl.length){const{cv,x}=dkNew(C,'Against our targets','',n++);let y=300;tl.slice(0,8).forEach(t=>{x.beginPath();x.arc(120,y-14,18,0,Math.PI*2);x.fillStyle=t.st==='g'?'#1fd17a':t.st==='a'?'#f2b81d':t.st==='r'?'#ff5a5a':'#9aa8a0';x.fill();
      x.font='600 40px Barlow,sans-serif';x.fillStyle='#fff';x.fillText(t.l||t.label||'',170,y);x.textAlign='right';x.font='800 46px "Barlow Condensed",sans-serif';x.fillText(`${t.v??'–'}${t.u||''}  (target ${t.t}${t.u||''})`,DK.W-120,y);x.textAlign='left';y+=84});out.push({cv,note:tl.map(t=>`${t.l||''}: ${t.v??'–'} (target ${t.t})`).join('\n')})}}
  /* 10 half by half */
  if(s2.us.shots+s2.them.shots+s2.us.ko){const{cv,x}=dkNew(C,'Half by half','',n++);const A=s1.us,B=s2.us,A2=s1.them,B2=s2.them;
    const rows=[['Score',`${A.txt} v ${A2.txt}`,`${B.txt} v ${B2.txt}`],['Shots · conversion',`${A.shots} · ${A.conv??'–'}${A.conv!=null?'%':''}`,`${B.shots} · ${B.conv??'–'}${B.conv!=null?'%':''}`],[`Own ${isStick()?'puck-outs':'kickouts'} won`,`${A.kow}/${A.ko}`,`${B.kow}/${B.ko}`],['Turnovers won · lost',`${A.tow} · ${A.tol}`,`${B.tow} · ${B.tol}`],['45 entry to shot',A.e45?pc(A.e45s,A.e45):'–',B.e45?pc(B.e45s,B.e45):'–'],['Frees conceded',A.fc,B.fc]];
    dkPanel(x,90,230,1740,720);x.font='700 38px "Barlow Condensed",sans-serif';x.fillStyle='#fff';x.fillText(C.usN.toUpperCase(),130,300);x.textAlign='center';x.fillText('1ST HALF',1100,300);x.fillText('2ND HALF',1560,300);x.textAlign='left';
    let y=380;rows.forEach(([l,a,b])=>{x.fillStyle='rgba(255,255,255,.12)';x.fillRect(130,y-62,1660,2);x.font='600 36px Barlow,sans-serif';x.fillStyle='rgba(255,255,255,.85)';x.fillText(l,130,y);x.textAlign='center';x.font='800 48px "Barlow Condensed",sans-serif';x.fillStyle='#fff';x.fillText(String(a),1100,y);x.fillText(String(b),1560,y);x.textAlign='left';y+=96});
    out.push({cv,note:'Half by half for '+C.usN})}
  return out}
const dkName=()=>{const C=cardCtx('ft');return C?xsafe(`${C.usN} v ${C.them} ${fD(C.f.date)} report`):'Match report'};
async function dkOpen(){if(DK.busy)return;DK.busy=true;modal(`<h3>Match presentation</h3><p class="muted">Making the slides…</p>`,true);
  try{DK.slides=await dkBuild();DK.i=0}catch(e){DK.slides=[]}DK.busy=false;dkShow()}
function dkShow(){if(!DK.slides.length){modal(`<h3>Match presentation</h3><p>There isn’t enough tagged in this game to make a presentation yet.</p><div class="acts"><span class="sp"></span><button type="button" class="btn ghost" data-a="closeM">Close</button></div>`);return}
  const n=DK.slides.length,i=DK.i,src=DK.slides[i].url||(DK.slides[i].url=DK.slides[i].cv.toDataURL('image/jpeg',.9));
  modal(`<h3>Match presentation</h3><p class="small muted" style="margin:-6px 0 10px">${n} slides from this game. Share it as a PDF, download it for PowerPoint, or show it full screen.</p>
   <div class="dkview"><img id="dkimg" src="${src}" alt="Slide ${i+1} of ${n}"><button type="button" class="dknav prev" data-a="dkGo" data-id="-1" aria-label="Previous slide" ${i?'':'disabled'}>‹</button><button type="button" class="dknav next" data-a="dkGo" data-id="1" aria-label="Next slide" ${i<n-1?'':'disabled'}>›</button></div>
   <p class="small" style="text-align:center;margin:6px 0 0">Slide ${i+1} of ${n}</p><p class="small" id="dkmsg" role="status" style="margin:4px 0 0"></p>
   <div class="acts"><button type="button" class="btn" data-a="dkPdf">Share PDF</button><button type="button" class="btn ghost" data-a="dkPptx">PowerPoint</button><button type="button" class="btn ghost" data-a="dkFull">Full screen</button><span class="sp"></span><button type="button" class="btn ghost" data-a="closeM">Close</button></div>`,true)}
async function dkShare(blob,name,type){const file=new File([blob],name,{type});try{if(navigator.canShare&&navigator.canShare({files:[file]})){await navigator.share({files:[file],title:name});return'shared'}}catch(e){if(e&&e.name==='AbortError')return'cancelled'}
  await xDownload(name,new Uint8Array(await blob.arrayBuffer()),type);return'saved'}
async function dkPdf(){const msg=t=>{const e=$('#dkmsg');if(e)e.textContent=t};msg('Making the PDF…');try{await loadJsPdf()}catch(e){msg('The PDF maker needs the internet the first time. Try again with a connection.');return}
  const {jsPDF}=window.jspdf,d=new jsPDF({orientation:'landscape',unit:'px',format:[DK.W,DK.H],hotfixes:['px_scaling']});DK.slides.forEach((s,i)=>{if(i)d.addPage([DK.W,DK.H],'landscape');d.addImage(s.url||(s.url=s.cv.toDataURL('image/jpeg',.9)),'JPEG',0,0,DK.W,DK.H)});
  const r=await dkShare(d.output('blob'),dkName()+'.pdf','application/pdf');msg(r==='shared'?'Shared.':r==='saved'?'Saved to your downloads.':'')}
async function dkPptx(){const msg=t=>{const e=$('#dkmsg');if(e)e.textContent=t};msg('Making the PowerPoint…');try{await libLoad('libs/pptxgen.bundle.js')}catch(e){msg('The PowerPoint maker didn’t load. Try the PDF instead.');return}
  const p=new window.PptxGenJS();p.layout='LAYOUT_WIDE';p.title=dkName();DK.slides.forEach(s=>{const sl=p.addSlide();sl.addImage({data:s.url||(s.url=s.cv.toDataURL('image/jpeg',.9)),x:0,y:0,w:13.333,h:7.5});if(s.note)sl.addNotes(s.note)});
  const blob=await p.write({outputType:'blob'});const r=await dkShare(blob,dkName()+'.pptx','application/vnd.openxmlformats-officedocument.presentationml.presentation');msg(r==='shared'?'Shared.':r==='saved'?'Saved to your downloads.':'')}
function dkFull(){const el=$('.dkview');if(!el)return;(el.requestFullscreen||el.webkitRequestFullscreen||(()=>{})).call(el)}
window.addEventListener('keydown',e=>{if(!$('#dkimg')||!$('#mdl').classList.contains('show'))return;if(e.key==='ArrowRight'||e.key==='PageDown'){A.dkGo(1);e.preventDefault()}else if(e.key==='ArrowLeft'||e.key==='PageUp'){A.dkGo(-1);e.preventDefault()}});
Object.assign(A,{dkOpen,dkPdf,dkPptx,dkFull,dkGo:d=>{const n=DK.slides.length;DK.i=Math.max(0,Math.min(n-1,DK.i+ +d));const full=document.fullscreenElement;if(full){const img=$('#dkimg');const s=DK.slides[DK.i];if(img)img.src=s.url||(s.url=s.cv.toDataURL('image/jpeg',.9));const pv=$('.dknav.prev'),nx=$('.dknav.next');if(pv)pv.disabled=!DK.i;if(nx)nx.disabled=DK.i>=n-1}else dkShow()}});
