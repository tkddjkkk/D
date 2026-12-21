
// ================= Underground-kingdom explorer reel (original art) =================
cam.far=400;cam.updateProjectionMatrix();
const hemi=new THREE.HemisphereLight(0x6a8cff,0x1a1030,.55);scene.add(hemi);
const key=new THREE.DirectionalLight(0x9ab8ff,.9);key.position.set(-6,10,8);key.castShadow=true;key.shadow.mapSize.set(2048,2048);
Object.assign(key.shadow.camera,{left:-12,right:12,top:12,bottom:-12,near:1,far:50});key.shadow.bias=-.0005;scene.add(key,key.target);
const rimC=new THREE.PointLight(0x30e0d0,40,16,1.6);rimC.position.set(4,3,-4);scene.add(rimC);
const rimV=new THREE.PointLight(0xa060ff,34,16,1.6);rimV.position.set(-5,3,-3);scene.add(rimV);
scene.fog=new THREE.Fog(0x0a1230,12,60);
// dome
function makeDome(){const c=document.createElement('canvas');c.width=1024;c.height=512;const x=c.getContext('2d');const g=x.createLinearGradient(0,0,0,512);
 [[0,'#02040c'],[.4,'#071030'],[.5,'#143a5a'],[.56,'#0a2030'],[1,'#02060a']].forEach(([p,col])=>g.addColorStop(p,col));x.fillStyle=g;x.fillRect(0,0,1024,512);
 let s=5;const r=()=>{s=(s*16807)%2147483647;return (s-1)/2147483646};for(let i=0;i<260;i++){x.globalAlpha=.3+r()*.7;x.fillStyle=r()>.5?'#7af0ff':'#b890ff';x.beginPath();x.arc(r()*1024,r()*200,.6+r()*1.4,0,7);x.fill()}
 return new THREE.CanvasTexture(c)}
const dome=new THREE.Mesh(new THREE.SphereGeometry(300,32,24),new THREE.MeshBasicMaterial({map:makeDome(),side:THREE.BackSide,fog:false,depthWrite:false}));scene.add(dome);
// terrain
const hf=(x,z)=>{const r=Math.hypot(x,z);const k=THREE.MathUtils.smoothstep(r,10,30);return k*(Math.sin(x*.15)*Math.cos(z*.12)*1.8+Math.sin(x*.06+z*.08)*2.4)};
const cavern=new THREE.Group();scene.add(cavern);
{const tg=new THREE.PlaneGeometry(240,240,200,200);tg.rotateX(-Math.PI/2);const p=tg.attributes.position,col=new Float32Array(p.count*3),c=new THREE.Color();
 for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),y=hf(x,z);p.setY(i,y);c.setHSL(.55+.04*Math.sin(x*.1),.3,.16+.03*Math.sin(z*.2+x*.1)+.02*y);col[i*3]=c.r;col[i*3+1]=c.g;col[i*3+2]=c.b}
 tg.setAttribute('color',new THREE.BufferAttribute(col,3));tg.computeVertexNormals();const gr=new THREE.Mesh(tg,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.95}));gr.receiveShadow=true;cavern.add(gr)}
// glow mushrooms
{const N=520;const stalk=new THREE.InstancedMesh(new THREE.CylinderGeometry(.03,.05,.5,6),new THREE.MeshStandardMaterial({color:0x8aa0b8,roughness:.8}),N);
 const capG=new THREE.SphereGeometry(.2,12,8,0,Math.PI*2,0,Math.PI/2);capG.translate(0,.5,0);const cap=new THREE.InstancedMesh(capG,new THREE.MeshBasicMaterial({color:0xffffff,fog:false}),N);
 const d=new THREE.Object3D(),cols=[0x30e8d8,0xa070ff,0x60b8ff,0xff70c8];
 for(let i=0;i<N;i++){const a=rnd()*6.283,r=3+Math.sqrt(rnd())*34;const x=Math.cos(a)*r,z=Math.sin(a)*r-6;const sc=.6+rnd()*1.5;d.position.set(x,hf(x,z),z);d.rotation.set(0,0,0);d.scale.setScalar(sc);d.updateMatrix();stalk.setMatrixAt(i,d.matrix);cap.setMatrixAt(i,d.matrix);cap.setColorAt(i,new THREE.Color(cols[i%4]).multiplyScalar(1.1))}
 cap.instanceColor.needsUpdate=true;cavern.add(stalk,cap)}
