// The order of the sessions in the wiki: oldest first, with a switch to newest first that each browser remembers.
const A=process.env.APP;if(!A){console.log('Run tests/run.sh');process.exit(1)}
const {chromium}=require('playwright');const T=(n,v)=>console.log(v?'ok':'FAIL',n);(async()=>{const b=await chromium.launch();
for(const w of [1100,390]){const c=await b.newContext({viewport:{width:w,height:900}}),p=await c.newPage();p.setDefaultTimeout(5000);const e=[];p.on('pageerror',x=>e.push(x.message));const U='file://'+A+'/index.html',N=n=>w+' '+n;
await p.goto(U);await p.evaluate(()=>{const s=(id,camp,o)=>({id,camp,kind:'session',n:'Session '+o,role:'Day '+o,note:'The Stream | Something happened.\nHome | Supper.',o});
localStorage['stonetop-campaigns-v1']=JSON.stringify({camp01:{id:'camp01',name:'First'},camp02:{id:'camp02',name:'Second'}});
localStorage['stonetop-wiki-v1']=JSON.stringify(Object.fromEntries([s('sess02','camp01',2),s('sess03','camp01',3),s('sess01','camp01',1),s('only01','camp02',1)].map(x=>[x.id,x])))});
await p.goto(U+'#w-camp01');await p.reload();
const L=()=>p.$$eval('#wk-session section h2',L=>L.map(x=>x.textContent).join()),on=()=>p.$$eval('[data-a=sesord][aria-pressed=true]',L=>L.map(x=>x.textContent).join()),pick=n=>p.click('[data-a=sesord]:text-is("'+n+'")');
T(N('oldest first to begin with'),await L()==='Session 1,Session 2,Session 3'&&await on()==='Oldest first');
await p.locator('#wk-session').screenshot({path:A+'/shots/order-'+w+'.png'});
await pick('Newest first');T(N('one click turns it round'),await L()==='Session 3,Session 2,Session 1'&&await on()==='Newest first');
await p.reload();T(N('and it is remembered'),await L()==='Session 3,Session 2,Session 1');
await p.click('[data-a=preview]');T(N('players get the switch too'),await on()==='Newest first');await pick('Oldest first');T(N('and back again'),await L()==='Session 1,Session 2,Session 3');
T(N('it fits'),await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
await p.goto(U+'#w-camp02');await p.waitForTimeout(100);T(N('no switch for a single session'),!await p.$('[data-a=sesord]')&&await L()==='Session 1');
T(N('no errors'),!e.length||(console.log(e),0));await c.close()}
await b.close()})().catch(e=>{console.log('FAIL',e.message);process.exit(1)})
