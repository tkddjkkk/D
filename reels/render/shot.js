const {chromium}=require('playwright');
(async()=>{
 const srv=require('child_process').spawn('python3',['-m','http.server','8765'],{cwd:__dirname,stdio:'ignore'});
 await new Promise(r=>setTimeout(r,800));
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 p.on('console',m=>console.log('console:',m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('http://localhost:8765/'+(process.env.PAGE||'index.html'));await p.waitForFunction('window.ready',null,{timeout:60000});
 const times=process.argv.slice(2).map(Number);
 for(const t of times){await p.evaluate(t=>{window.renderAt(Math.max(0,t-.5));window.renderAt(t)},t);await p.screenshot({path:`/tmp/claude-0/s/761811172509/scratchpad/s_${t}.png`})}
 await b.close();srv.kill();
})();