// stalactites
{const N=160;const g=new THREE.ConeGeometry(1,1,7);g.rotateX(Math.PI);g.translate(0,-.5,0);const m=new THREE.InstancedMesh(g,new THREE.MeshStandardMaterial({color:0x1a2438,roughness:.9}),N);const d=new THREE.Object3D();
 for(let i=0;i<N;i++){const a=rnd()*6.283,r=6+Math.sqrt(rnd())*46;const h=3+rnd()*9;d.position.set(Math.cos(a)*r,17+rnd()*3,Math.sin(a)*r-8);d.rotation.set(0,rnd()*3,0);d.scale.set(.7+rnd()*1.4,h,.7+rnd()*1.4);d.updateMatrix();m.setMatrixAt(i,d.matrix)}cavern.add(m)}
// ruins along the path
const stoneM=M(0x3a4a62,{roughness:.9});
for(let i=0;i<10;i++){const z=6-i*3.6,x=(i%2?1:-1)*(3.6+rnd()*1.6);const y=hf(x,z);
 const g=new THREE.Group();g.position.set(x,y,z);g.rotation.y=(i%2?-1:1)*.4;cavern.add(g);
 for(const s of [-1,1]){add(g,new THREE.CylinderGeometry(.42,.5,3.2+rnd(),12),stoneM,s*1.9,1.7,0)}
 add(g,new THREE.TorusGeometry(1.9,.38,10,28,Math.PI),stoneM,0,3.2,0);
 if(i%3==0)add(g,new THREE.ConeGeometry(.9,7,6),M(0x2a3650,{roughness:.9}),0,3.6,-2.2)}
// hanging lanterns
const lanterns=[];for(let i=0;i<6;i++){const x=(i%2?1:-1)*(2.6+rnd()),z=4-i*4.4;const g=new THREE.Group();g.position.set(x,4.2,z);cavern.add(g);
 add(g,new THREE.CylinderGeometry(.012,.012,3,6),M(0x222233),0,1.5,0,false);add(g,sph(.16,16),new THREE.MeshBasicMaterial({color:0xffc070,fog:false}),0,0,0,false);
 if(i<3){const l=new THREE.PointLight(0xffa850,14,9,1.7);l.position.set(x,4.1,z);scene.add(l)}}
// spores & orbs
const spores=[];for(let i=0;i<170;i++){const m=add(scene,sph(.04,8),new THREE.MeshBasicMaterial({color:i%3?0xb890ff:0x7af0ff,fog:false}),0,0,0,false);m.userData={x:(rnd()-.5)*26,y:rnd()*9,z:-24+rnd()*36,s:.1+rnd()*.3,w:rnd()*6};spores.push(m)}
const starsF=[];{const sg=new THREE.ExtrudeGeometry((()=>{const s=new THREE.Shape();for(let i=0;i<10;i++){const r=i%2?.06:.14,a=i/10*6.283-1.5708;i?s.lineTo(Math.cos(a)*r,Math.sin(a)*r):s.moveTo(Math.cos(a)*r,Math.sin(a)*r)}return s})(),{depth:.03,bevelEnabled:false});
 for(let i=0;i<32;i++){const m=add(scene,sg,new THREE.MeshBasicMaterial({color:[0x7af0ff,0xffffff,0xb890ff][i%3],fog:false}),0,0,0,false);m.userData={x:(rnd()-.5)*5,o:rnd()*6,sp:.5+rnd()*.7,z:-1+rnd()*2.5};starsF.push(m)}}
