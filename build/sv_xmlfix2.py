import sys
p=sys.argv[1];H=open(p,encoding='utf-8').read()
if 'function xmlSave(' in H: print('already');sys.exit()
s=H.index("  try{const file=new File([txt],name,{type:'application/xml'});")
e=H.index("catch(e){xToast('Couldn’t save the file here.')}}",s)+len("catch(e){xToast('Couldn’t save the file here.')}}")
H=H[:s]+"  try{const r=await xmlSave(name,txt);if(r)xToast(r)}catch(e){xmlFallback(name,txt,e&&(e.name+': '+e.message)||String(e))}}\n"+r'''async function xmlSave(name,txt,type){type=type||'application/xml';let why='';const blob=new Blob([txt],{type});
  try{const file=new File([blob],name,{type});if(matchMedia('(pointer:coarse)').matches&&navigator.canShare&&navigator.canShare({files:[file]})){await navigator.share({files:[file],title:name});return 'Shared '+name}}catch(e){if(e&&e.name==='AbortError')return null;why=e&&(e.name+': '+e.message)||''}
  try{const u=URL.createObjectURL(blob),a=document.createElement('a');a.href=u;a.download=name;a.rel='noopener';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),60000);return 'Saved '+name+' to your Downloads'}catch(e){why=e&&(e.name+': '+e.message)||String(e)}
  if(window.showSaveFilePicker&&window.self===window.top){try{const h=await window.showSaveFilePicker({suggestedName:name,types:[{description:'XML file',accept:{[type]:['.'+name.split('.').pop()]}}]});const w=await h.createWritable();await w.write(blob);await w.close();return 'Saved '+name}catch(e){why=e&&e.name==='AbortError'?'the Save window was closed or blocked':e&&(e.name+': '+e.message)||why;xmlFallback(name,txt,why);return null}}
  try{const u='data:'+type+';charset=utf-8,'+encodeURIComponent(txt),a=document.createElement('a');a.href=u;a.download=name;document.body.appendChild(a);a.click();a.remove();return 'Saved '+name+' to your Downloads'}catch(e){why=e&&(e.name+': '+e.message)||why}
  xmlFallback(name,txt,why);return null}
function xmlFallback(name,txt,why){A.xmlCopy=xmlCopy;modal(`<h3>Save ${esc(name)}</h3><p class="muted">This browser blocked the download${why?` (${esc(why)})`:''}. Copy the file below, paste it into Notepad (or TextEdit) and save it as <b>${esc(name)}</b>.</p><textarea id="xmlfb" readonly style="width:100%;height:240px;font:12px monospace">${esc(txt)}</textarea><div class="row" style="gap:8px;margin-top:10px"><button class="btn pri" data-a="xmlCopy">Copy</button><button class="btn" data-a="closeM">Close</button></div>`,true)}
function xmlCopy(){const t=document.getElementById('xmlfb');if(!t)return;const ok=()=>xToast('Copied. Paste it into Notepad and save it.');if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t.value).then(ok,()=>{t.select();document.execCommand('copy');ok()});else{t.select();document.execCommand('copy');ok()}}
'''+H[e:]
open(p,'w',encoding='utf-8').write(H);print('ok')
