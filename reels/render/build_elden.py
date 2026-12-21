L=open('index.html').read().split('\n')
head='\n'.join(L[0:48]);chibi='\n'.join(L[123:199]);helpers='\n'.join(L[237:269])
assert 'return root}' in chibi.splitlines()[-1] and 'function chibi' in chibi
assert helpers.lstrip().startswith('// ---------- helpers') and 'function ui' in helpers
def rep(s,a,b):
    assert a in s,a[:50]; return s.replace(a,b)
head=rep(head,'<div id="vig"></div>','<div id="vig"></div><div id="dim" style="position:absolute;inset:0;background:#000;opacity:0;pointer-events:none"></div>')
for a,b in [('rgba(20,0,12,.55)','rgba(14,8,0,.6)'),('rgba(40,20,35,.75)','rgba(30,20,8,.78)'),('rgba(255,160,200,.35)','rgba(255,215,130,.5)'),('#1a1016','#1b1208'),('#2a0f1e','#2a1a08'),
 ('rgba(28,6,22,.72)','rgba(28,18,6,.78)'),('rgba(255,127,176,.85)','rgba(255,205,110,.95)'),('rgba(255,60,140,.55)','rgba(255,170,50,.55)'),('rgba(255,90,160,.25)','rgba(255,200,90,.25)'),('#ffc2da','#ffe2a8')]:
    head=rep(head,a,b)
helpers=rep(helpers,'c===devil','c===melina')
scene=open('elden_scene.js').read()
out=head+'\n'+chibi+'\n'+helpers+'\n'+scene+"\nawait document.fonts.load('34px P');await document.fonts.load('15px PB');await document.fonts.load('900 84px \"Noto Sans Runic\"').catch(()=>{});\nwindow.ready=true;\n</script></body></html>\n"
out=out.replace('toneMappingExposure=1.1','toneMappingExposure=.82').replace('.5,.5,.93)','.5,.4,.98)')
open('elden.html','w').write(out);print(len(out))
