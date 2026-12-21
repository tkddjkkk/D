/* ---------- sins scenes ---------- */
const SC=[];
const PASTEL=[0xffc9d9,0xffe3a8,0xcfe8ff,0xd7f3c6,0xe6d6ff];
const MEL=()=>char({hair:0xf2d36b,style:'spiky',cloth:0x2f2a3a,cape:0x8a2230,pants:0x3a3340});
const ELI=()=>char({hair:0xeceaf6,style:'twin',cloth:0xdbe8ff,pants:0xdbe8ff,skin:0xf8dcc8});
const KNIGHT=(cape=0x8a1f2a)=>char({hair:0x9aa2b0,style:'bob',cloth:0xbcc3d0,cape,pants:0x8a93a2,hat:0xc9d0dc});
const GIANT=()=>char({hair:0x7a4a2c,style:'twin',cloth:0x6fae6a,pants:0x4a7a48,scale:1.35,skin:0xf8dcc8});
const BANN=()=>char({hair:0xe6e8ee,style:'spiky',cloth:0xa33a2e,pants:0x3a3238});
const FAIRY=()=>{const c=char({hair:0xf5b9cf,style:'bob',cloth:0x7a4a8a,pants:0x6a3a7a,scale:.7});
  for(const sx of[-1,1]){const w=mesh(new THREE.SphereGeometry(.3,12,8),B(0xfff0a8,{transparent:true,opacity:.7}),sx*.45,1.1,-.35);w.scale.set(.35,1.3,.1);w.rotation.z=-sx*.5;c.add(w)}return c};
