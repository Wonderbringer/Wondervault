/* Accounts and shared saving, through Firebase. Does nothing until config.js is filled in.
   What each person may read or change is enforced by firestore.rules on the server, not here. */
const cloud=FIREBASE&&(()=>{
const V='13.5.1',at=n=>import(`https://www.gstatic.com/firebasejs/${V}/firebase-${n}.js`),TYPES=['campaigns','characters','wiki'];
let A,F,auth,fs,subs=[],rows={},cb;
const person=u=>u&&{id:u.uid,name:u.displayName||(u.email||'').split('@')[0],email:u.email||''};
const unpack=s=>s.docs.map(d=>{const x=d.data();let o={};try{o=JSON.parse(x.json)}catch{}return[d.id,{...o,owner:x.owner,camp:x.camp}]});
const stop=()=>{subs.forEach(f=>f());subs=[];rows={}};
function listen(id){for(const t of TYPES){const c=F.collection(fs,t),on=(k,q)=>subs.push(F.onSnapshot(q,s=>{rows[k+t]=[k,t,unpack(s)];cb.rows(k,t,rows[k+t][2])},cb.error));
 on('open',F.query(c,F.where('secret','==',false)));on('secret',F.query(c,F.where('owner','==',id),F.where('secret','==',true)))}}
return{
async start(h){cb=h;const[a,b,c]=await Promise.all([at('app'),at('auth'),at('firestore')]);A=b;F=c;const app=a.initializeApp(FIREBASE);auth=A.getAuth(app);fs=F.getFirestore(app);F.getDoc(F.doc(fs,'cover','front')).then(d=>h.front(d.exists()?d.data():null)).catch(()=>{});A.onAuthStateChanged(auth,u=>{stop();cb.user(person(u));if(u)listen(u.uid)})},
google:()=>A.signInWithPopup(auth,new A.GoogleAuthProvider()),
email:(e,p)=>A.signInWithEmailAndPassword(auth,e,p),
async create(e,p,n){const r=await A.createUserWithEmailAndPassword(auth,e,p);await A.updateProfile(r.user,{displayName:n});cb.user(person(r.user))},
reset:e=>A.sendPasswordResetEmail(auth,e),out:()=>A.signOut(auth),
front:o=>{const b=F.writeBatch(fs),r=F.doc(fs,'cover','front');o?b.set(r,o):b.delete(r);return b.commit()},
/* the picture drop box; quiet when this person may not open it, or the newest rules aren't published yet */
pictures:f=>{subs.push(F.onSnapshot(F.query(F.collection(fs,'pictures')),s=>f(s.docs.map(d=>({...d.data(),id:d.id}))),()=>{}))},
again:()=>Object.values(rows).forEach(r=>cb.rows(...r)),
/* ops: {t,o} saves, {t,id} deletes; groups of 20 keep inside Firestore's per-request rule limits, campaigns first */
async write(ops){for(let i=0;i<ops.length;i+=20){const b=F.writeBatch(fs);for(const{t,o,id}of ops.slice(i,i+20)){if(!o){b.delete(F.doc(fs,t,id));continue}const{owner,priv,...rest}=o;b.set(F.doc(fs,t,o.id),{owner,secret:!!priv,camp:t==='campaigns'?'':o.camp||'',json:JSON.stringify(rest)})}await b.commit()}}
}})();
