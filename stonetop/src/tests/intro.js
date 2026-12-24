// Introductions: the questions sit in under their number, and the places to write look like boxes before they are clicked.
const A=process.env.APP;if(!A){console.log('Run tests/run.sh');process.exit(1)}
const {chromium}=require('playwright');const T=(n,v)=>console.log(v?'ok':'FAIL',n);(async()=>{const b=await chromium.launch();
await Promise.all([1200,390].map(async w=>{const c=await b.newContext({viewport:{width:w,height:844}}),p=await c.newPage();p.setDefaultTimeout(5000);const e=[];p.on('pageerror',x=>e.push(x.message));const U='file://'+A+'/index.html';
const fits=()=>p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth);
const looks=()=>p.evaluate(()=>{const F=[...document.querySelectorAll('.under .fill')],n=document.querySelector('.nst p').getBoundingClientRect().left-(innerWidth<560?14:1),left=x=>x.getBoundingClientRect().left;return F.length===8&&[...document.querySelectorAll('.under')].every(u=>/^[46]$/.test(u.previousElementSibling.querySelector('b').textContent)&&[...u.querySelectorAll('input')].every(i=>left(i)>=n))&&F.every(f=>{const s=getComputedStyle(f);return ['Top','Right','Bottom','Left'].every(x=>parseFloat(s['border'+x+'Width'])>=1)&&f.placeholder})});
for(const bk of ['blessed','judge','lightbearer','fox','wouldbe_hero','marshal','ranger','seeker','heavy']){const N=n=>w+' '+bk+' '+n;await p.goto(U+'#build');await p.click(`[data-n="${bk}|"]`);await p.click('.steps [data-a=step][data-n="7"]');
 const want=await p.evaluate(k=>BOOKS[k].introB.flatMap((y,j)=>y.k==='c'?['in:'+j]:[]),bk),got=await p.$$eval('.under .fill',x=>x.map(y=>y.dataset.q));T(N('keeps the names answers were saved by'),want.join()===got.join()&&want.join()===(await p.$$eval('.under [data-a=mark]',x=>x.map(y=>y.dataset.n))).join());
 T(N('boxes under their number'),await looks());T(N('fits'),await fits());
 await p.fill(`[data-q="${got[0]}"]`,'Old Hugh');await p.click(`[data-a=mark][data-n="${got[0]}"]`);await p.click('[data-a=fill]');await p.click('#fin');await p.waitForSelector('.vit');await p.click('[data-o=intro] summary');
 T(N('sheet shows the answer'),await p.inputValue(`[data-q="${got[0]}"]`)==='Old Hugh'&&await p.isChecked(`[data-n="${got[0]}"]`));T(N('sheet looks the same'),await looks());T(N('sheet fits'),await fits())}
T(w+' no errors',!e.length);if(e.length)console.log(e)}));
await b.close()})().catch(e=>{console.log(e.message);process.exit(1)})