function pig(){
  const g=new THREE.Group(),U=g.userData;const pk=M(0xffb8c8),dk=M(0xf08aa4);
  const b=mesh(new THREE.SphereGeometry(.5,22,16),pk,0,.5,0);b.scale.set(1.1,.95,1.05);g.add(b);
  const h=new THREE.Group();h.position.set(0,.62,.42);g.add(h);U.head=h;
  const hd=mesh(new THREE.SphereGeometry(.45,22,16),pk);h.add(hd);
  const sn=mesh(new THREE.CylinderGeometry(.17,.17,.14,16),dk,0,-.06,.4);sn.rotation.x=Math.PI/2;h.add(sn);
  for(const sx of[-1,1]){h.add(mesh(new THREE.SphereGeometry(.025,6,6),B(0x5a2a3a),sx*.06,-.06,.47));
    const e=mesh(new THREE.ConeGeometry(.14,.28,8),dk,sx*.28,.4,0);e.rotation.z=-sx*.5;h.add(e);
    h.add(mesh(new THREE.SphereGeometry(.055,10,8),B(0x15151a),sx*.2,.1,.38));
    const l=mesh(new THREE.CapsuleGeometry(.08,.1,4,8),pk,sx*.22,.08,0);g.add(l);l.position.set(sx*.25,.12,.15)
    const bl=mesh(new THREE.SphereGeometry(.07,10,8),M(0xff8aa0),sx*.3,-.05,.36);bl.scale.set(1,.7,.3);h.add(bl)}
  U.eyes=[];U.seed=Math.random()*10;U.tails=null;return g;
}
function castle(s,x,z,sc=1,col=0xe9e2d4,roof=0xc0504a){
  const g=new THREE.Group();g.position.set(x,0,z);g.scale.setScalar(sc);
  g.add(mesh(new THREE.BoxGeometry(7,3,2.4),M(col),0,1.5,0));
  [[-3.5,4],[3.5,4],[0,5.2],[-1.8,3.4],[1.8,3.4]].forEach(([a,h])=>{g.add(mesh(new THREE.CylinderGeometry(.8,.9,h,14),M(col),a,h/2,0));g.add(mesh(new THREE.ConeGeometry(1.0,1.6,14),M(roof),a,h+.8,0))});
  g.add(mesh(new THREE.PlaneGeometry(1.2,1.7),M(0x5a3a28),0,.85,1.21));
  s.add(g);return g;
}
function dragon(col=0xd8402e){
  const g=new THREE.Group();const m=M(col,{roughness:.6});
  const b=mesh(new THREE.SphereGeometry(1.1,20,14),m,0,0,0);b.scale.set(1.3,.9,1);g.add(b);
  const h=mesh(new THREE.SphereGeometry(.7,18,14),m,1.7,.6,0);g.add(h);
  g.add(mesh(new THREE.ConeGeometry(.3,.6,10),M(0xf3e8c8),1.9,1.25,.25));g.add(mesh(new THREE.ConeGeometry(.3,.6,10),M(0xf3e8c8),1.9,1.25,-.25));
  for(const z of[-.3,.3])g.add(mesh(new THREE.SphereGeometry(.12,10,8),B(0xffe27a),2.25,.75,z));
  const sn=mesh(new THREE.SphereGeometry(.4,12,10),m,2.25,.4,0);sn.scale.set(1,.7,.9);g.add(sn);
  for(const sz of[-1,1]){const w=mesh(new THREE.ConeGeometry(1.0,2.6,4),M(0xb02a22,{side:THREE.DoubleSide}),-.2,1.2,sz*1.5);w.rotation.x=sz*1.0;w.rotation.z=.2;g.add(w);(g.userData.w??=[]).push([w,sz])}
  const tl=mesh(new THREE.ConeGeometry(.5,2.4,10),m,-2.4,-.3,0);tl.rotation.z=Math.PI/2+.3;g.add(tl);
  return g;
}
function sparks(s,n,[x0,x1,y0,y1,z0,z1],col,seed=5,sz=.05){
  const r=RND(seed),m=new THREE.InstancedMesh(new THREE.SphereGeometry(sz,6,5),B(col),n),d=new THREE.Object3D(),b=Array.from({length:n},()=>[r(),r(),r(),r()*6,.3+r()]);s.add(m);
  return t=>{b.forEach((q,i)=>{const u=(q[1]+t*q[4]*.25)%1;d.position.set(x0+q[0]*(x1-x0)+Math.sin(t+q[3])*.3,y0+u*(y1-y0),z0+q[2]*(z1-z0));d.scale.setScalar(Math.sin(u*Math.PI));d.updateMatrix();m.setMatrixAt(i,d.matrix)});m.instanceMatrix.needsUpdate=true};
}
const dusk=()=>mk({sky:[0x6a5aa8,0xffb48a],fog:[0xf0a888,16,70],hemi:[0xffd8c0,0x6a5a7a,1.5],sun:[0xffb070,2.0,[-4,5,6]]});
const night=()=>mk({sky:[0x141a3a,0x3a3a6a],fog:[0x1a1e44,10,50],hemi:[0x7a88c8,0x1a1a3a,1.15],sun:[0xb8c8ff,1.3,[3,6,6]]});
const road=(s,c=0xd8c590)=>{const r=mesh(new THREE.PlaneGeometry(2.6,120),M(c),0,.02,-30);r.rotation.x=-Math.PI/2;s.add(r)};
function forest(s,pal=[0x6fcf8a,0x8be09a,0x9be28a]){[[-5,-4],[5,-6],[-7,-9],[7.5,-11],[-4.5,-14],[4.5,-16],[-8,-18],[8,-20]].forEach(([x,z],i)=>tree(s,x,z,1.3+(i%3)*.15,pal[i%3]))}
const hand=(c,t,k=6)=>{c.userData.armR.rotation.z=2.4+Math.sin(t*k)*.3};

// 0 seven exiles leaving the castle (dusk)
SC.push(()=>{const s=dusk();ground(s,0x8a9a6a);castle(s,0,-14,1.1,0xd8cfc4,0xb04a4a);hills(s,[[-14,-30,13,0x7a8a62],[15,-34,15,0x6a7a58]]);forest(s,[0x6a8a5a,0x7a9a62,0x5a7a50]);
  const cols=[0xf2d36b,0x7a4a2c,0xe6e8ee,0xf5b9cf,0x5a8ac8,0xc86a4a,0x6a5a8a];
  const gs=cols.map((c,i)=>put(s,char({hair:c,style:i%2?'bob':'spiky',cloth:0x4a4458,cape:0x5a2a3a,pants:0x2a2a30}),-3+i*1,0,2-i%3*.5,Math.PI*.95));
  return{s,tint:'rgba(120,50,70,.14)',cam:[[0,1.6,9],[0,1.6,7.5],[0,1.4,0],[0,1.4,0]],u:t=>gs.forEach((c,i)=>{walk(c,t+i,5);c.position.z-=0;})}});
