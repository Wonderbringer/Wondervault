// The playbooks' own story questions: each prompt leads its group, the choices sit in under it, and each group ends with a write-in.
const A=process.env.APP;if(!A){console.log('Run tests/run.sh');process.exit(1)}
const {chromium}=require('playwright');const T=(n,v)=>console.log(v?'ok':'FAIL',n);(async()=>{const b=await chromium.launch();
await Promise.all([1200,390].map(async w=>{const c=await b.newContext({viewport:{width:w,height:844}}),p=await c.newPage();p.setDefaultTimeout(5000);const e=[];p.on('pageerror',x=>e.push(x.message));const U='file://'+A+'/index.html';
const fits=()=>p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),boxes=q=>p.$$eval(q+' input[data-a=mark]',x=>x.map(y=>y.dataset.n));
for(const bk of ['blessed','judge','lightbearer','fox','wouldbe_hero','marshal','ranger','seeker','heavy']){const N=n=>w+' '+bk+' '+n;await p.goto(U+'#build');await p.click(`[data-n="${bk}|"]`);await p.click('.steps [data-a=step][data-n="6"]');
 const want=await p.evaluate(k=>BOOKS[k].back.flatMap(([,x],i)=>x.flatMap((y,j)=>y.k==='c'?[`bk${i}:${j}`]:y.k==='r'?y.t.split('\u25a1').map(z=>z.trim()).filter(Boolean).map((_,n)=>`bk${i}:${j}:${n}`):[])),bk),got=await boxes('#app');
 T(N('keeps every box, under the name it was saved by'),want.every(x=>got.includes(x))&&got.length===want.length+await p.locator('.grp').count());
 T(N('each group ends with a write-in'),await p.$$eval('.grp',g=>g.length>0&&g.every(x=>x.querySelector('.opts').lastElementChild.matches('.own')&&x.querySelectorAll('.own').length===1)));
 T(N('boxes are set in from the prompt'),await p.$$eval('.grp',g=>g.every(x=>{const h=x.querySelector('h3').getBoundingClientRect().left;return [...x.querySelectorAll('input')].every(i=>i.getBoundingClientRect().left-h>=18)})));
 T(N('no notes box to begin with'),!await p.$('#q-bk_notes'));T(N('fits'),await fits());
 const own=p.locator('[data-own]').last(),long='Something of my own. '.repeat(12).trim(),key=await own.getAttribute('data-q'),box=p.locator(`input[data-n="${key}"]`),before=(await own.boundingBox()).height;
 await own.fill(long);T(N('typing ticks it'),await box.isChecked());T(N('it grows to show everything'),(await own.boundingBox()).height>before&&await own.evaluate(x=>x.scrollHeight<=x.clientHeight+1));T(N('and still fits'),await fits());
 T(N('it counts as an answer'),await (async()=>{await p.click('.steps [data-n="7"]');const v=await p.$eval('.steps [data-n="6"]',x=>x.classList.contains('done'));await p.click('.steps [data-n="6"]');return v})());await own.fill('');T(N('emptying unticks it'),!await box.isChecked());await own.fill(long);
 await p.screenshot({path:`${A}/shots/story-${bk}-${w}.png`,fullPage:true});
 if(bk==='ranger'||bk==='fox'){await p.evaluate(()=>{const k=Object.keys(localStorage).find(x=>/draft/.test(x)),d=JSON.parse(localStorage[k]);d.ans['bk:notes']='An old note';localStorage[k]=JSON.stringify(d)});await p.reload();T(N('old notes stay'),await p.inputValue('#q-bk_notes')==='An old note')}
 await p.click('[data-a=fill]');await p.click('#fin');await p.waitForSelector('.vit');for(const s of await p.$$('[data-o^=bk] summary'))await s.click();
 const o2=p.locator(`[data-q="${key}"]`);T(N('the sheet shows the write-in'),await o2.inputValue()===long&&await box.isChecked()&&await o2.evaluate(x=>x.scrollHeight<=x.clientHeight+1));
 T(N('the sheet shows old notes only if there are any'),!!await p.$('#q-bk_notes')===(bk==='ranger'||bk==='fox'));
 await o2.fill('Changed');await p.waitForTimeout(400);await p.reload();T(N('and keeps a change'),await p.locator(`[data-q="${key}"]`).inputValue()==='Changed'&&await box.isChecked());T(N('sheet fits'),await fits());
 if(bk==='ranger'){for(const s of await p.$$('[data-o^=bk]:not([open]) summary'))await s.click();await p.locator('[data-o=bk0]').screenshot({path:`${A}/shots/story-sheet-${w}.png`})}}
T(w+' no errors',!e.length);if(e.length)console.log(e)}));
await b.close()})().catch(e=>{console.log(e.message);process.exit(1)})