const sparks=[];for(let i=0;i<36;i++){const m=add(scene,sph(.045,8),new THREE.MeshBasicMaterial({color:0xffe0a0,fog:false}),0,0,0,false);const a=rnd()*6.283;m.userData={vx:Math.cos(a)*(1+rnd()*2.5),vy:1+rnd()*3,vz:Math.sin(a)*(1+rnd()*2.5)};sparks.push(m)}
function showSparks(c,t0,t,n=24,spd=1){const dt=(t-t0)*spd;sparks.forEach((m,i)=>{const on=i<n&&dt>0&&dt<.7;m.visible=on;if(on){const q=m.userData;m.position.set(c.x+q.vx*dt,c.y+q.vy*dt-5*dt*dt,c.z+q.vz*dt);m.scale.setScalar(1-dt/.7)}})}
function shake(a,t){cam.position.x+=Math.sin(t*83)*a;cam.position.y+=Math.cos(t*71)*a;cam.lookAt(FT)}
const seg=(x,a,b)=>ease(clamp((x-a)/(b-a)));
// shaft (scene 4)
const shaft=new THREE.Group();scene.add(shaft);
for(let i=0;i<40;i++){const y=-i*2.4;add(shaft,new THREE.TorusGeometry(4.2+Math.sin(i)*.3,.28,8,28),stoneM,0,y,0,false).rotation.x=Math.PI/2;
 for(let k=0;k<3;k++){const a=rnd()*6.283;const c=[0x30e8d8,0xa070ff,0x60b8ff][k];add(shaft,sph(.16,10),new THREE.MeshBasicMaterial({color:c}),Math.cos(a)*4.0,y+.4,Math.sin(a)*4.0,false)}}
// studio (scene 1)
const studio=new THREE.Group();scene.add(studio);
{add(studio,new THREE.BoxGeometry(14,.2,12),M(0x3a2a22,{roughness:.7}),0,-.1,0,false);add(studio,new THREE.BoxGeometry(14,7,.2),M(0x24304a,{roughness:.9}),0,3.5,-3.4,false);
 add(studio,new THREE.BoxGeometry(5.6,.14,1.5),M(0x6a4a30,{roughness:.5}),0,1.0,-.6);for(const x of [-2.6,2.6])add(studio,new THREE.BoxGeometry(.14,1,1.3),M(0x4a3222),x,.5,-.6);
 [-1.9,0,1.9].forEach((x,i)=>{add(studio,new THREE.BoxGeometry(1.3,.85,.08),M(0x10141c),x,3.2,-2.6);add(studio,new THREE.BoxGeometry(1.14,.7,.02),new THREE.MeshBasicMaterial({color:[0x30e8d8,0xa070ff,0x60b8ff][i]}),x,3.2,-2.55,false)});
 for(const x of [-2.4,2.4]){add(studio,new THREE.CylinderGeometry(.18,.12,.6,10),M(0xffc070,{emissive:0xff9a30,emissiveIntensity:.8}),x,1.4,-.2);const l=new THREE.PointLight(0xffa850,10,8,1.6);l.position.set(x,2,.2);studio.add(l)}
 for(let i=0;i<6;i++)add(studio,new THREE.BoxGeometry(1.2,.9,.04),new THREE.MeshBasicMaterial({color:[0x30e8d8,0xa070ff,0xffc070][i%3]}),-5.5+i*2.2,4.2+(i%2)*.8,-3.25,false)}
// ---------- characters ----------
function mk(o){return chibi(Object.assign({eyeDark:0x0a0a12,iris:0x1a1a2a},o))}
function cape(c,col){add(c.userData.body,new THREE.CylinderGeometry(.42,.66,1.0,28,1,true,Math.PI*.55,Math.PI*.9),M(col,{side:THREE.DoubleSide,roughness:.9}),0,.6,-.08)}
function antennae(c,col){const h=c.userData.head;for(const s of [-1,1]){const cv=new THREE.CatmullRomCurve3([V3(s*.16,.58,.1),V3(s*.3,.9,.12),V3(s*.5,1.08,.06)]);add(h,new THREE.TubeGeometry(cv,16,.022,6),M(col));add(h,sph(.055,12),new THREE.MeshBasicMaterial({color:0x7af0ff}),s*.5,1.08,.06,false)}}
function scarf(c,col){const b=c.userData.body;add(b,new THREE.TorusGeometry(.2,.07,10,28),M(col),0,.98,0).rotation.x=Math.PI/2;const t=add(b,new THREE.BoxGeometry(.13,.5,.04),M(col),.15,.78,-.22);t.rotation.z=.12}
function lantern(c){const a=c.userData.arms[0];const g=new THREE.Group();a.add(g);add(g,new THREE.CylinderGeometry(.008,.008,.2,5),M(0x222233),0,-.46,0,false);add(g,sph(.1,16),new THREE.MeshBasicMaterial({color:0xffc070,fog:false}),0,-.6,0,false);
 const l=new THREE.PointLight(0xffa850,9,9,1.6);l.position.set(0,-.6,.1);g.add(l);return l}
