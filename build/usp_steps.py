# Tagger-only part of the extras (the rest comes from Sideline View, added by tools/sv_usp.py):
# the scouting file also looks in every other team on the phone.
rep("async function scoutSources(){return[{label:CLUB.short||CLUB.name||'This team',ms:T.matches}]}",
 "async function scoutSources(){const out=[];for(const t of TEAMS.list){let ms=[];if(t.id===TEAMS.cur)ms=T.matches;else{try{const d=await kvGet('data:'+t.id)||{};ms=Array.isArray(d.matches)?mergeM(d.matches):[]}catch(e){}}out.push({label:tLabel(t),ms})}return out}")
