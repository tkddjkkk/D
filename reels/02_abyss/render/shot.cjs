const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
const [,, outDir, startF, endF, step, fps, port] = process.argv;
fs.mkdirSync(outDir,{recursive:true});
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:720,height:1280}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CON',m.text())});
await p.goto(`http://localhost:${port||8765}/index.html`);
await p.waitForFunction('window.ready',null,{timeout:60000});
const F=+fps||20;
for(let f=+startF;f<+endF;f+=+step||1){
  await p.evaluate(t=>window.frame(t),f/F);
  await p.screenshot({path:`${outDir}/${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:90});
}
await b.close();})();