function spear(c,len){const arm=c.userData.arms[1];const g=new THREE.Group();arm.add(g);add(g,new THREE.CylinderGeometry(.018,.018,len,6),M(0x6a4a30),0,-.4-len/2+.25,0);add(g,new THREE.ConeGeometry(.05,.22,8),M(0xdfe6f5,{emissive:0x405a70,emissiveIntensity:.3}),0,-.4-len+.1,0).rotation.x=Math.PI;return g}
const hero=mk({outfit:0x2a3a58,sleeve:0x2a3a58,pants:0x1c2438,shoes:0x10141c,hairColor:0xe6dcc6,hairSheen:0xffffff,bangN:7,sideLen:.12,backLen:.2});
antennae(hero,0xe6dcc6);scarf(hero,0x1fb8b0);cape(hero,0x143a58);const heroLamp=lantern(hero);const heroSpear=spear(hero,.9);
const bossC=mk({outfit:0x2a2438,sleeve:0x2a2438,pants:0x1a1626,shoes:0x0a0810,hairColor:0x3a3450,hairSheen:0xa090ff,iris:0xff5aa0,eyeDark:0x1a0814,horns:true,fang:true,bangN:8,sideLen:.2,backLen:.3});
{const b=bossC.userData.body;const shell=add(b,sph(.5,32),PM(0x3a3454,{roughness:.35,clearcoat:.7}),0,.75,-.28);shell.scale.set(1,1.15,.55);cape(bossC,0x201a30);
 const sw=bossC.userData.arms[1];add(sw,new THREE.BoxGeometry(.12,1.1,.03),M(0x4a4a60,{emissive:0xa060ff,emissiveIntensity:.8}),0,-.95,0)}
bossC.scale.setScalar(2.4);
const devCols=[[0xe8b86a,0x2a4a6a],[0xa0d8ff,0x6a2a4a],[0xffd0e0,0x2a5a4a]];
const devs=devCols.map(([h,o],i)=>mk({outfit:o,sleeve:o,pants:0x252a38,shoes:0x1a1a22,hairColor:h,hairSheen:0xffffff,iris:[0x4a8a6a,0x4a6aaa,0x8a4a6a][i],glasses:i===1,bangN:9,sideLen:.4,backLen:.4}));
scene.add(hero,bossC,...devs);
const allChars=[hero,bossC,...devs];
const chest=new THREE.Group();scene.add(chest);
{add(chest,new THREE.BoxGeometry(1.2,.7,.8),M(0x6a4228,{roughness:.6}),0,.35,0);const lid=add(chest,new THREE.BoxGeometry(1.2,.12,.82),M(0x7a4e30),0,.76,-.3);lid.rotation.x=-1.1;lid.position.set(0,.7,-.4);
 add(chest,new THREE.BoxGeometry(1.1,.04,.7),new THREE.MeshBasicMaterial({color:0xfff0b0}),0,.72,0,false);const l=new THREE.PointLight(0xffd080,18,8,1.6);l.position.set(0,1.4,.5);chest.add(l)}
