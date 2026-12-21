// usage: node render.js out.mp4 [T0,T1,...,T6]
const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{
 const out=process.argv[2]||'out.mp4';const T=process.argv[3]?process.argv[3].split(',').map(Number):null;
 const srv=spawn('python3',['-m','http.server','8765'],{cwd:__dirname,stdio:'ignore'});await new Promise(r=>setTimeout(r,800));
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:540,height:960},deviceScaleFactor:2});
 await p.goto('http://localhost:8765/index.html');await p.waitForFunction('window.ready',null,{timeout:60000});
 if(T)await p.evaluate(T=>window.T=T,T);if(process.env.SP)await p.evaluate(s=>window.SP=s,process.env.SP.split(',').map(Number));
 const dur=T?T[6]:30,fps=30,n=Math.round(dur*fps);
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(fps),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium',out],{stdio:['pipe','inherit','inherit']});
 for(let i=0;i<n;i++){await p.evaluate(t=>window.renderAt(t),i/fps);const buf=await p.screenshot({type:'jpeg',quality:95});
  if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%60===0)console.log('frame',i,'/',n)}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();srv.kill();console.log('done',out)})();
