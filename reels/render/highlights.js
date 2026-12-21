const {chromium}=require('playwright');
const items=[['new','🆕'],['horror','👻'],['indie','🎮'],['best','⭐'],['steam','💸'],['reels','🎬']];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:540,height:540},deviceScaleFactor:2});
 for(const [n,e] of items){await p.setContent(`<html><body style="margin:0"><div style="width:540px;height:540px;display:flex;align-items:center;justify-content:center;
 background:radial-gradient(circle at 50% 42%,#ffd1e6 0%,#ff8ec0 38%,#b06bff 78%,#6a48ff 100%)">
 <div style="width:300px;height:300px;border-radius:50%;background:rgba(255,255,255,.28);box-shadow:inset 0 0 0 6px rgba(255,255,255,.55),0 10px 40px rgba(80,20,120,.35);display:flex;align-items:center;justify-content:center;font:170px 'Noto Color Emoji'">${e}</div></div></body></html>`);
 await p.waitForTimeout(150);await p.screenshot({path:`/home/user/D/instagram/highlights/${n}.png`})}
 await b.close()})();
