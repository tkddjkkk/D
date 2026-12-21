L=open('index.html').read().split('\n')
head='\n'.join(L[0:48]);chibi='\n'.join(L[123:199]);helpers='\n'.join(L[237:269])
def rep(s,a,b):
    assert a in s,a[:50]; return s.replace(a,b)
head=rep(head,'<div id="vig"></div>','<div id="vig"></div><div id="dim" style="position:absolute;inset:0;background:#000;opacity:0;pointer-events:none"></div>')
for a,b in [('rgba(20,0,12,.55)','rgba(0,4,12,.65)'),('rgba(40,20,35,.75)','rgba(10,18,32,.8)'),('rgba(255,160,200,.35)','rgba(120,230,255,.5)'),('#1a1016','#050a12'),('#2a0f1e','#0a1424'),
 ('rgba(28,6,22,.72)','rgba(6,14,28,.8)'),('rgba(255,127,176,.85)','rgba(120,230,255,.9)'),('rgba(255,60,140,.55)','rgba(60,200,255,.5)'),('rgba(255,90,160,.25)','rgba(120,230,255,.2)'),('#ffc2da','#bfeaff'),('#ffd84a','#8af0ff')]:
    head=rep(head,a,b)
helpers=rep(helpers,'c===devil','c===bossC')
out=head+'\n'+chibi+'\n'+helpers+'\n'+open('hk_scene.js').read()+"\nawait document.fonts.load('34px P');await document.fonts.load('15px PB');\nwindow.ready=true;\n</script></body></html>\n"
out=out.replace('toneMappingExposure=.9','toneMappingExposure=.95')
open('hk.html','w').write(out);print(len(out))
