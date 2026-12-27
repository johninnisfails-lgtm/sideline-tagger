import sys
p=sys.argv[1];H=open(p,encoding='utf-8').read()
a="a.download=name;document.body.appendChild(a);a.click();setTimeout("
b="a.download=BKNAME+' backup '+today()+'.json';document.body.appendChild(a);a.click();a.remove();"
if a not in H and b not in H: print('already');sys.exit()
assert H.count(a)==1 and H.count(b)==1
H=H.replace(a,"a.download=name;a.click();setTimeout(").replace(b,"a.download=BKNAME+' backup '+today()+'.json';a.click();")
open(p,'w',encoding='utf-8').write(H);print('ok')
