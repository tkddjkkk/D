
// ================= ELDEN RING reel: world + scenes =================
cam.far=400;cam.updateProjectionMatrix();
const GOLD=0xffc24a;
// ---------- lights ----------
const hemi=new THREE.HemisphereLight(0xcfe8ff,0x2a2a4a,1.0);scene.add(hemi);
const sun=new THREE.DirectionalLight(0xe8f0ff,2.4);sun.position.set(-12,9,14);sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-14,right:14,top:14,bottom:-14,near:1,far:70});sun.shadow.bias=-.0004;sun.shadow.radius=4;
scene.add(sun,sun.target);
const fillB=new THREE.DirectionalLight(0x7a8cff,.5);fillB.position.set(10,5,-6);scene.add(fillB);
const treeLight=new THREE.PointLight(0x3ae0c8,150,100,1.6);treeLight.position.set(0,14,-44);scene.add(treeLight);
const graceLight=new THREE.PointLight(0x80e8ff,0,10,1.6);scene.add(graceLight);
const bossLight=new THREE.PointLight(0xff4a1a,0,12,1.8);scene.add(bossLight);
scene.fog=new THREE.Fog(0x4a7a90,46,170);

// ---------- sky dome ----------
function makeSky(kind){const c=document.createElement('canvas');c.width=2048;c.height=1024;const x=c.getContext('2d');
 const g=x.createLinearGradient(0,0,0,1024);
 if(kind==='gold'){[[0,'#0a1030'],[.22,'#1a2a62'],[.38,'#3a5a9a'],[.46,'#6aa6c8'],[.5,'#a8e6e0'],[.53,'#d8fff0'],[.56,'#2a4a4a'],[1,'#0a1414']].forEach(([p,col])=>g.addColorStop(p,col))}
 else{[[0,'#04041a'],[.3,'#0b0d36'],[.44,'#262a62'],[.5,'#6a5a9a'],[.53,'#4a3a6a'],[.56,'#1a1430'],[1,'#080614']].forEach(([p,col])=>g.addColorStop(p,col))}
 x.fillStyle=g;x.fillRect(0,0,2048,1024);
 let s=11;const r=()=>{s=(s*16807)%2147483647;return (s-1)/2147483646};
 for(let i=0;i<(kind==='gold'?220:700);i++){const yy=r()*r()*(kind==='gold'?380:470);x.globalAlpha=.35+r()*.65;x.fillStyle=r()>.8?'#ffe2a8':'#ffffff';const rr=.6+r()*1.6;x.beginPath();x.arc(r()*2048,yy,rr,0,7);x.fill()}
 x.globalAlpha=1;const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t}
const skyGold=makeSky('gold'),skyNight=makeSky('night');
const sky=new THREE.Mesh(new THREE.SphereGeometry(300,48,32),new THREE.MeshBasicMaterial({map:skyGold,side:THREE.BackSide,fog:false,depthWrite:false}));sky.rotation.y=Math.PI;scene.add(sky);
function mood(m){const gold=m==='gold';sky.material.map=gold?skyGold:skyNight;
 scene.fog.color.set(gold?0x4a7a90:0x1a1638);scene.fog.near=gold?46:20;scene.fog.far=gold?170:120;
 hemi.color.set(gold?0xcfe8ff:0x8aa0ff);hemi.groundColor.set(gold?0x3a2a4a:0x1a1030);hemi.intensity=gold?.42:.4;
 sun.color.set(gold?0xe8f0ff:0x9db0ff);sun.intensity=gold?1.3:.9;fillB.intensity=gold?.5:.9}

// ---------- terrain ----------
const hfun=(x,z)=>{const r=Math.hypot(x,z);const k=THREE.MathUtils.smoothstep(r,16,34);return k*(Math.sin(x*.13+1)*Math.cos(z*.11)*2.2+Math.sin(x*.05+z*.07)*3.4+Math.sin(z*.21)*.6)};
{const tg=new THREE.PlaneGeometry(300,300,240,240);tg.rotateX(-Math.PI/2);const pos=tg.attributes.position;const col=new Float32Array(pos.count*3);const c=new THREE.Color();
 for(let i=0;i<pos.count;i++){const x=pos.getX(i),z=pos.getZ(i);const y=hfun(x,z);pos.setY(i,y);c.setHSL(.42+.03*Math.sin(x*.2+z*.1),.38,.26+.03*y+.04*Math.sin(z*.3+x*.17));col[i*3]=c.r;col[i*3+1]=c.g;col[i*3+2]=c.b}
 tg.setAttribute('color',new THREE.BufferAttribute(col,3));tg.computeVertexNormals();
 const ground=new THREE.Mesh(tg,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.95}));ground.receiveShadow=true;scene.add(ground)}