// 1 intro trio on meadow
SC.push(()=>{const s=cuteSky();meadow(s,1);
  const m=put(s,MEL(),-1.5,0,0,.3),e=put(s,ELI(),0,0,.3,0),p=put(s,pig(),1.5,0,.2,-.3);
  const pt=petals(s,60,[-5,5,0,5,-3,3],0xffc0d4,3,.06);
  return{s,cam:[[0,1.6,8],[0,1.5,6.8],[0,1.2,0],[0,1.2,0]],u:t=>{hand(e,t);hand(m,t+1);pt(t)},z:1.25}});
// 2 coup: knights in front of castle, dark
SC.push(()=>{const s=mk({sky:[0x2a1830,0x7a3a4a],fog:[0x3a2030,8,45],hemi:[0xb88a9a,0x2a1a2a,1.0],sun:[0xff9a7a,1.6,[0,3,6]]});
  ground(s,0x3a3a3a);castle(s,0,-10,1.2,0x9a8f94,0x6a2a3a);
  const ks=[-2.5,0,2.5].map((x,i)=>put(s,KNIGHT(),x,0,1-(i%2)*.8,0));
  const flags=ks.map(k=>{const f=mesh(new THREE.BoxGeometry(.5,.35,.03),M(0xc02a3a),.3,2.5,0);const pl=mesh(new THREE.CylinderGeometry(.02,.02,2,5),M(0xd8d8d8),0,1.6,0);const g=new THREE.Group();g.add(f,pl);g.position.set(.7,0,.1);k.add(g);return f});
  const em=sparks(s,60,[-5,5,0,5,-3,3],0xff8a4a,8,.04);
  return{s,tint:'rgba(80,10,30,.2)',cam:[[0,1.5,8.5],[0,1.6,7.2],[0,1.6,0],[0,1.6,0]],u:t=>{em(t);flags.forEach((f,i)=>f.rotation.y=Math.sin(t*4+i)*.3);ks.forEach(k=>k.userData.armR.rotation.z=2.6+Math.sin(t*3)*.15)}}});
// 3 scattered
SC.push(()=>{const s=dusk();ground(s,0x93a36e);hills(s,[[-14,-30,13,0x7a8a62],[15,-34,15,0x6a7a58]]);tufts(s,300,[-8,8,-6,6],[0x7a9a60,0x8aaa6a],4);
  const cols=[0xf2d36b,0x7a4a2c,0xe6e8ee,0xf5b9cf,0x5a8ac8,0xc86a4a,0x6a5a8a];
  const pos=[[-4,-1],[-2.2,-4],[0,-2],[2.4,-5],[4,-1.5],[-1,-7],[1.6,0]];
  const gs=pos.map((p,i)=>put(s,char({hair:cols[i],style:i%2?'bob':'spiky',cloth:0x4a4458,cape:0x5a2a3a,pants:0x2a2a30,scale:.9}),p[0],0,p[1],i*1.1));
  return{s,tint:'rgba(80,40,80,.1)',cam:[[0,3.2,10],[0,3.0,8.8],[0,1,-2],[0,1,-2]],u:t=>gs.forEach((c,i)=>{c.userData.head.rotation.y=Math.sin(t*.8+i)*.5}),z:1.15}});