const threads=new THREE.Group();scene.add(threads);const thr=[];
for(let i=0;i<16;i++){const m=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V3(0,0,0),V3(.3,-2,0),V3(-.2,-4,0),V3(.1,-6,0),V3(0,-8,0)]),30,.014,5),new THREE.MeshBasicMaterial({color:i%2?0xd8c8ff:0x9af8ff,transparent:true,opacity:.75,fog:false}));m.position.set(-4+i*.5,10,-3-(i%3));threads.add(m);thr.push(m)}
const dimEl=document.getElementById('dim'),flashEl=document.getElementById('flash');
function hold(c,{x=-.5,z=.35}={}){c.userData.arms[1].rotation.set(x,0,z)}
// ---------- scenes ----------
window.T=[0,6,15,26,36,46,54,60];window.SP=[.5,.5,.5,.5,.5,.5,.5];
window.renderAt=function(t){window._t=t;
 const T=window.T;let s=0;while(s<6&&t>=T[s+1])s++;const lt=t-T[s],d=T[s+1]-T[s],u=lt/d,sp=window.SP[s];
 let flash=0,dim=0,capHTML='',pill='',big='';
 for(const c of allChars){c.visible=false;c.rotation.set(0,0,0);c.position.set(0,0,0);c.userData.body.position.set(0,0,0)}
 cavern.visible=s!==0;studio.visible=s===0;shaft.visible=s===3;chest.visible=false;threads.visible=false;starsF.forEach(m=>m.visible=false);sparks.forEach(m=>m.visible=false);
 heroLamp.intensity=9;bloom.strength=.45;rimC.intensity=40;
 spores.forEach(m=>{const q=m.userData;m.position.set(q.x+Math.sin(t*.5+q.w)*.8,(q.y+t*q.s)%10,q.z);m.visible=s!==0});
 dome.position.set(0,0,0);
 if(s===0){ // studio, three makers
  scene.fog.color.set(0x0c1428);devs.forEach((c,i)=>{c.visible=true;c.position.set(-1.9+i*1.9,0,0);pose(c,t+i,{happy:.5});c.userData.arms[0].rotation.set(-1.0,0,-.2);c.userData.arms[1].rotation.set(-1.0,0,.2)});
  const w=seg(lt,.4,1.2);devs.forEach((c,i)=>c.scale.setScalar(Math.max(.01,seg(lt,.2+i*.35,.8+i*.35))));
  camPath(V(0,2.6,12),V(0,2.2,9.5),V(0,1.2,-1),V(0,1.2,-1),u);
  pill='인디 스튜디오 · 단 세 명';capHTML=u<sp?'단 <b>세 명</b>이 만든 인디 게임':'전 세계를 사로잡았습니다';
 } else if(s===1){ // overlook + stats
  scene.fog.color.set(0x0a1230);hero.visible=true;hero.position.set(-1.1,hf(0,2),2);hero.rotation.y=.3;pose(hero,t,{});hold(hero,{x:-.2,z:.3});
  camPath(V(1.5,2.4,12),V(-1.2,3.0,13),V(-.4,1.4,2),V(0,2.2,-3),u);
  const pop=x=>`transform:scale(${(1+.2*Math.max(0,Math.sin(clamp(x)*Math.PI)))*ease(clamp(x*3))})`;
  if(lt<3)big=`<div class="card" style="${pop(lt/.8)};margin-top:-10px"><small>출시</small>2017년</div>`;
  else if(lt<6)big=`<div class="card" style="${pop((lt-3)/.8)};margin-top:-10px"><small>시작은</small>크라우드펀딩</div>`;
  else{big=`<div class="card" style="${pop((lt-6)/.8)};margin-top:-10px"><small>전 세계 판매</small><b>1,500만 장</b> 이상</div>`;starsF.forEach(m=>{m.visible=true;const q=m.userData;const p=((t*.3*q.sp+q.o))%1;m.position.set(q.x,6-p*6,q.z);m.rotation.set(t,t*1.2,0)})}
  pill='인디의 신화';
 } else if(s===2){ // ruined kingdom fly-through
  const z=lerp(7,-16,u);look(V(Math.sin(t*.5)*.8,lerp(2.4,3.2,u),z),V(Math.sin(t*.5)*.6,2.6,z-6));
  bloom.strength=.5;
  pill='잊힌 지하 왕국';capHTML=u<sp?'곤충들의 지하 왕국, <b>번영</b>은 끝났습니다':'정체불명의 <b>감염</b>이 퍼져 폐허가 됐죠';
 } else if(s===3){ // descend the shaft
  const fall=seg(lt,2.2,d);const hy=lerp(.0,-44,fall*fall*.6+fall*.4);
  hero.visible=true;hero.position.set(0,hy,0);hero.rotation.set(lt<2.2?0:-.25,0,0);pose(hero,t,{cheer:lt<2.2?0:1});hold(hero,{x:-.2,z:.3});
  if(lt<2.2)hero.position.set(0,0,0);
  look(V(1.6,hy+(lt<2.2?1.6:2.2),lt<2.2?6.5:7),V(0,hy+1,0));
  rimC.position.set(2,hy+3,-2);rimV.position.set(-3,hy+2,-3);heroLamp.intensity=14;
  pill='주인공';capHTML=u<sp?'이름 없는 작은 <b>기사</b> 하나':'왕국의 비밀을 찾아 끝없이 <b>아래로</b>';
 } else if(s===4){ // features + boss
  hero.visible=bossC.visible=true;bossC.position.set(0,0,-3.6);hero.position.set(0,0,1.0);hero.rotation.y=0;
  const cyc=(lt%2.5)/2.5;const slam=seg(cyc,.35,.5);
  pose(bossC,t,{glow:.6,smirk:.4});bossC.userData.arms[1].rotation.set(lerp(-3,-.2,slam),0,.3);bossC.userData.arms[0].rotation.set(-.4,0,-.4);
  pose(hero,t,{});const dodge=seg(cyc,.4,.6)*(1-seg(cyc,.8,1));hero.position.x=-1.9*dodge;hero.position.y=Math.sin(dodge*Math.PI)*.4;
  const atk=seg(cyc,.62,.8);hero.userData.arms[1].rotation.set(lerp(-2.8,-.3,atk),0,.3);
  const hitT=T[s]+Math.floor(lt/2.5)*2.5+2.0;showSparks(V(0,1.8,-2.8),hitT,t,22);

  look(V(6,3.4,17),V(0,1.8,-1.5));if(cyc>.4&&cyc<.5)shake(.08,t);
  const labels=['손으로 그린 감성 아트','마음을 울리는 음악','끝없이 이어지는 탐험','어렵지만 공정한 보스전'];const li=Math.min(3,Math.floor(lt/2.5));
  big=`<div class="card" style="margin-top:-60px;transform:scale(${1+.15*(1-seg(lt-li*2.5,0,.25))})"><small>${li+1} / 4</small>${labels[li]}</div>`;pill='이 게임의 매력';
 } else if(s===5){ // value
  chest.visible=true;chest.position.set(0,0,-.2);hero.visible=true;hero.position.set(-1.7,0,.6);hero.rotation.y=.6;pose(hero,t,{happy:1,cheer:seg(lt,.6,1.2)});hold(hero,{x:0,z:2.6});
  starsF.forEach(m=>{m.visible=true;const q=m.userData;const p=((t*.3*q.sp+q.o))%1;m.position.set(q.x,5-p*5,q.z);m.rotation.set(t,t*1.2,0)});
  look(V(0,2.0,lerp(6.2,5.0,u)),V(0,1.1,-.2));bloom.strength=.5;
  const pop=x=>`transform:scale(${(1+.2*Math.max(0,Math.sin(clamp(x)*Math.PI)))*ease(clamp(x*3))})`;
  big=`<div class="card" style="${pop((lt-.1)/.8)};margin-top:-30px"><small>합리적인 가격</small>수십 시간 분량</div>`;pill='가성비';
 } else { // title
  threads.visible=true;thr.forEach((m,i)=>{m.rotation.z=Math.sin(t*.8+i)*.1;m.position.y=10+Math.sin(t+i)*.1});
  hero.visible=true;hero.position.set(0,hf(0,1.5),1.5);hero.rotation.y=0;pose(hero,t,{});hold(hero,{x:-.2,z:.3});
  camPath(V(.4,1.8,9.5),V(0,3.4,13),V(0,1.5,0),V(0,3.6,-8),ease(u));bloom.strength=.55+.2*seg(lt,.2,d);
  const tOp=seg(lt,.8,1.6);big=`<div style="opacity:${tOp};transform:translateY(${(1-tOp)*30}px);margin-top:-40px"><small style="color:#bfeaff">후속작 실크송 출시</small><span style="font-size:84px;text-shadow:0 0 28px rgba(80,220,255,.9)">할로우 나이트</span></div>`;
  capHTML='인디 게임의 <b>새 역사</b>';
 }
 ui(pill,capHTML,big,1);
 dimEl.style.opacity=dim;flashEl.style.opacity=flash;
 bloom.strength*=.6;bokeh.uniforms.focus.value=cam.position.distanceTo(FT);
 composer.render();
};