// grass + golden flowers
{const gg=new THREE.ConeGeometry(.032,.42,4);gg.translate(0,.32,0);const N=7000;
 const gm=new THREE.InstancedMesh(gg,new THREE.MeshStandardMaterial({color:0xffffff,roughness:.9}),N);const d=new THREE.Object3D();
 for(let i=0;i<N;i++){const a=rnd()*6.283,r=Math.sqrt(rnd())*30;const x=Math.cos(a)*r,z=Math.sin(a)*r-4;d.position.set(x,hfun(x,z),z);d.rotation.set((rnd()-.5)*.5,rnd()*6,(rnd()-.5)*.5);d.scale.set(1,.7+rnd()*.9,1);d.updateMatrix();gm.setMatrixAt(i,d.matrix);gm.setColorAt(i,new THREE.Color().setHSL(.4+rnd()*.08,.5,.3+rnd()*.2))}
 gm.instanceColor.needsUpdate=true;scene.add(gm);
 const fm=new THREE.InstancedMesh(sph(.07,8),new THREE.MeshBasicMaterial({color:0x9af0ff}),260);
 for(let i=0;i<260;i++){const a=rnd()*6.283,r=Math.sqrt(rnd())*24;const x=Math.cos(a)*r,z=Math.sin(a)*r-3;d.position.set(x,hfun(x,z)+.22,z);d.rotation.set(0,0,0);d.scale.setScalar(.7+rnd()*.8);d.updateMatrix();fm.setMatrixAt(i,d.matrix)}
 scene.add(fm)}
// ruins
const ruins=new THREE.Group();scene.add(ruins);
for(let i=0;i<9;i++){const a=rnd()*6.283,r=7+rnd()*14;const x=Math.cos(a)*r,z=Math.sin(a)*r-6;if(Math.abs(x)<2.2&&z>-3&&z<5)continue;const h=1.2+rnd()*3;
 const p=add(ruins,new THREE.CylinderGeometry(.38,.45,h,10),M(0x9a96a2,{roughness:.9}),x,hfun(x,z)+h/2-.05,z);p.rotation.z=(rnd()-.5)*.12;
 add(ruins,new THREE.BoxGeometry(.95,.18,.95),M(0x8a8692,{roughness:.9}),x,hfun(x,z)+h-.02,z).rotation.y=rnd()}

// ---------- Erdtree ----------
const treeY=hfun(0,-52)-.5;const tree=new THREE.Group();tree.position.set(0,treeY,-52);scene.add(tree);
const barkM=M(0x3a5a6a,{emissive:0x1a6a7a,emissiveIntensity:.3,roughness:.7});
add(tree,new THREE.CylinderGeometry(1.7,3.4,11,32),barkM,0,5,0,false);
for(let i=0;i<7;i++){const a=i/7*6.283+.3;const cv=new THREE.CatmullRomCurve3([V3(Math.cos(a)*1.5,1.5,Math.sin(a)*1.5),V3(Math.cos(a)*4,.9,Math.sin(a)*4),V3(Math.cos(a)*8,.2,Math.sin(a)*8)]);add(tree,new THREE.TubeGeometry(cv,24,.75,10),barkM,0,0,0,false)}
const goldM=M(0x9af0ff,{emissive:0x2ad0c0,emissiveIntensity:.6,roughness:.5});
for(let i=0;i<11;i++){const a=i/11*6.283;const rr=11+rnd()*4;const cv=new THREE.CatmullRomCurve3([V3(0,9,0),V3(Math.cos(a)*rr*.35,13+rnd()*2,Math.sin(a)*rr*.35),V3(Math.cos(a)*rr*.75,17+rnd()*2,Math.sin(a)*rr*.75),V3(Math.cos(a)*rr,18.5+rnd()*2.5,Math.sin(a)*rr)]);add(tree,new THREE.TubeGeometry(cv,30,.5,8),goldM,0,0,0,false)}
{const N=900;const lm=new THREE.InstancedMesh(new THREE.SphereGeometry(1,10,8),new THREE.MeshStandardMaterial({color:0xffffff,emissive:0x20c8b8,emissiveIntensity:.4,roughness:.6}),N);const d=new THREE.Object3D();
 for(let i=0;i<N;i++){const a=rnd()*6.283,rr=Math.sqrt(rnd())*16;const y=17+(1-Math.pow(rr/16,2))*7+rnd()*3;d.position.set(Math.cos(a)*rr,y,Math.sin(a)*rr);d.scale.set(1.4+rnd()*1.2,.6+rnd()*.35,1.4+rnd()*1.2);d.rotation.set(0,rnd()*3,0);d.updateMatrix();lm.setMatrixAt(i,d.matrix);lm.setColorAt(i,new THREE.Color().setHSL(.47+rnd()*.05,.8,.55+rnd()*.14))}
 lm.instanceColor.needsUpdate=true;tree.add(lm)}
const glowTex=(()=>{const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');const g=x.createRadialGradient(128,128,0,128,128,128);g.addColorStop(0,'rgba(150,255,235,.95)');g.addColorStop(.35,'rgba(60,200,200,.45)');g.addColorStop(1,'rgba(30,160,200,0)');x.fillStyle=g;x.fillRect(0,0,256,256);return new THREE.CanvasTexture(c)})();
const tglow=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,opacity:.3,fog:false}));tglow.scale.set(62,44,1);tglow.position.set(0,20,-6);tree.add(tglow);

// ---------- Elden Ring + shards ----------
const ringG=new THREE.Group();ringG.position.set(0,16,-30);scene.add(ringG);
const SEG=14,segs=[];const ringMat=new THREE.MeshStandardMaterial({color:0x9af0ff,emissive:0x20c8e8,emissiveIntensity:1.8,metalness:.4,roughness:.3});
for(let i=0;i<SEG;i++){const a=(i+.465)*Math.PI*2/SEG;const dir=V3(Math.cos(a),Math.sin(a),0);const g=new THREE.Group();ringG.add(g);
 const m=new THREE.Mesh(new THREE.TorusGeometry(6,.3,14,24,Math.PI*2/SEG*.93),ringMat);m.rotation.z=i*Math.PI*2/SEG;m.position.copy(dir).multiplyScalar(-6);g.add(m);
 g.userData={dir,spin:(rnd()-.5)*7,vz:(rnd()-.35)*7,sx:(rnd()-.5)*5};segs.push(g)}
