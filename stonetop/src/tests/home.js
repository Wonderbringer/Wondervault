// The bar at the top of every page: Stonetop goes home, and the wiki button goes to the right campaign's wiki.
const A=process.env.APP;if(!A){console.log('Run tests/run.sh');process.exit(1)}
const {chromium}=require('playwright');const T=(n,v)=>console.log(v?'ok':'FAIL',n);(async()=>{const b=await chromium.launch();
for(const w of [1200,390]){const c=await b.newContext({viewport:{width:w,height:840}}),p=await c.newPage();p.setDefaultTimeout(5000);const e=[];p.on('pageerror',x=>e.push(x.message));const U='file://'+A+'/index.html',N=n=>w+' '+n;
const at=()=>new URL(p.url()).hash,wk=()=>p.$eval('.towiki',x=>x.textContent.replace('\u00a0',' ')).catch(()=>null),mk=async n=>{await p.goto(U+'#');await p.click('[data-a=cnew]');await p.fill('#cf-name',n);await p.click('[data-a=csave]');await p.waitForTimeout(100);return at().slice(3)};
await p.goto(U);T(N('no wiki button without a campaign'),await wk()===null);
const one=await mk('First table');T(N('one campaign: plain label, no list'),await wk()==='Wiki'&&!await p.$('.more'));
await p.goto(U+'#w-'+one);await p.evaluate(()=>scrollTo(0,3000));await p.waitForTimeout(100);
T(N('bar stays while scrolling'),await p.$eval('.brand',x=>{const r=x.getBoundingClientRect();return r.top>=0&&r.bottom<=56}));
T(N('search bar sits under it'),await p.$eval('.wbar',x=>Math.round(x.getBoundingClientRect().top))===56);
await p.screenshot({path:A+'/shots/home-scrolled-'+w+'.png'});
await p.click('.brand');await p.waitForTimeout(100);T(N('Stonetop goes home, at the top'),at()===''&&await p.evaluate(()=>scrollY)===0&&!!await p.$('.hero'));
const two=await mk('Second table with a very long name that goes on and on');T(N('names the campaign you are in'),/^Second table/.test(await wk()));
for(const h of ['','#characters','#build','#read-moves','#k-'+one,'#w-'+one,'#m-'+one]){await p.goto(U+(h||'#'));await p.waitForTimeout(60);T(N('fits and shows on '+(h.replace(one,'x')||'home')),await p.$eval('.brand',x=>x.offsetWidth>0)&&await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))}
await p.goto(U+'#characters');T(N('remembers the last campaign'),await wk()==='First table wiki');await p.reload();T(N('and after a reload'),await wk()==='First table wiki');
await p.click('.towiki');T(N('opens that wiki'),at()==='#w-'+one);await p.screenshot({path:A+'/shots/home-wiki-'+w+'.png'});await p.click('.brand');await p.waitForTimeout(100);await p.evaluate(()=>scrollTo(0,500));await p.click('.brand');T(N('at home it scrolls to the top'),await p.evaluate(()=>scrollY)===0);
await p.screenshot({path:A+'/shots/home-front-'+w+'.png'});await p.goto(U+'#characters');await p.click('.more');T(N('list shows both wikis'),await p.locator('#wklist button').count()===2&&await p.evaluate(()=>{const r=document.querySelector('#wklist').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth}));await p.screenshot({path:A+'/shots/home-list-'+w+'.png'});
await p.keyboard.press('Escape');T(N('Escape closes it'),!await p.$('#wklist'));await p.click('.more');await p.click('h1');T(N('a tap elsewhere closes it'),!await p.$('#wklist'));
await p.click('.more');await p.click('#wklist [data-n="w-'+two+'"]');await p.waitForTimeout(100);T(N('picking opens that wiki'),at()==='#w-'+two&&/^Second table/.test(await wk())&&!await p.$('#wklist'));
await p.evaluate(()=>{localStorage.removeItem('stonetop-lastcamp-v1')});await p.goto(U+'#');await p.evaluate(()=>{localStorage.removeItem('stonetop-lastcamp-v1')});await p.reload();T(N('no last campaign: just the list'),await wk()===null&&(await p.innerText('.more')).trim()==='Wikis');
T(N('no errors'),!e.length);await c.close()}
await b.close()})().catch(e=>{console.log('FAIL',e.message);process.exit(1)})
