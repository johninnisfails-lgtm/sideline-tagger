# Extra time: two more periods (3 = extra time 1st half, 4 = extra time 2nd half) everywhere halves are used.
import sys
path=sys.argv[1]
H=open(path,encoding='utf-8').read()
def rep(a,b):
    global H
    n=H.count(a)
    if n!=1: raise SystemExit('anchor found %d times: %r'%(n,a[:110]))
    H=H.replace(a,b)
if 'const perName=' in H: raise SystemExit('already added')
rep("const perOf=e=>String(e.per||'1');",
"""const perOf=e=>String(e.per||'1');
const PERS_ALL=['1','2','3','4'];
const perName=p=>({'1':'1st half','2':'2nd half','3':'Extra time 1st half','4':'Extra time 2nd half'})[String(p)]||'1st half';
const perLow=p=>({'1':'1st half','2':'2nd half','3':'1st half of extra time','4':'2nd half of extra time'})[String(p)]||'1st half';
const perShort=p=>({'1':'1H','2':'2H','3':'ET1','4':'ET2'})[String(p)]||'1H';
const ftPers=m=>['1','2',...['3','4'].filter(p=>(m.ev||[]).some(e=>perOf(e)===p)||+((m.clock||{}).half||1)>=+p)];""")
rep("const tLab=(per,t)=>`${per==='2'?'2H':'1H'} ${Math.floor((t||0)/60)}′`;","const tLab=(per,t)=>`${perShort(per)} ${Math.floor((t||0)/60)}′`;")
rep("${e.per==='2'?'2H':'1H'} ${mmss(e.t||0)}","${perShort(perOf(e))} ${mmss(e.t||0)}")
rep("from:i===1&&ts[0]===0?(per==='2'?'the start of the 2nd half':'throw-in'):tLab(per,ts[i-1]),to:open?(live&&per===curHalf(m)?'now':per==='1'?'half-time':'full-time'):tLab(per,ts[i])",
    "from:i===1&&ts[0]===0?(per==='1'?'throw-in':'the start of the '+perLow(per)):tLab(per,ts[i-1]),to:open?(live&&per===curHalf(m)?'now':per==='1'?'half-time':per==='3'?'the extra-time break':per==='2'&&pers.includes('3')?'the end of normal time':'full-time'):tLab(per,ts[i])")
rep("o.per==='M'?'Match':o.per==='2'?'2nd half':'1st half'","o.per==='M'?'Match':perName(o.per)")
rep("rows.push([perOf(e)==='2'?'2nd half':'1st half',","rows.push([perName(perOf(e)),")
# scoreboard and controls
rep("<span class=\"small\">${half===1?'1H':'2H'}</span>","<span class=\"small\">${perShort(half)}</span>")
rep("<div class=\"small muted\">${half===1?'1st':'2nd'} half</div>","<div class=\"small muted\">${perName(half)}</div>")
rep("data-a=\"lhalf\">${half===1?'2nd half':'1st half'}</button>","data-a=\"lhalf\">${({1:'2nd half',2:'1st half',3:'ET 2nd half',4:'ET 1st half'})[half]||'2nd half'}</button>")
rep("m.clock={half:(m.clock&&m.clock.half)===2?1:2,base:0,run:false,at:0};liveSave(m)},",
    "m.clock={half:({1:2,2:1,3:4,4:3})[(m.clock&&m.clock.half)||1]||2,base:0,run:false,at:0};liveSave(m)},\n lper:p=>{const f=pickFix('liveF'),m0=f&&liveDoc(f.id);if(!m0)return;const m=JSON.parse(JSON.stringify(m0));m.clock={half:+p,base:0,run:false,at:0};liveSave(m);render()},")
rep("${b('lhalf',half===1?'Start 2nd half':'Back to 1st half')}",
    "${b('lhalf',({1:'Start 2nd half',2:'Back to 1st half',3:'Start extra time 2nd half',4:'Back to extra time 1st half'})[half]||'Start 2nd half')}${half>=2?b(half===2?'et':'normal',half===2?'Start extra time':'Back to normal time'):''}")
rep("vid:()=>A.vidOpen(),","vid:()=>A.vidOpen(),et:()=>A.lper(3),normal:()=>A.lper(2),")
# summaries cover extra time
n=H.count("pers=kind==='ht'?['1']:['1','2'],")
if n!=3: raise SystemExit('summary pers found %d times'%n)
H=H.replace("pers=kind==='ht'?['1']:['1','2'],","pers=kind==='ht'?['1']:ftPers(m),")
rep("${per==='1'?'1st':'2nd'} half</div><div class=\"blks\">","${perName(per)}</div><div class=\"blks\">")
rep("return wormSVG(m,['1','2'],usN,c1,c2,true)","return wormSVG(m,PERS_ALL,usN,c1,c2,true)")
# score worm with any number of periods
rep("""  const two=pers.includes('2')&&(!live||half==='2'||ev.some(e=>perOf(e)==='2'));
  const h1=Math.max(1800,halfEnd(m,ev,'1',live)),h2=two?Math.max(1800,halfEnd(m,ev,'2',live)):0,TT=h1+h2,X=e=>(perOf(e)==='2'?h1:0)+(e.t||0);""",
"""  const ps=pers.filter(p=>p==='1'||(p==='2'&&!live)||ev.some(e=>perOf(e)===p)||+half>=+p),len=p=>Math.max(+p>2?600:1800,halfEnd(m,ev,p,live)),off={};let acc=0;ps.forEach(p=>{off[p]=acc;acc+=len(p)});
  const TT=acc,X=e=>(off[perOf(e)]||0)+(e.t||0);""")