const innerRing=new THREE.Mesh(new THREE.TorusGeometry(4.6,.1,10,64),ringMat);ringG.add(innerRing);
const shardG=new THREE.OctahedronGeometry(.2);const shardM=new THREE.MeshStandardMaterial({color:0xd8c0ff,emissive:0x9a5aff,emissiveIntensity:1.4,roughness:.3});

// ---------- characters ----------
function mk(o){return chibi(Object.assign({eyeDark:0x1a1014,iris:0x6a4a2a},o))}
function armor(c,col=0x7a7f8c){const b=c.userData.body;const pm=PM(col,{metalness:.35,roughness:.4,emissive:col,emissiveIntensity:.08});
 add(b,sph(.315,32),pm,0,.7,.07).scale.set(1,.95,.82);c.userData.arms.forEach(a=>add(a,sph(.13,20),pm,0,.02,0));
 add(b,new THREE.TorusGeometry(.3,.035,8,32),M(0xc89a3a,{emissive:0x6a4a10,emissiveIntensity:.4}),0,.5,0).rotation.x=Math.PI/2}
function cape(c,col){add(c.userData.body,new THREE.CylinderGeometry(.42,.66,1.0,28,1,true,Math.PI*.55,Math.PI*.9),M(col,{side:THREE.DoubleSide,roughness:.9}),0,.6,-.08)}
function sword(c,len,col,glow=0,w=.07){const arm=c.userData.arms[1];const g=new THREE.Group();arm.add(g);
 const bm=M(col,{metalness:.3,roughness:.35,emissive:glow?0xff4a10:0x000000,emissiveIntensity:glow});
 add(g,new THREE.BoxGeometry(w,len,w*.22),bm,0,-.4-len/2,0);add(g,new THREE.BoxGeometry(w*3.4,w*.55,w*.8),M(0xc89a3a,{emissive:0x6a4a10,emissiveIntensity:.5}),0,-.4,0);
 add(g,new THREE.CylinderGeometry(w*.35,w*.35,.2,8),M(0x3a2a1a),0,-.32,0);return g}
function crown(c,col){const h=c.userData.head;const g=new THREE.Group();g.position.set(0,.64,.0);h.add(g);const m=M(col,{metalness:.35,roughness:.3,emissive:col,emissiveIntensity:.5});
 add(g,new THREE.TorusGeometry(.2,.03,8,24),m).rotation.x=Math.PI/2;for(let i=0;i<5;i++){const a=i/5*6.283;add(g,new THREE.ConeGeometry(.045,.17,8),m,Math.cos(a)*.2,.1,Math.sin(a)*.2)}}
function hood(c,col){const h=c.userData.head;const m=add(h,new THREE.SphereGeometry(.72,40,24,0,Math.PI*2,0,Math.PI*.62),M(col,{roughness:.95,side:THREE.DoubleSide}),0,.04,-.1);m.scale.set(1.12,1.0,1.08);m.rotation.x=-.1}

const tarn=mk({outfit:0x3b3f4a,sleeve:0x3b3f4a,pants:0x23252c,shoes:0x15151a,hairColor:0x2a2840,hairSheen:0x9aa0ff,iris:0x4aa8ff,bangN:10,sideLen:.4,backLen:.5});
armor(tarn);cape(tarn,0x1f4a7a);const tarnSword=sword(tarn,.8,0xdfe6f5);
const melina=mk({outfit:0xe8f4f4,sleeve:0xe8f4f4,pants:0x4a6a7a,shoes:0x2a3a4a,hairColor:0x3aa8d8,hairSheen:0xd8f8ff,iris:0xa070ff,lashes:true,twin:true,bangN:10,sideLen:.5,backLen:.5,skirt:true,trim:0x7ad8e8});
const boss=mk({outfit:0x2a2a3a,sleeve:0x2a2a3a,pants:0x1e1e2a,shoes:0x10101a,hairColor:0x9aa0b8,hairSheen:0xffffff,iris:0xffa030,eyeDark:0x2a1608,horns:true,fang:true,bangN:11,sideLen:.6,backLen:.7});
armor(boss,0x5a5560);cape(boss,0x4a1418);const bossSword=sword(boss,1.15,0x4a4a54,1.4,.12);boss.scale.setScalar(2.5);
const demiDefs=[{outfit:0x8a1f1f,hairColor:0xe0502a,hairSheen:0xffc27a,iris:0xff5a2a,backLen:.85,crown:0xffd36a},
 {outfit:0x9fb8dc,hairColor:0xc9d6ea,hairSheen:0xdde8ff,iris:0x6ab8ff,backLen:.95,twin:true,lashes:true,crown:0xdfe8ff},
 {outfit:0x4b2a86,hairColor:0x8a5ae0,hairSheen:0xe0c8ff,iris:0xc08aff,backLen:.6,horns:true,crown:0xd0a0ff},
 {outfit:0x2b6a3f,hairColor:0xa4d870,hairSheen:0xf0ffd0,iris:0x70e070,backLen:.5,wings:true,crown:0xb0ff90}];
