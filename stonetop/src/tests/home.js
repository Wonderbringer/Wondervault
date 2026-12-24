// The bar at the top of every page: one line of links, folded into a menu on narrow screens, and the page that lists the wikis.
const A=process.env.APP;if(!A){console.log('Run tests/run.sh');process.exit(1)}
const {chromium}=require('playwright');const T=(n,v)=>console.log(v?'ok':'FAIL',n);(async()=>{const b=await chromium.launch();
for(const w of [1200,821,820,390,320]){const c=await b.newContext({viewport:{width:w,height:840}}),p=await c.newPage();p.setDefaultTimeout(5000);const e=[];p.on('pageerror',x=>e.push(x.message));const U='file://'+A+'/index.html',N=n=>w+' '+n,W=t=>p.waitForTimeout(t);
const at=()=>new URL(p.url()).hash,mk=async n=>{await p.goto(U+'#');await p.click('[data-a=cnew]');await p.fill('#cf-name',n);await p.click('[data-a=csave]');await W(100);return at().slice(3)};
const here=()=>p.$$eval('.topbar [aria-current]',x=>x.map(y=>y.textContent).join()),link=async n=>{if(w<=820)await p.click('.fold');await p.click(`.topnav button:text-is("${n}")`);await W(150)};
await p.goto(U+'#wikis');T(N('no wikis yet'),/No wikis yet/.test(await p.innerText('.sheet')));
const one=await mk('First table'),two=await mk('Second table with a very long name that goes on and on');
await p.goto(U+'#w-'+one);await W(100);const line=()=>p.$eval('.wbar',x=>{const s=getComputedStyle(x,'::after');return s.content==='none'?0:parseFloat(s.width)});
T(N('no line under the wiki bar at the top of the page'),await line()===0);T(N('add buttons clear the line below them'),await p.$$eval('.part>.row',L=>L.length>3&&L.every(x=>x.nextElementSibling.getBoundingClientRect().top-x.getBoundingClientRect().bottom>=8)));
await p.evaluate(()=>scrollTo(0,3000));await W(100);T(N('a line across the page once it sticks'),await line()>=w&&await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await p.screenshot({path:A+'/shots/home-stuck-'+w+'.png'});await p.fill('#wq','stone');await W(100);T(N('the line stays while searching'),await line()>=w);await p.fill('#wq','');await p.evaluate(()=>scrollTo(0,0));await W(100);T(N('and goes away at the top'),await line()===0);await p.evaluate(()=>scrollTo(0,3000));await W(100);
{const lines=()=>p.$$eval('.topbar,.wbar',L=>L.filter(x=>getComputedStyle(x,'::after').content!=='none').map(x=>x.className.split(' ')[0]).join()),to=async y=>{await p.evaluate(y=>scrollTo(0,y),y);await W(80);return lines()};
const turn=await p.evaluate(()=>{scrollTo(0,0);const b=document.querySelector('.wbar');return b.getBoundingClientRect().top-parseFloat(getComputedStyle(b).top)});
T(N('no line under the menu at the top'),await to(0)==='');T(N('menu line once scrolled'),await to(20)==='topbar'&&await to(Math.floor(turn)-3)==='topbar');T(N('one line, under the wiki bar, once that sticks'),await to(Math.ceil(turn)+3)==='wbar');T(N('and back again'),await to(20)==='topbar'&&await to(0)==='');
await p.goto(U+'#read-moves');await W(100);T(N('the same on other pages'),await to(0)===''&&await to(300)==='topbar'&&await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await p.screenshot({path:A+'/shots/home-menuline-'+w+'.png'});
await p.setViewportSize({width:w,height:440});T(N('no line when a short screen lets the menu go'),await to(300)==='');await p.setViewportSize({width:w,height:840});await p.goto(U+'#w-'+one);await W(100);await to(3000)}
T(N('bar stays while scrolling'),await p.$eval('.brand',x=>{const r=x.getBoundingClientRect();return r.top>=0&&r.bottom<=56}));
T(N('search bar sits under it'),await p.$eval('.wbar',x=>Math.round(x.getBoundingClientRect().top))===56);
await p.click('.brand');await W(100);T(N('Stonetop goes home, at the top'),at()===''&&await p.evaluate(()=>scrollY)===0&&!!await p.$('.hero'));
await p.evaluate(()=>scrollTo(0,500));await p.click('.brand');T(N('at home it scrolls to the top'),await p.evaluate(()=>scrollY)===0);
for(const[h,m]of[['','Campaigns'],['#wikis','Wiki'],['#characters','Characters'],['#build','Character builder'],['#read-moves','Handouts'],['#k-'+one,'Campaigns'],['#w-'+one,'Wiki'],['#m-'+one,'Campaigns']]){await p.goto(U+(h||'#'));await W(60);const n=h.replace(one,'x')||'home';
 T(N('fits on '+n),await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));T(N('marks where you are on '+n),await here()===m);
 T(N('one line on '+n),await p.$$eval('.topbar button',x=>{const v=x.filter(y=>y.offsetWidth).map(y=>y.getBoundingClientRect()).sort((a,b)=>a.left-b.left);return v.length>=3&&v.every((r,i)=>r.top>=0&&r.bottom<=56&&r.right<=innerWidth&&(!i||r.left>=v[i-1].right-1))}))}
for(const[n,h]of[['Characters','#characters'],['Character builder','#build'],['Handouts','#read-setting'],['Campaigns','']]){await link(n);T(N(n+' opens'),at()===h&&!await p.$('.topnav.open'))}
T(N('Campaigns brings up the list'),await p.$eval('#camps h2',x=>{const r=x.getBoundingClientRect();return r.top>=56&&r.bottom<innerHeight}));
if(w<=820){await p.goto(U+'#characters');await p.click('.fold');T(N('folded links are big enough and on screen'),await p.$$eval('.topnav button',x=>x.length===4&&x.every(y=>{const r=y.getBoundingClientRect();return r.height>=44&&r.left>=0&&r.right<=innerWidth})));await p.screenshot({path:A+'/shots/home-menu-'+w+'.png'});await p.keyboard.press('Escape');T(N('Escape closes it'),!await p.isVisible('.topnav'));await p.click('.fold');await p.mouse.click(8,700);T(N('a tap elsewhere closes it'),!await p.isVisible('.topnav'))}
T(N('Wiki never folds away'),await p.isVisible('.towiki'));await p.click('.towiki');await W(100);T(N('Wiki lists every wiki'),at()==='#wikis'&&(await p.$$('.shelf')).length===2&&await p.textContent('h1')==='Wiki by campaign');await p.screenshot({path:A+'/shots/home-wikis-'+w+'.png'});
await p.click('.shelf[data-n="w-'+two+'"]');await W(100);T(N('picking opens that wiki'),at()==='#w-'+two);await p.click('button:text-is("All wikis")');await W(100);T(N('and back to the list'),at()==='#wikis');
T(N('no errors'),!e.length);await c.close()}
await b.close()})().catch(e=>{console.log('FAIL',e.message);process.exit(1)})