// 4 elizabeth walking
SC.push(()=>{const s=cuteSky();ground(s,0xa9e08c);road(s);forest(s);hills(s,[[-14,-28,13,0x9bd47e],[15,-32,15,0x8fcb74],[0,-45,22,0xb4e49a]]);clouds(s,[[-28,24,-60,1],[14,30,-70,1.2]]);
  tufts(s,300,[-7,7,-12,6],[0x6dc060,0x88d870],8);
  const e=put(s,ELI(),0,0,0,Math.PI*.12);const pt=petals(s,50,[-5,5,0,5,-6,3],0xffc0d4,3,.06);
  return{s,cam:[[3.5,1.4,6.2],[2.2,1.5,5.2],[0,1.2,0],[0,1.2,0]],u:t=>{walk(e,t,6);pt(t);e.position.z=-t*.3},follow:t=>-t*.3,z:1.25}});
// 5 tavern at night
SC.push(()=>{const s=night();ground(s,0x3a4a3a);stars(s,300,4,2.2);
  house(s,0,-4,5,3,3.4,0xd8b890,0x8a3a2a,0,1);house(s,-6,-8,3,2.4,2.6,0xc8b090,0x6a3a3a,.3,1);house(s,6,-9,3.4,2.6,2.6,0xc8b090,0x6a3a3a,-.3,1);
  bulbs(s,[-3,3.2,-2],[3,3.2,-2],.5,10);
  const sign=mesh(new THREE.CircleGeometry(.5,20),M(0xffb8c8),1.8,2.2,-2.3);s.add(sign);
  const p=put(s,pig(),1.3,0,1.8,-.3),m=put(s,MEL(),-1.2,0,1.5,.3);
  const pl=new THREE.PointLight(0xffc87a,12,12);pl.position.set(0,2.6,0);s.add(pl);
  return{s,cam:[[0,1.6,9],[0,1.5,7.2],[0,1.4,0],[0,1.4,0]],u:t=>{hand(m,t,5)},z:1.2}});
// 6 meliodas close-up
SC.push(()=>{const s=mk({sky:[0xffd6a8,0xfff0d8],fog:[0xfff0d8,10,50],hemi:[0xffffff,0xffd8b8,1.8],sun:[0xfff3dc,2.2,[2,4,6]]});
  ground(s,0xe8c898);const m=put(s,MEL(),0,0,0,0),p=put(s,pig(),1.5,0,.2,-.4);
  const sp=sparks(s,40,[-3,3,0,4,-2,2],0xffe27a,6,.05);
  return{s,cam:[[0,1.5,5.4],[0,1.5,4.2],[0,1.45,0],[0,1.45,0]],u:t=>{sp(t);m.userData.armR.rotation.z=.6+Math.sin(t*3)*.1},z:1.2}});
// 7 dragon reveal
SC.push(()=>{const s=mk({sky:[0x2a1230,0xd8604a],fog:[0x6a2a3a,12,60],hemi:[0xffb090,0x3a1a2a,1.2],sun:[0xff8a5a,2.0,[-3,4,6]]});
  ground(s,0x4a2a30);const d=dragon();d.position.set(0,2.3,-4);d.scale.setScalar(1.15);d.rotation.y=-.4;s.add(d);
  const m=put(s,MEL(),0,0,1.2,0);const em=sparks(s,80,[-5,5,0,6,-3,3],0xffb04a,9,.05);
  return{s,tint:'rgba(120,20,20,.12)',cam:[[0,1.8,9],[0,2.2,7.4],[0,2.2,0],[0,2.2,-1]],u:t=>{em(t);const w=d.userData.w;w.forEach(([q,sz])=>q.rotation.z=.2+Math.sin(t*3)*.25*sz);d.position.y=2.3+Math.sin(t*1.5)*.15},z:1.25}});
// 8 trio journey
SC.push(()=>{const s=cuteSky();ground(s,0xa9e08c);road(s);forest(s);hills(s,[[-14,-28,13,0x9bd47e],[15,-32,15,0x8fcb74],[0,-45,22,0xb4e49a]]);clouds(s,[[-28,24,-60,1],[14,30,-70,1.2]]);tufts(s,300,[-7,7,-12,6],[0x6dc060,0x88d870],8);
  const m=put(s,MEL(),-1.2,0,0,0),e=put(s,ELI(),0,0,.5,0),p=put(s,pig(),1.2,0,0,0);
  return{s,cam:[[-4,1.6,6.5],[-2,1.6,5.6],[0,1.1,0],[0,1.1,0]],u:t=>{walk(m,t,6);walk(e,t+.5,6);p.position.y=Math.abs(Math.sin(t*8))*.08;[m,e,p].forEach(c=>c.position.z=-t*.4)},follow:t=>-t*.4,z:1.2}});