const demis=demiDefs.map(o=>{const c=mk({outfit:o.outfit,sleeve:o.outfit,pants:o.outfit,shoes:0x201820,hairColor:o.hairColor,hairSheen:o.hairSheen,iris:o.iris,twin:o.twin,horns:o.horns,wings:o.wings,lashes:o.lashes,bangN:10,sideLen:.55,backLen:o.backLen});crown(c,o.crown);armor(c,o.outfit);cape(c,o.outfit);return c});
const shards=demis.map(()=>{const m=new THREE.Mesh(shardG,shardM);m.scale.set(1.2,2.4,1.2);scene.add(m);return m});
scene.add(tarn,melina,boss,...demis);
const allChars=[tarn,melina,boss,...demis];

// ---------- props: grace beam, castle, arena, trophy, runes ----------
const beamTex=(()=>{const c=document.createElement('canvas');c.width=8;c.height=256;const x=c.getContext('2d');const g=x.createLinearGradient(0,256,0,0);g.addColorStop(0,'rgba(150,255,235,.95)');g.addColorStop(.25,'rgba(90,220,230,.55)');g.addColorStop(1,'rgba(60,180,220,0)');x.fillStyle=g;x.fillRect(0,0,8,256);return new THREE.CanvasTexture(c)})();
const grace=new THREE.Group();scene.add(grace);
{const bm=new THREE.MeshBasicMaterial({map:beamTex,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide,fog:false,opacity:.17});
 add(grace,new THREE.CylinderGeometry(.85,1.1,32,32,1,true),bm,0,16,0,false);
 add(grace,new THREE.CylinderGeometry(.3,.5,32,24,1,true),bm,0,16,0,false);
 const disc=add(grace,new THREE.CircleGeometry(1.8,48),new THREE.MeshBasicMaterial({color:0x8ae8f0,transparent:true,opacity:.45,blending:THREE.AdditiveBlending,depthWrite:false}),0,.04,0,false);disc.rotation.x=-Math.PI/2;
 const rg=add(grace,new THREE.TorusGeometry(1.7,.04,8,64),new THREE.MeshBasicMaterial({color:0xc8f8ff}),0,.06,0,false);rg.rotation.x=Math.PI/2}
const castle=new THREE.Group();castle.position.set(-22,0,-34);scene.add(castle);
{const wm=M(0x7a7a88,{roughness:.9}),rm=M(0x3a4a5a,{roughness:.8}),lm=new THREE.MeshBasicMaterial({color:0xffc060});
 const hy=hfun(-22,-34);castle.position.y=hy-.3;
 add(castle,new THREE.BoxGeometry(18,5,2.4),wm,0,2.5,0);add(castle,new THREE.BoxGeometry(2.4,5,12),wm,-8.2,2.5,-5);
 for(const [x,z,h,r] of [[-9,1,9,1.9],[9,1,10,2],[-9,-11,8,1.7],[0,-3,15,2.6]]){add(castle,new THREE.CylinderGeometry(r,r*1.1,h,16),wm,x,h/2,z);add(castle,new THREE.ConeGeometry(r*1.25,r*1.9,16),rm,x,h+r*.9,z);
  for(let i=0;i<3;i++)add(castle,new THREE.BoxGeometry(.28,.5,.1),lm,x+(i-1)*.5,h*.6+i*.7,z+r*.98,false)}
 for(let i=0;i<8;i++)add(castle,new THREE.BoxGeometry(.9,.8,.9),wm,-7.5+i*2.1,5.4,0)}
const arena=new THREE.Group();scene.add(arena);
{const fl=add(arena,new THREE.CircleGeometry(9,64),M(0x5a5240,{roughness:.9}),0,.03,-1.5,false);fl.rotation.x=-Math.PI/2;
 const ring=add(arena,new THREE.TorusGeometry(8.8,.09,8,80),M(0xc89a3a,{emissive:0xa06a10,emissiveIntensity:.6}),0,.06,-1.5,false);ring.rotation.x=Math.PI/2;
 for(let i=0;i<10;i++){const a=i/10*6.283;const x=Math.cos(a)*9.4,z=Math.sin(a)*9.4-1.5;const h=3.5+rnd()*2.2;
  add(arena,new THREE.CylinderGeometry(.5,.6,h,12),M(0x8a8692,{roughness:.9}),x,h/2,z);add(arena,new THREE.BoxGeometry(1.3,.25,1.3),M(0x7a7682),x,h,z)}}
