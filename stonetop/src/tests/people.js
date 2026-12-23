// Player characters in the People part of the wiki, and the link from a person to their character sheet.
const A=process.env.APP;if(!A){console.log('Run tests/run.sh');process.exit(1)}
const fs=require('fs'),{chromium}=require('playwright');const T=(n,v)=>console.log(v?'ok':'FAIL',n);(async()=>{const b=await chromium.launch();
const pic=JSON.parse(fs.readFileSync(A+'/fx/Tessa campaign.json')).characters[0].img;
for(const w of [1100,390]){const c=await b.newContext({viewport:{width:w,height:900}}),p=await c.newPage();p.setDefaultTimeout(5000);const e=[];p.on('pageerror',x=>e.push(x.message));const U='file://'+A+'/index.html',N=n=>w+' '+n;
await p.goto(U);await p.evaluate(pic=>{const ch=(id,name,camp,x)=>({id,name,camp,book:'wouldbe_hero',v:2,bg:'Impetuous Youth',level:3,hp:16,max:16,stats:{},...x}),pe=(id,n,x)=>({id,camp:'camp01',kind:'person',n,role:'Someone in the village',note:'A note about '+n+'.',...x});
localStorage['stonetop-campaigns-v1']=JSON.stringify({camp01:{id:'camp01',name:'First'},camp02:{id:'camp02',name:'Second'}});
localStorage['stonetop-sheets-v1']=JSON.stringify(Object.fromEntries([ch('tessa1','Tessa','camp01',{img:pic,full:pic,player:'Sam'}),ch('enid01','Enid','camp01'),ch('other1','Rowan','camp02'),ch('longnm','Mab of the Hill','camp01')].map(x=>[x.id,x])));
localStorage['stonetop-wiki-v1']=JSON.stringify(Object.fromEntries([pe('wenid1','Enid',{o:9}),pe('wrowan','Rowan',{o:1}),pe('wmabel','Mab',{o:2}),pe('wbryn1','Bryn',{o:8,main:1}),pe('wtheoo','The Miller',{o:0})].map(x=>[x.id,x])))},pic);
await p.goto(U+'#w-camp01');await p.reload();
const names=()=>p.$$eval('.faces b',L=>L.map(x=>x.textContent)),open=n=>p.locator('.faces button',{has:p.locator('b',{hasText:new RegExp('^'+n+'$')})}).click(),first=()=>p.$eval('#one .row button',x=>x.textContent);
T(N('sheets first, then main characters, then the rest, each by the alphabet and nobody twice'),(await names()).join()==='Enid,Mab of the Hill,Tessa,Bryn,Mab,The Miller,Rowan'||(console.log(await names()),0));
await p.locator('#wk-person').screenshot({path:A+'/shots/people-order-'+w+'.png'});await open('Tessa');T(N('sheet link comes first'),await first()==='View character sheet');T(N('picture comes from the sheet'),!!await p.$('#one img')&&/Would-Be Hero, played by Sam/i.test(await p.innerText('#one')));T(N('nothing to copy yet'),!await p.$('#one [data-a=wcopy]'));T(N('nothing saved'),await p.evaluate(()=>Object.keys(JSON.parse(localStorage['stonetop-wiki-v1'])).length)===5);await p.screenshot({path:A+'/shots/people-'+w+'.png'});
await p.click('#one [data-a=hash]');await p.waitForTimeout(100);T(N('opens the sheet'),new URL(p.url()).hash==='#c-tessa1');await p.goBack();await p.waitForTimeout(100);
await open('Rowan');T(N('same name in another campaign is not linked'),!await p.$('#one [data-a=hash]'));
await open('Enid');T(N('an existing person links by name'),await p.getAttribute('#one [data-a=hash]','data-n')==='c-enid01'&&/A note about Enid/.test(await p.innerText('#one')));
await open('Tessa');await p.click('#one [data-a=wedit]');await p.fill('#w-n','Tessa the Bold');await p.fill('#w-note','Brave.');await p.screenshot({path:A+'/shots/people-edit-'+w+'.png'});await p.click('[data-a=wsave]');
T(N('Edit makes a page that keeps its sheet, picture and place'),/Tessa the Bold[\s\S]*Brave/.test(await p.innerText('#one'))&&await p.getAttribute('#one [data-a=hash]','data-n')==='c-tessa1'&&!!await p.$('#one img')&&!(await names()).includes('Tessa'));
await open('Mab');await p.click('#one [data-a=wedit]');await p.selectOption('#w-pc','longnm');await p.click('[data-a=wsave]');T(N('a sheet can be picked by hand'),await p.getAttribute('#one [data-a=hash]','data-n')==='c-longnm'&&!(await names()).includes('Mab of the Hill'));
await p.reload();T(N('and it lasts'),!(await names()).includes('Mab of the Hill')&&(await names()).length===6);
await p.click('[data-a=asp]');await open('Enid');T(N('players get the link and no editing'),await first()==='View character sheet'&&!await p.$('#one [data-a=wedit]')&&!await p.$('#one .orig'));
await p.fill('#wq','tessa');T(N('search finds them'),(await names()).join()==='Tessa the Bold');
await p.goto(U+'#m-camp01');await p.waitForTimeout(100);T(N('map still works, fits'),!!await p.$('.sheet')&&await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
T(N('no errors'),!e.length||(console.log(e),0));await c.close()}
await b.close()})().catch(e=>{console.log('FAIL',e.message);process.exit(1)})