// 9 companions join
SC.push(()=>{const s=cuteSky();meadow(s,2);
  const list=[[GIANT(),-3.6,.0],[BANN(),-2.1,.3],[MEL(),-.7,.6],[ELI(),.7,.9],[FAIRY(),2.0,1.2],[pig(),3.2,1.5]];
  const cs=list.map(([c,x,d],i)=>put(s,c,x,0,i%2*.4,(x<0?.25:-.25)));
  const pt=petals(s,60,[-5,5,0,5,-3,3],0xffe27a,3,.06);
  return{s,cam:[[0,2.0,10.5],[0,1.8,9],[0,1.2,0],[0,1.2,0]],u:(t,p)=>{pt(t);cs.forEach((c,i)=>{const k=sm(i*.12,i*.12+.15,p+.1);c.scale.setScalar(Math.max(.001,k)*(c.userData.baseS??(c.userData.baseS=c.scale.x)));if(c.userData.armR)hand(c,t+i)})},z:1.15}});
// 10 magic battle
SC.push(()=>{const s=night();ground(s,0x3a3a4a);stars(s,300,4,2.2);
  const a=put(s,MEL(),-2.2,0,0,Math.PI*.4),b=put(s,KNIGHT(0x3a2a6a),2.2,0,0,-Math.PI*.4);
  const beam=mesh(new THREE.CylinderGeometry(.16,.16,4.4,12),B(0xfff08a),0,1.2,0);beam.rotation.z=Math.PI/2;s.add(beam);
  const ball=mesh(new THREE.SphereGeometry(.7,16,12),B(0xffffff),0,1.2,0);s.add(ball);
  const ring=mesh(new THREE.TorusGeometry(1,.06,8,28),B(0x8ad0ff),0,1.2,0);s.add(ring);
  const em=sparks(s,100,[-4,4,0,5,-2,2],0xffd88a,3,.05);
  const pl=new THREE.PointLight(0xffe08a,25,14);pl.position.set(0,1.4,1);s.add(pl);
  return{s,cam:[[0,1.6,8.5],[0,1.5,7],[0,1.3,0],[0,1.3,0]],u:t=>{em(t);const k=1+Math.sin(t*14)*.25;ball.scale.setScalar(k);ring.scale.setScalar(1+((t*1.6)%1)*1.2);ring.material.opacity=1;beam.scale.y=1+Math.sin(t*9)*.05;
    pl.intensity=20+Math.sin(t*14)*8;[a,b].forEach(c=>{c.userData.armR.rotation.z=1.7;c.userData.armR.rotation.x=-.2})},z:1.25}});
// 11 secret shadow
SC.push(()=>{const s=mk({sky:[0x120a22,0x3a2252],fog:[0x1a1030,6,40],hemi:[0x8a6aaa,0x1a1028,.9],sun:[0xa88aff,1.1,[-2,4,6]]});
  ground(s,0x2a2234);stars(s,200,4,2);
  const sh=new THREE.Group();const bm=M(0x120a1c);sh.add(mesh(new THREE.SphereGeometry(1.8,20,14),bm,0,1.8,0));sh.add(mesh(new THREE.CylinderGeometry(1.8,2.8,3.6,16),bm,0,.0,0));
  for(const sx of[-1,1])sh.add(mesh(new THREE.SphereGeometry(.22,10,8),B(0xff3a5a),sx*.6,2.1,1.7));
  sh.position.set(0,0,-7);s.add(sh);
  const m=put(s,MEL(),-1.2,0,1,.2),e=put(s,ELI(),1.0,0,1.3,-.2);m.userData.head.rotation.y=.5;
  return{s,tint:'rgba(50,10,70,.2)',cam:[[0,1.6,8],[0,1.8,6.4],[0,2,0],[0,2.2,-2]],u:t=>{sh.scale.setScalar(1+Math.sin(t*1.2)*.04);sh.children.forEach(c=>{if(c.material&&c.material.type==='MeshBasicMaterial')c.visible=((t*1.1)%3)>.2})},z:1.3}});