const shock=add(scene,new THREE.TorusGeometry(1,.07,8,64),new THREE.MeshBasicMaterial({color:0xffb060,transparent:true,opacity:.8,blending:THREE.AdditiveBlending,depthWrite:false}),0,.08,0,false);shock.rotation.x=Math.PI/2;
const trophy=new THREE.Group();scene.add(trophy);
{const gm=M(0xcfe8ff,{metalness:.35,roughness:.25,emissive:0x40b8d8,emissiveIntensity:.55});
 const pts=[[0,0],[.62,0],[.62,.1],[.2,.22],[.14,.7],[.42,.82],[.62,1.45],[.5,1.7],[.38,1.62],[.5,1.4],[.34,.9],[0,.9]].map(p=>new THREE.Vector2(p[0],p[1]));
 const cup=add(trophy,new THREE.LatheGeometry(pts,40),gm,0,.5,0);cup.material.side=THREE.DoubleSide;
 for(const s of [-1,1])add(trophy,new THREE.TorusGeometry(.35,.045,10,28,Math.PI*1.2),gm,s*.62,1.55,0).rotation.z=s>0?-Math.PI*.6:Math.PI*1.6;
 add(trophy,new THREE.CylinderGeometry(.9,1.05,.5,32),M(0x3a2a1a,{roughness:.5}),0,.25,0);
 add(trophy,new THREE.TorusGeometry(.93,.04,8,40),gm,0,.5,0).rotation.x=Math.PI/2;
 const tl=new THREE.PointLight(0x9af0ff,25,9,1.6);tl.position.set(0,2,1.6);trophy.add(tl)}
const runes=[];{const gl='ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊ'.split('');
 gl.forEach((ch,i)=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');x.font='900 84px "DejaVu Sans",serif';x.textAlign='center';x.textBaseline='middle';x.shadowColor='#30d0e0';x.shadowBlur=22;x.fillStyle='#d8fcff';x.fillText(ch,64,68);x.fillText(ch,64,68);
  const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(c),transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,fog:false}));sp.userData={o:i/gl.length,r:1.2+rnd()*1.4,sp:.5+rnd()*.4};scene.add(sp);runes.push(sp)})}
// ambient motes + sparks
const motes=[];for(let i=0;i<160;i++){const m=add(scene,sph(.04,8),new THREE.MeshBasicMaterial({color:i%3?0x9af0ff:0xb08aff,fog:false}),0,0,0,false);m.userData={x:(rnd()-.5)*30,y:rnd()*10,z:-26+rnd()*40,s:.15+rnd()*.35,w:rnd()*6};motes.push(m)}
const sparks=[];for(let i=0;i<40;i++){const m=add(scene,sph(.045,8),new THREE.MeshBasicMaterial({color:0x9af0ff,fog:false}),0,0,0,false);const a=rnd()*6.283,b=rnd()*2-.4;m.userData={vx:Math.cos(a)*(1+rnd()*2.5),vy:1+rnd()*3.2+b,vz:Math.sin(a)*(1+rnd()*2.5)};sparks.push(m)}
const tension=[];for(let i=0;i<30;i++){const m=add(scene,sph(.05,8),new THREE.MeshBasicMaterial({color:i%2?0xff5a2a:0xffd070,fog:false}),0,0,0,false);m.userData={k:i%3,o:rnd()};tension.push(m)}
const starsF=[];{const sg=new THREE.ExtrudeGeometry((()=>{const s=new THREE.Shape();for(let i=0;i<10;i++){const r=i%2?.06:.14,a=i/10*6.283-1.5708;i?s.lineTo(Math.cos(a)*r,Math.sin(a)*r):s.moveTo(Math.cos(a)*r,Math.sin(a)*r)}return s})(),{depth:.03,bevelEnabled:false});
 for(let i=0;i<36;i++){const m=add(scene,sg,new THREE.MeshBasicMaterial({color:[0xffd84a,0xffe9b0,0xffb050][i%3],fog:false}),0,0,0,false);m.userData={x:(rnd()-.5)*5,o:rnd()*6,sp:.5+rnd()*.7,z:-1+rnd()*2.5};starsF.push(m)}}
function showSparks(c,t0,t,n=24,spd=1){const dt=(t-t0)*spd;sparks.forEach((m,i)=>{const on=i<n&&dt>0&&dt<.7;m.visible=on;if(on){const q=m.userData;m.position.set(c.x+q.vx*dt,c.y+q.vy*dt-5*dt*dt,c.z+q.vz*dt);m.scale.setScalar(1-dt/.7)}})}
function shake(a,t){cam.position.x+=Math.sin(t*83)*a;cam.position.y+=Math.cos(t*71)*a;cam.lookAt(FT)}
const seg=(x,a,b)=>ease(clamp((x-a)/(b-a)));
function eyesShut(c,k){c.userData.eyes.forEach(e=>e.scale.y=Math.max(.07,1-k))}
function hold(c,{x=-.5,z=.35}={}){c.userData.arms[1].rotation.set(x,0,z)}

