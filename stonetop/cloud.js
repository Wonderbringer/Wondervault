/* Accounts and shared saving, through Firebase. Does nothing until config.js is filled in.
   What each person may read or change is enforced by firestore.rules on the server, not here. */
const cloud=FIREBASE&&(()=>{
const V='13.5.1',at=n=>import(`https://www.gstatic.com/firebasejs/${V}/firebase-${n}.js`),TYPES=['campaigns','characters','wiki'];
let A,F,auth,fs,subs=[],rows={},tables={},me='',cb;
const person=u=>u&&{id:u.uid,name:u.displayName||(u.email||'').split('@')[0],email:u.email||'',since:u.metadata?.creationTime||'',how:u.providerData?.some(p=>p.providerId==='password')?'password':'google'};
const unpack=s=>s.docs.map(d=>{const x=d.data();let o={};try{o=JSON.parse(x.json)}catch{}return[d.id,{...o,owner:x.owner,camp:x.camp,shown:!!x.shown}]});
const stop=()=>{subs.forEach(f=>f());subs=[];rows={};for(const c in tables)tables[c].off();tables={}};
const quiet=()=>{},D=(t,i)=>F.doc(fs,t,i),bare=s=>s.docs.map(d=>({...d.data(),id:d.id}));
/* the campaigns you are in, other than your own. Each has its own small set of listeners, dropped when you leave or are taken out */
const pour=()=>{for(const t of TYPES){rows['shared'+t]=['shared',t,Object.values(tables).flatMap(x=>x[t]||[]).filter(r=>r[1].owner!==me)];cb.rows(...rows['shared'+t])}};
function sit(ids){for(const c in tables)if(!ids.includes(c)){tables[c].off();delete tables[c]}
 for(const c of ids){if(tables[c])continue;const x=tables[c]={},L=[];x.off=()=>L.forEach(f=>f());const got=(t,r)=>{if(tables[c]!==x)return;x[t]=r;pour()};
  /* an open campaign is loaded with the open things already, and your own wiki with yours */
  L.push(F.onSnapshot(D('campaigns',c),s=>{const d=s.exists()&&s.data();got('campaigns',d&&d.secret?unpack({docs:[s]}):[]);if(!d||!d.secret||L.length>1||tables[c]!==x)return;
   for(const t of d.owner===me?['characters']:['characters','wiki'])L.push(F.onSnapshot(F.query(F.collection(fs,t),F.where('camp','==',c),F.where('shown','==',true)),s=>got(t,unpack(s)),()=>got(t,[])))},()=>got('campaigns',[])))}
 pour()}
/* a line in the owner's list of accounts: who you are and when you were last here. Written on arriving, then once a minute while the page is in view */
let beat=0;
let queue=Promise.resolve();const here=u=>queue=queue.then(()=>arrive(u));
async function arrive(u){if(!u.email||!fs)return;const now=F.serverTimestamp(),p=person(u),line={name:p.name.slice(0,200),email:u.email,how:p.how,seen:now},put=o=>{const b=F.writeBatch(fs);b.set(D('people',u.uid),o,{merge:true});return b.commit()};clearInterval(beat);
 try{const d=await F.getDoc(D('people',u.uid)),was=d.exists()?d.data():null,made=new Date(p.since);if(me!==u.uid)return;await put({...line,...(was?{}:{since:p.since&&made<Date.now()-6e4?F.Timestamp.fromDate(made):now}),...(was&&Date.now()-was.seen.toMillis()<18e5?{}:{on:now})});clearInterval(beat);
  if(me===u.uid)beat=setInterval(()=>{if(document.visibilityState==='visible')put(line).catch(quiet)},6e4)}catch{}}
function listen(id){subs.push(()=>clearInterval(beat));
 subs.push(F.onSnapshot(D('blocked',id),s=>cb.blocked(s.exists()),quiet));
 subs.push(F.onSnapshot(D('seats',id),s=>{const L=s.exists()?s.data().in:[];cb.seats(L);sit(L)},()=>cb.seats(null)));
 const joins={},ask=k=>F.onSnapshot(F.query(F.collection(fs,'joins'),F.where(k,'==',id)),s=>{joins[k]=bare(s);cb.joins([...(joins.uid||[]),...(joins.gm||[])])},quiet);subs.push(ask('uid'),ask('gm'));
 subs.push(F.onSnapshot(F.query(F.collection(fs,'doors'),F.where('listed','==',true)),s=>cb.doors(bare(s)),quiet));
for(const t of TYPES){const c=F.collection(fs,t),on=(k,q)=>subs.push(F.onSnapshot(q,s=>{rows[k+t]=[k,t,unpack(s)];cb.rows(k,t,rows[k+t][2])},cb.error));
 on('open',F.query(c,F.where('secret','==',false)));on('secret',F.query(c,F.where('owner','==',id),F.where('secret','==',true)))}}
/* a visitor: only the open things of whoever looks after the site, and nothing at all until the newest rules are published */
function visit(owner){let live=true;const no=()=>{if(live){live=false;stop();cb.visit(false)}},slow=setTimeout(()=>cb.visit(false),8000);subs.push(()=>{live=false;clearTimeout(slow)});
 for(const t of TYPES)subs.push(F.onSnapshot(F.query(F.collection(fs,t),F.where('secret','==',false),F.where('owner','==',owner)),s=>{if(!live)return;rows['open'+t]=['open',t,unpack(s)];cb.rows(...rows['open'+t]);if(t==='campaigns'){clearTimeout(slow);cb.visit(true)}},no))}
return{
async start(h){cb=h;const[a,b,c]=await Promise.all([at('app'),at('auth'),at('firestore')]);A=b;F=c;const app=a.initializeApp(FIREBASE);auth=A.getAuth(app);fs=F.getFirestore(app);const front=F.getDoc(F.doc(fs,'cover','front')).then(d=>d.exists()?d.data():null);front.then(h.front).catch(()=>{});let now=0;A.onAuthStateChanged(auth,u=>{stop();const n=++now;me=u?.uid||'';cb.user(person(u));if(u){listen(u.uid);here(u)}else front.catch(()=>null).then(o=>{if(n!==now)return;if(o)visit(o.owner);else cb.visit(false)})})},
google:()=>A.signInWithPopup(auth,new A.GoogleAuthProvider()),
email:(e,p)=>A.signInWithEmailAndPassword(auth,e,p),
async create(e,p,n){const r=await A.createUserWithEmailAndPassword(auth,e,p);await A.updateProfile(r.user,{displayName:n});cb.user(person(r.user));here(r.user)},
reset:e=>A.sendPasswordResetEmail(auth,e),out:()=>A.signOut(auth),
/* never deleted, only emptied: whoever owns this record looks after the site */
front:o=>{const b=F.writeBatch(fs);b.set(F.doc(fs,'cover','front'),o);return b.commit()},
/* everyone's secret things, for whoever looks after the site; quiet when the rules say no */
everything(id){for(const t of TYPES)subs.push(F.onSnapshot(F.query(F.collection(fs,t),F.where('secret','==',true)),s=>{rows['theirs'+t]=['theirs',t,unpack(s).filter(r=>r[1].owner!==id)];cb.rows(...rows['theirs'+t])},()=>{}))},
/* the list of accounts, for whoever looks after the site: who they are, which campaigns they are in, and who is blocked */
accounts:f=>{for(const t of['people','seats','blocked'])subs.push(F.onSnapshot(F.collection(fs,t),s=>f(t,bare(s).map(x=>({...x,...Object.fromEntries(['since','on','seen','at'].filter(k=>x[k]?.toMillis).map(k=>[k,x[k].toMillis()]))}))),()=>f(t,null)))},
block:(id,on)=>{const b=F.writeBatch(fs);on?b.set(D('blocked',id),{at:F.serverTimestamp()}):b.delete(D('blocked',id));return b.commit()},
stop,
/* a campaign's members. A seat is what lets someone read a campaign; the note beside it says who asked, and what was answered */
seat(c,uid,on,note){const b=F.writeBatch(fs);b.set(D('seats',uid),{in:on?F.arrayUnion(c):F.arrayRemove(c),by:c},{merge:true});const j=D('joins',c+'_'+uid);if(note==='new')b.set(j,{camp:c,gm:me,uid,name:on,state:'in',at:F.serverTimestamp()});else if(note==='in')b.set(j,{state:'in'},{merge:true});else if(note==='gone')b.delete(j);return b.commit()},
ask(c,gm,name){const b=F.writeBatch(fs);b.set(D('joins',c+'_'+me),{camp:c,gm,uid:me,name:name.slice(0,200),state:'asked',at:F.serverTimestamp()});return b.commit()},
answer(c,uid,no){const b=F.writeBatch(fs),j=D('joins',c+'_'+uid);no?b.set(j,{state:'no'},{merge:true}):b.delete(j);return b.commit()},
/* what a campaign's link shows to someone who isn't in it */
door:c=>F.getDoc(D('doors',c)).then(d=>d.exists()?{...d.data(),id:c}:null),
setDoor(c,o){const b=F.writeBatch(fs);o?b.set(D('doors',c),{owner:me,name:o.name.slice(0,200),gm:o.gm.slice(0,200),listed:o.listed}):b.delete(D('doors',c));return b.commit()},
/* the picture drop box; quiet when this person may not open it, or the newest rules aren't published yet */
pictures:f=>{subs.push(F.onSnapshot(F.query(F.collection(fs,'pictures')),s=>f(s.docs.map(d=>({...d.data(),id:d.id}))),()=>{}))},
again:()=>Object.values(rows).forEach(r=>cb.rows(...r)),
/* ops: {t,o} saves, {t,id} deletes; groups of 20 keep inside Firestore's per-request rule limits, campaigns first */
async write(ops){const camps=Object.fromEntries(ops.filter(x=>x.o&&x.t==='campaigns').map(x=>[x.o.id,x.o]));for(let i=0;i<ops.length;i+=20){const b=F.writeBatch(fs);for(const{t,o,id}of ops.slice(i,i+20)){if(!o){b.delete(F.doc(fs,t,id));continue}const{owner,priv,shown,...rest}=o;b.set(F.doc(fs,t,o.id),{owner,secret:!!priv,...(cb.shown(t,o,camps)?{shown:true}:{}),camp:t==='campaigns'?'':o.camp||'',json:JSON.stringify(rest)})}await b.commit()}}
}})();
