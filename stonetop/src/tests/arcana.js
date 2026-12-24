// Who sees the backs of the arcana, with the real rules (see real.js). Everything here is made up, and no back is printed.
const T=(n,v)=>console.log(v?'ok':'FAIL',n);
(async()=>{const who=(uid,n)=>[uid,{uid,email:uid+'@example.com',displayName:n,made:new Date(Date.now()-9e8).toUTCString()}];
const R=await require('./real.js')(Object.fromEntries([who('sam','Sam'),who('fern','Fern'),who('lee','Lee')])),{db,open,U}=R,W=(p,t=600)=>p.waitForTimeout(t),go=async(p,h,t=500)=>{await p.goto(U+'#'+h);await W(p,t)},shot=(p,n,o={})=>p.screenshot({path:process.env.APP+'/shots/a-'+n+'.png',...o});
const put=(t,id,owner,secret,o,camp='',x={})=>db.put(t+'/'+id,{owner,secret,camp,json:JSON.stringify({id,camp,...o}),...x}),hero=(id,o,n,camp,sec=false,x={})=>put('characters',id,o,sec,{v:2,book:'fox',name:n,player:n,bg:'',stats:{STR:1,DEX:0,INT:1,WIS:2,CON:0,CHA:-1},moves:[],level:1,hp:16,max:16,armor:0,xp:0,arc:['J1']},camp,x);
await db.put('cover/front',{owner:'sam',img:''});
await put('campaigns','ferns1','fern',true,{name:'Harvest Moon',gm:'Fern',list:1});await hero('leehero','lee','Osric','ferns1',true,{shown:true});await db.put('seats/lee',{in:['ferns1'],by:'ferns1'});
await put('campaigns','sams1','sam',false,{name:'The Long Winter',gm:'Sam'});await hero('samhero','sam','Bryn','sams1');
const f=await open('fern'),l=await open('lee'),s=await open('sam'),v=await open('');await W(f,1500);
/* one line from each back, to look for on every page */
const X=await f.evaluate(()=>{const flat=s=>s.replace(/[*_~]/g,'').slice(0,60);return ARCANA.map(x=>({line:flat(x.b.filter(b=>b.t&&b.k!=='H').map(b=>b.t).sort((a,b)=>b.length-a.length)[0]||''),front:flat(x.f.map(b=>b.t||'').join(' '))+x.f.map(b=>(b.t||'').replace(/[*_~]/g,'')).join(' ')})).filter(x=>x.line.length>30&&!x.front.includes(x.line))});
const plain=p=>p.evaluate(()=>document.querySelector('#app').textContent),leaks=async p=>{const t=await plain(p);return X.filter(x=>t.includes(x.line)).length};
T('there are backs to look for ('+X.length+')',X.length>70);
for(const[n,p]of[['visitor',v],['player',l],['game master',f],['site owner',s]]){await go(p,'read-arcana');T(n+': handouts show fronts and no back',(await p.$$('#al .arc')).length===82&&await leaks(p)===0&&!await p.$('[data-a=turn]'))}
await f.fill('#aq','sword');T('searching the handouts shows no back',await leaks(f)===0);
await go(f,'w-ferns1');T('the game master has every back in their wiki',await leaks(f)===X.length&&(await f.$$('#gl details')).length===82);await f.$eval('#wk-arcana',x=>x.scrollIntoView());await shot(f,'wiki');
await go(l,'w-ferns1');T('a player\u2019s wiki has none',!await l.$('#wk-arcana')&&await leaks(l)===0);await go(l,'c-leehero');T('nor their sheet',await leaks(l)===0&&/stays hidden until your GM/.test(await plain(l)));
await go(f,'k-ferns1');await f.click('[data-a=preview]');await go(f,'w-ferns1');T('nor the preview',!await f.$('#wk-arcana'));await go(f,'');await go(f,'w-ferns1');
await f.fill('#gq','zzzz');T('search',/No arcanum matches/.test(await plain(f)));await f.fill('#gq','');await f.click('[data-o=gJ1] summary');await f.click('[data-a=showback][data-n="J1|leehero"]');await W(f,1500);
T('shown to one player',JSON.parse((await db.get('characters/leehero')).json).arcb?.[0]==='J1'&&await leaks(l)<=1&&/The back:/.test(await plain(l)));await l.$eval('[data-o=aJ1]',x=>{x.open=true;x.scrollIntoView()});await shot(l,'sheet');
await f.click('[data-a=showback][data-n="J1|leehero"]');await W(f,1500);T('and hidden again',!/The back:/.test(await plain(l)));
await go(s,'w-sams1');T('covered where you run it and play in it',await leaks(s)===0&&!!await s.$('#wk-arcana [data-a=bare]'));await s.$eval('#wk-arcana',x=>x.scrollIntoView());await shot(s,'covered');
await s.click('#wk-arcana [data-a=bare]');T('asks first',await leaks(s)===0);await s.click('#wk-arcana [data-a=bare]');T('uncovered',await leaks(s)===X.length);await s.click('#wk-arcana [data-a=bare]');T('covered again',await leaks(s)===0);
await s.click('.viewbtn');await W(s,900);await go(s,'w-ferns1');T('God view has no backs of somebody else\u2019s campaign',await leaks(s)===0);
for(const w of[320,390]){const p=await open('fern',{width:w,height:844});await go(p,'w-ferns1',900);T(w+' fits',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));if(w===390){await p.$eval('#wk-arcana',x=>x.scrollIntoView());await shot(p,'phone')}await p.close()}
T('no errors '+R.errs.join('; '),!R.errs.length);await R.end();process.exit(0)})().catch(e=>{console.log('FAIL',e.stack);process.exit(1)});