// ---------- scenes ----------
const dimEl=document.getElementById('dim'),flashEl=document.getElementById('flash');
window.T=[0,4.0,8.3,13.8,21.4,28.8,36.3,40.7,44.8];window.SP=[.55,.5,.5,.41,.5,.63,.5,.5];
window.renderAt=function(t){window._t=t;
 const T=window.T;let s=0;while(s<7&&t>=T[s+1])s++;const lt=t-T[s],d=T[s+1]-T[s],u=lt/d,sp=window.SP[s];
 let flash=0,dim=0;
 for(const c of allChars){c.visible=false;c.rotation.set(0,0,0);c.position.set(0,0,0);c.userData.body.position.set(0,0,0)}
 tarn.scale.setScalar(1);melina.scale.setScalar(1);
 ringG.visible=false;grace.visible=false;castle.visible=false;arena.visible=false;trophy.visible=false;shock.visible=false;
 runes.forEach(r=>r.visible=false);shards.forEach(m=>m.visible=false);sparks.forEach(m=>m.visible=false);tension.forEach(m=>m.visible=false);starsF.forEach(m=>m.visible=false);
 graceLight.intensity=0;bossLight.intensity=0;bloom.strength=.5;
 mood(s===2||s===4||s===5?'night':'gold');
 motes.forEach(m=>{const q=m.userData;m.position.set(q.x+Math.sin(t*.6+q.w)*.8,(q.y+t*q.s)%10,q.z);});
 treeLight.intensity=150*(1+.06*Math.sin(t*2));
 tglow.material.opacity=.2+.04*Math.sin(t*1.7);
 let capHTML='',pill='',big='';

 if(s===0){ // ---- ring shatters ----
  ringG.visible=true;const k=lt-3.3;
  const wob=lt<3.3?Math.sin(lt*50)*.04*seg(lt,2.6,3.3):0;
  ringG.rotation.z=lt*.12;
  segs.forEach(g=>{const q=g.userData;if(k<0){g.position.copy(q.dir).multiplyScalar(6+wob);g.rotation.set(0,0,0);g.scale.setScalar(1)}
   else{const kk=k;g.position.copy(q.dir).multiplyScalar(6+9*kk+3*kk*kk);g.position.y-=2.2*kk*kk;g.position.z=q.vz*kk;g.rotation.set(q.sx*kk,q.spin*kk*.4,q.spin*kk);g.scale.setScalar(clamp(1-(kk-2)/1.4))}});
  innerRing.visible=k<0;innerRing.rotation.z=-lt*.3;
  flash=k>0?Math.max(0,.9*(1-k/.45)):0;bloom.strength=.5+(k>0?Math.max(0,1.4*(1-k/1.2)):seg(lt,2,3.3)*.5);
  camPath(V(0,3.0,30),V(0,5.4,13),V(0,11,-40),V(0,15,-30),clamp(lt/4.8));if(k>-.7&&k<.5)shake(.12*(k<0?(k+.7)/.7:1-k/.5),t);
  pill='프롤로그';capHTML=lt<3.3?'세계를 지탱하던 <b>엘든 링</b>이':'<b>산산조각</b> 났습니다';
 } else if(s===1){ // ---- demigods ----
  const xs=[-3.9,-1.3,1.3,3.9];
  demis.forEach((c,i)=>{c.visible=true;const q=Math.abs(xs[i])*.18;c.position.set(xs[i],0,-3.2);c.rotation.y=-xs[i]*.07;pose(c,t+i*.6,{smirk:.8,glow:.5});c.userData.arms[1].rotation.set(0,0,2.5+Math.sin(t*2+i)*.1);c.userData.arms[0].rotation.set(.2,0,-.3);
   const m=shards[i];m.visible=true;m.position.set(xs[i]+.62,3.45+Math.sin(t*2+i)*.1,c.position.z);m.rotation.y=t*2+i;});
  tension.forEach((m,i)=>{m.visible=true;const a=demis[m.userData.k].position,b=demis[m.userData.k+1].position;const f=(t*.55+m.userData.o)%1;m.position.set(lerp(a.x,b.x,f),1.7+Math.sin(f*Math.PI)*.6,lerp(a.z,b.z,f));});
  camPath(V(-3.9,1.9,5.6),V(3.9,2.1,5.2),V(-3.5,2.0,-3),V(3.5,2.1,-3),u);
  graceLight.position.set(0,3,-2);graceLight.intensity=16;
  pill='반신들의 전쟁';capHTML=u<sp?'부서진 <b>파편</b>을 하나씩 쥐고':'끝없는 <b>전쟁</b>이 시작됐죠';
 } else if(s===2){ // ---- Tarnished awakens ----
  grace.visible=true;grace.position.set(0,0,-1.5);graceLight.position.set(0,2.2,1.4);graceLight.intensity=13;
  tarn.visible=true;const k1=seg(lt,1.5,4.2);tarn.rotation.x=lerp(-Math.PI/2,0,k1);tarn.position.set(0,.52*(1-k1),lerp(-.6,.3,k1));tarn.userData.body.position.y=0;
  pose(tarn,t,{});eyesShut(tarn,1-seg(lt,1.8,2.8));tarn.userData.arms[0].rotation.set(0,0,-.25);tarn.userData.arms[1].rotation.set(-.4,0,.3);
  const mk1=seg(lt,4.6,5.2);melina.visible=mk1>0;melina.scale.setScalar(Math.max(.01,mk1));melina.position.set(1.9,0,.5);melina.rotation.y=-.6;pose(melina,t,{wave:seg(lt,5.2,5.8),happy:.4});
  if(lt<4.4)camPath(V(3.6,4.6,4.6),V(2.6,2.6,4.8),V(0,.3,-.2),V(0,.8,-.2),clamp(lt/4.4));else camPath(V(2.6,2.6,4.8),V(.6,1.4,5.6),V(0,.8,-.2),V(.4,1.5,0),seg(lt,4.4,d));
  flash=Math.max(0,.7*(1-lt/.5));bloom.strength=.7;
  pill='빛바랜 자 · 주인공';capHTML=lt<4.4?'죽음에서 돌아온 <b>빛바랜 자</b>':'빛의 <b>인도</b>를 따라';
 } else if(s===3){ // ---- open world ----
  castle.visible=true;tarn.visible=true;
  const z=lerp(5,-8,u);tarn.position.set(0,0,z);tarn.rotation.y=Math.PI;pose(tarn,t,{walk:1});hold(tarn,{x:-.2,z:.3});
  if(u<.5)camPath(V(3.4,3.0,z+11.5),V(2.6,2.7,z+9.5),V(-1,1.4,z-8),V(-2,1.8,z-6),u/.5);
  else{const k=(u-.5)/.5;look(V(lerp(9.5,8,k),lerp(1.8,2.6,k),z+lerp(1,2.6,k)),V(0,1.5,z-.6))}
  pill='열린 세계';capHTML=u<sp?'목표는 단 하나, <b>엘든 로드</b>':'어디로 갈지는 <b>당신의 선택</b>';
 } else if(s===4){ // ---- boss ----
  arena.visible=true;tarn.visible=true;boss.visible=true;bossLight.position.set(0,2.5,-1.2);
  boss.position.set(0,0,-3.4);boss.rotation.y=0;tarn.position.set(0,0,1.6);tarn.rotation.y=Math.PI;
  const slam=seg(lt,1.2,1.65),swing=seg(lt,3.6,4.0),sw=seg(lt,2.2,2.5);
  pose(boss,t,{glow:.45,smirk:.6});pose(tarn,t,{});
  boss.userData.arms[1].rotation.set(lerp(-3.0,-.2,slam)*(lt<4.2?1:0)+(lt<4.2?0:0),0,.3);boss.userData.arms[0].rotation.set(-.5,0,-.4);
  tarn.userData.arms[1].rotation.set(-.6,0,.3);
  let flashR=0;
  if(lt<4.9){bossLight.intensity=9;
   // roll away at slam, strike, then get hit
   const roll=seg(lt,1.0,1.7);tarn.position.x=lerp(0,-1.8,roll);tarn.rotation.x=roll>0&&roll<1?-roll*6.28:0;tarn.position.y=Math.sin(roll*Math.PI)*.2;
   const st=seg(lt,2.2,2.5),back=seg(lt,2.7,3.1);tarn.position.z=1.6-1.5*st+1.5*back*.8;tarn.userData.arms[1].rotation.set(lerp(-3.0,-.4,st),0,.3);
   if(lt>2.3&&lt<2.7){boss.position.z=-3.4+.15*Math.sin((lt-2.3)/.4*Math.PI)}
   showSparks(V(-1.4,1.7,-1.2),2.45,t,22);
   if(lt>3.6){const hit=seg(lt,3.9,4.15);tarn.position.set(lerp(-1.4,.4,hit),0,lerp(.8,2.8,hit));tarn.rotation.x=-hit*1.35;tarn.position.y=hit*.35*(1-hit)+hit*.1;flashR=hit<1?.6*Math.sin(hit*Math.PI):0;boss.userData.arms[1].rotation.set(lerp(-3,0,swing)*(1-swing)-1.2*swing,0,lerp(.3,1.8,swing))}
   if(lt>4.1)tarn.rotation.x=-1.35-.2*seg(lt,4.1,4.7);}
  if(lt>=4.9&&lt<6.7){tarn.position.set(.6,0,2.8);tarn.rotation.x=-1.55;tarn.position.y=.3;}
  if(lt>=6.7){ // revive at grace, finish the boss
   const rv=seg(lt,6.7,7.3);tarn.position.set(0,.5*(1-rv),lerp(3.4,2.0,rv));tarn.rotation.x=lerp(-1.55,0,rv);
   grace.visible=lt<7.4;grace.position.set(0,0,2.2);graceLight.position.set(0,2.2,4.2);graceLight.intensity=lt<7.4?28:0;
   const a1=seg(lt,7.6,7.9),a2=seg(lt,8.3,8.6),a3=seg(lt,9.0,9.35);const comb=Math.max(a1*(1-a2),a2*(1-a3),a3);
   tarn.position.z=lerp(1.8,-1.0,seg(lt,7.4,9.3));tarn.position.x=Math.sin(lt*3)*.5*(lt<9.3?1:0);
   tarn.userData.arms[1].rotation.set(lerp(-3.0,-.3,a1<1?a1:(a2<1?a2:a3)),0,.3);
   [7.8,8.5,9.2].forEach(h=>{if(t-T[s]>h&&t-T[s]<h+.25)flashR=.5*(1-(t-T[s]-h)/.25)});
   showSparks(V(0,1.8,-2.6),T[s]+9.2,t,30,1.2);
   const fall=seg(lt,9.3,9.9);boss.rotation.x=.55*fall;boss.position.y=-.7*fall;boss.position.z=-3.4+.4*fall;bossLight.intensity=9*(1-fall);
   boss.userData.arms[1].rotation.set(-.2,0,1.2);flash=fall>0&&fall<.3?.6*(1-fall/.3):0;if(fall>0)starsF.forEach(m=>{m.visible=true;const q=m.userData;const p=((t-T[s]-9.3)*q.sp*.5+q.o)%1;m.position.set(q.x,5-p*5,-2+q.z);m.rotation.set(t,t*1.3,0)});
  }
  shock.visible=lt>1.55&&lt<2.6;if(shock.visible){const k=(lt-1.55)/1.0;shock.position.set(0,.08,-2.2);shock.scale.setScalar(.5+k*9);shock.material.opacity=.8*(1-k)}
  tarn.visible=true;
  dim=lt>4.6&&lt<6.5?Math.min(.82,seg(lt,4.6,5.2)*.82)*(1-seg(lt,6.1,6.5)):0;
  if(flashR)flash=Math.max(flash,flashR*.5);
  const camK=seg(lt,0,10);look(V(lerp(8.2,7,camK),lerp(2.0,2.7,camK),lerp(8.6,9.4,camK)),V(0,lerp(2.0,2.3,camK),-1.2));
  if(lt>1.5&&lt<1.9)shake(.1,t);if(lt>9.3&&lt<9.7)shake(.09,t);
  pill='보스전';
  if(lt<4.6)capHTML='거대한 보스 앞에서 <b>수십 번</b> 쓰러지고';
  else if(lt<6.7){big=`<div style="margin-top:130px;color:#c0262d;font-size:84px;letter-spacing:6px;opacity:${seg(lt,4.9,5.5)*(1-seg(lt,6.1,6.6))};text-shadow:0 0 30px rgba(200,20,30,.8)">죽었습니다</div>`;}
  else if(lt<8.6)capHTML='그때마다 <b>배우고</b>';
  else capHTML=lt<9.4?'끝내 <b>쓰러뜨리는</b>':'<b>짜릿함!</b>';
 } else if(s===5){ // ---- lore ----
  grace.visible=true;grace.position.set(0,0,-1.8);graceLight.position.set(0,2.2,1.6);graceLight.intensity=16;
  tarn.visible=melina.visible=true;tarn.position.set(-.85,0,.2);tarn.rotation.y=.8;melina.position.set(.85,0,0);melina.rotation.y=-.8;
  pose(tarn,t,{happy:.2});pose(melina,t,{happy:.5});melina.userData.arms[1].rotation.set(-.5,0,.9+Math.sin(t*2)*.12);hold(tarn,{x:-.2,z:.3});
  runes.forEach(r=>{r.visible=true;const q=r.userData;const p=((t*.12*q.sp+q.o))%1;const a=t*q.sp+q.o*6.283;r.position.set(Math.cos(a)*q.r,.4+p*4.6,Math.sin(a)*q.r);r.scale.setScalar(.5+Math.sin(p*Math.PI)*.35);r.material.opacity=Math.sin(p*Math.PI)});
  camPath(V(-.5,1.5,5.8),V(.7,1.65,3.9),V(0,1.7,0),V(.2,1.7,0),u);
  pill='세계관';
  big=`<div class="card" style="margin-top:-20px;opacity:${seg(lt,.8,1.4)}"><small>세계관 신화 집필</small>조지 R. R. 마틴<small style="margin:8px 0 0;font-size:24px">『왕좌의 게임』 원작자</small></div>`;
  capHTML=u<.62?'':'사소한 설명 하나에도 <b>이야기</b>가 숨어 있어요';
 } else if(s===6){ // ---- achievements ----
  trophy.visible=true;trophy.position.set(0,0,-.6);trophy.rotation.y=t*.9;trophy.scale.setScalar(1.05);
  tarn.visible=melina.visible=true;tarn.position.set(-1.5,0,.3);tarn.rotation.y=.4;melina.position.set(1.5,0,.3);melina.rotation.y=-.4;
  pose(tarn,t,{cheer:seg(lt,.2,.8),happy:1});pose(melina,t,{clap:1,happy:1});hold(tarn,{x:0,z:2.6});
  starsF.forEach(m=>{m.visible=true;const q=m.userData;const p=((t*.3*q.sp+q.o))%1;m.position.set(q.x,5.5-p*5.5,q.z);m.rotation.set(t*.9+q.o,t*1.2,0)});
  look(V(0,2.0,6.8),V(0,1.75,-.2));bloom.strength=.55;
  const pop=x=>`transform:scale(${(1+.2*Math.max(0,Math.sin(clamp(x)*Math.PI)))*ease(clamp(x*3))})`;
  big=`<div class="card" style="${pop((lt-.1)/.8)};margin-top:-30px"><small>2022</small>올해의 게임</div><br><div class="card" style="margin-top:12px;${pop((lt-1.3)/.8)}"><small>전 세계 판매</small><b>2천만 장</b> 이상</div>`;
  pill='';
 } else { // ---- title ----
  tarn.visible=true;const z=lerp(3.6,.2,u);tarn.position.set(0,0,z);tarn.rotation.y=Math.PI;pose(tarn,t,{walk:.55});hold(tarn,{x:-.2,z:.3});
  const k=ease(u);camPath(V(.8,1.5,z+6.2),V(0,6.5,z+11),V(0,2.6,-20),V(0,11,-50),k);
  bloom.strength=.55+.5*seg(lt,.2,d);
  const tOp=seg(lt,1.2,2.0);
  big=`<div style="opacity:${tOp};transform:translateY(${(1-tOp)*30}px);margin-top:-40px"><small style="color:#ffe2a8">세계수 아래</small><span style="font-size:92px;text-shadow:0 0 30px rgba(255,170,50,.95)">엘든 링</span></div>`;
  capHTML='당신의 <b>전설</b>을 시작하세요';
 }
 ui(pill,capHTML,big,1);
 dimEl.style.opacity=dim;flashEl.style.opacity=flash;
 bloom.strength*=.55;
 bokeh.uniforms.focus.value=cam.position.distanceTo(FT);
 composer.render();
};