// 12 weekend binge 24 stack
SC.push(()=>{const s=cuteSky();meadow(s,0);
  const st=new THREE.Group();const cols=[0xff9fc8,0xffe27a,0x9fd4ff,0xb8e6a0,0xd6b8ff];
  for(let i=0;i<24;i++){const q=mesh(new THREE.BoxGeometry(1.6-(i%2)*.1,.16,1.1),M(cols[i%5]),((i*7)%5-2)*.04,.1+i*.17,0);q.rotation.y=((i*13)%7-3)*.04;st.add(q)}
  st.position.set(0,0,-.5);s.add(st);
  const e=put(s,ELI(),-2.4,0,.6,.5),p=put(s,pig(),2.4,0,.6,-.5);
  return{s,cam:[[0,2.4,9],[0,2.4,7.8],[0,2.0,0],[0,2.0,0]],u:(t,p2)=>{const n=Math.floor(sm(.05,.8,p2)*24);st.children.forEach((q,i)=>{const k=sm(i/24*.8,i/24*.8+.08,p2);q.scale.setScalar(Math.max(.001,k));q.position.y=.1+i*.17+(1-k)*1.5});hand(e,t)},z:1.2}});
// 13 caution sign
SC.push(()=>{const s=dusk();ground(s,0x93a36e);hills(s,[[-14,-30,13,0x7a8a62],[15,-34,15,0x6a7a58]]);
  const e=put(s,ELI(),-1.4,0,0,.4),m=put(s,MEL(),1.4,0,0,-.4),p=put(s,pig(),0,0,1.5,0);
  const sign=new THREE.Group();const tri=mesh(new THREE.CylinderGeometry(1.0,1.0,.12,3),M(0xffd23f),0,0,0);tri.rotation.x=Math.PI/2;tri.rotation.z=Math.PI/2*0;sign.add(tri);
  sign.add(mesh(new THREE.CapsuleGeometry(.07,.3,4,8),B(0x2a2230),0,.05,.08));sign.add(mesh(new THREE.SphereGeometry(.08,10,8),B(0x2a2230),0,-.4,.08));
  sign.position.set(0,3.6,-1);s.add(sign);
  return{s,tint:'rgba(120,50,70,.08)',cam:[[0,2.2,8.2],[0,2.2,7],[0,1.8,0],[0,1.8,0]],u:t=>{sign.rotation.y=Math.sin(t*2)*.3;sign.position.y=3.6+Math.sin(t*3)*.1;e.userData.head.rotation.x=.12;m.userData.head.rotation.y=Math.sin(t)*.3},z:1.2}});
// 14 closing lineup sunset
SC.push(()=>{const s=dusk();ground(s,0xb0c880);hills(s,[[-14,-30,13,0x8aa46a],[15,-34,15,0x7a9460]]);stars(s,150,4,2);flowers(s,100,[-6,6,-4,5],{head:0xffe27a,h:[.2,.4],seed:5});tufts(s,300,[-7,7,-5,6],[0x8ac060,0xa0d070],8);
  const list=[GIANT(),BANN(),MEL(),ELI(),FAIRY(),pig(),KNIGHT(0x2a5a8a)];
  const xs=[-4.2,-2.8,-1.4,0,1.4,2.8,4.1];
  const cs=list.map((c,i)=>put(s,c,xs[i],0,Math.abs(xs[i])*.1,xs[i]*-.08));
  const pt=petals(s,70,[-6,6,0,6,-3,3],0xffd0a0,3,.06);
  return{s,cam:[[0,2.0,12],[0,1.8,10.6],[0,1.2,0],[0,1.2,0]],u:t=>{pt(t);cs.forEach((c,i)=>{if(c.userData.armR)hand(c,t+i*.6,5)})},z:1.15}});
const ZS={};