rep("const endX=live?Math.max((half==='2'?h1:0)+clockSecs(m),pts[pts.length-1][0]):TT;","const endX=live?Math.max((off[half]||0)+clockSecs(m),pts[pts.length-1][0]):TT;")
rep("for(let s=600;s<h1;s+=600)ticks.push(px(s));if(two)for(let s=600;s<h2;s+=600)ticks.push(px(h1+s));","ps.forEach(p=>{for(let s=600;s<len(p);s+=600)ticks.push(px(off[p]+s))});")
rep("""${two?`<line x1="${px(h1).toFixed(1)}" y1="0" x2="${px(h1).toFixed(1)}" y2="${H}" stroke="currentColor" stroke-opacity=".5" stroke-dasharray="3 3"/><text x="${(px(h1)+3).toFixed(1)}" y="10" font-size="8" fill="currentColor" fill-opacity=".6">HT</text>`:''}""",
"""${ps.slice(1).map(p=>`<line x1="${px(off[p]).toFixed(1)}" y1="0" x2="${px(off[p]).toFixed(1)}" y2="${H}" stroke="currentColor" stroke-opacity=".5" stroke-dasharray="3 3"/><text x="${(px(off[p])+3).toFixed(1)}" y="10" font-size="8" fill="currentColor" fill-opacity=".6">${p==='2'?'HT':p==='3'?'FT':'ET HT'}</text>`).join('')}""")
rep("""<div class="ltwl small muted"><span style="width:${two?(px(h1)/W*100).toFixed(1):100}%">1st half</span>${two?`<span style="flex:1">2nd half${live?'':' · full-time'}</span>`:''}</div>""",
"""<div class="ltwl small muted">${ps.map(p=>`<span style="width:${(px(len(p))/W*100).toFixed(1)}%">${({'1':'1st half','2':'2nd half','3':'ET','4':'ET'})[p]}</span>`).join('')}</div>""")
# XML: lay extra time after normal time
rep("let off={1:0,2:0};if(m.live){const h1=Math.max(0,...ev.filter(e=>String(e.per||'1')==='1').map(e=>e.t||0));off={1:0,2:Math.max(h1+120,35*60)}}",
"let off={1:0,2:0,3:0,4:0};if(m.live){const hEnd=p=>Math.max(0,...ev.filter(e=>String(e.per||'1')===p).map(e=>e.t||0));off[2]=Math.max(hEnd('1')+120,35*60);off[3]=off[2]+Math.max(hEnd('2')+300,35*60);off[4]=off[3]+Math.max(hEnd('3')+120,12*60)}")
# scouting: 10-minute spells are for normal time
rep("if(v){(mine?P.segF:P.segA)[segOf(e)]+=v;","if(v){if(+perOf(e)<=2)(mine?P.segF:P.segA)[segOf(e)]+=v;")

# tagging from video: extra-time throw-ins too
rep("function vidHalfAt(m,t){const o=m.vid||{};return o.o2!=null&&t>=o.o2?'2':'1'}","function vidHalfAt(m,t){const o=m.vid||{};return o.o4!=null&&t>=o.o4?'4':o.o3!=null&&t>=o.o3?'3':o.o2!=null&&t>=o.o2?'2':'1'}")
rep("const h=String((m.clock&&m.clock.half)||1),o=h==='2'?m.vid.o2:m.vid.o1;if(o!=null)","const h=String((m.clock&&m.clock.half)||1),o=m.vid['o'+h];if(o!=null)")
rep("h=vidHalfAt(m,t),base=h==='2'?o.o2:o.o1;return base==null?`Video ${vtFmt(t)} · set the throw-in below`:`${h==='2'?'2nd':'1st'} half ${vtFmt(t-base)} · video ${vtFmt(t)}`}",
    "h=vidHalfAt(m,t),base=o['o'+h];return base==null?`Video ${vtFmt(t)} · set the throw-in below`:`${perName(h)} ${vtFmt(t-base)} · video ${vtFmt(t)}`}")
rep("""data-a="vidSet" data-id="2">2nd half throw-in is here${o.o2!=null?' ('+vtFmt(o.o2)+')':''}</button>""",
    """data-a="vidSet" data-id="2">2nd half throw-in is here${o.o2!=null?' ('+vtFmt(o.o2)+')':''}</button>${o.o2!=null?`<button type="button" class="btn ${o.o3!=null?'ghost':''}" data-a="vidSet" data-id="3">Extra time throw-in is here${o.o3!=null?' ('+vtFmt(o.o3)+')':''}</button>`:''}${o.o3!=null?`<button type="button" class="btn ${o.o4!=null?'ghost':''}" data-a="vidSet" data-id="4">Extra time 2nd half is here${o.o4!=null?' ('+vtFmt(o.o4)+')':''}</button>`:''}""")
open(path,'w',encoding='utf-8').write(H)
print('extra time added to',path)
