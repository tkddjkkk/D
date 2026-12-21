const {chromium}=require('playwright');
(async()=>{const srv=require('child_process').spawn('python3',['-m','http.server','8765'],{cwd:__dirname,stdio:'ignore'});await new Promise(r=>setTimeout(r,800));
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:540,height:540},deviceScaleFactor:2});p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('http://localhost:8765/index.html');await p.waitForFunction('window.ready',null,{timeout:60000});
 await p.evaluate(()=>window.renderProfile());await p.screenshot({path:process.argv[2],clip:{x:0,y:0,width:540,height:540}});await b.close();srv.kill()})();
