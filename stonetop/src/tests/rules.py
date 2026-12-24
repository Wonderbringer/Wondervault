#!/usr/bin/env python3
"""Runs firestore.rules in Google's own Firestore emulator, and the tools against it. Never touches the real project.
  python3 rules.py cloud-firestore-emulator.jar      needs Java and Pillow
The jar: https://storage.googleapis.com/firebase-preview-drop/emulator/cloud-firestore-emulator-v1.19.8.jar"""
import base64,http.server,json,os,subprocess,sys,tempfile,threading,time,urllib.error,urllib.request
H=os.path.dirname(os.path.abspath(__file__));T=os.path.join(H,'..','tools');sys.path.insert(0,T)
PORT,AP=8127,8128;os.environ.update(STONETOP_STORE_URL=f'http://127.0.0.1:{PORT}',STONETOP_AUTH_URL=f'http://127.0.0.1:{AP}',STONETOP_PICTURES_PASSWORD='practice')
import drop,edit
bad=[]
def ok(n,v):
    print('ok  ' if v else 'FAIL',n)
    if not v:bad.append(n)
b64=lambda o:base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
def token(uid,email):
    n=int(time.time());return b64(dict(alg='none',typ='JWT'))+'.'+b64(dict(sub=uid,user_id=uid,email=email,iss='https://securetoken.google.com/'+drop.conf('projectId'),aud=drop.conf('projectId'),iat=n,exp=n+3600,auth_time=n,firebase=dict(sign_in_provider='password',identities={})))+'.'
HELP,KEEP,FRI=token('helper',drop.EMAIL),token('keeper','k@x.com'),token('friend','f@x.com')
class Auth(http.server.BaseHTTPRequestHandler):
    def do_POST(s):b=json.dumps(dict(idToken=HELP)).encode();s.send_response(200);s.end_headers();s.wfile.write(b)
    def log_message(*a):pass
threading.Thread(target=http.server.HTTPServer(('127.0.0.1',AP),Auth).serve_forever,daemon=True).start()
def req(m,path,body=None,tok='owner'):
    r=urllib.request.Request(f'http://127.0.0.1:{PORT}{path}',method=m,data=body and json.dumps(body).encode(),headers={'Content-Type':'application/json',**({'Authorization':'Bearer '+tok} if tok else {})})
    try:
        with urllib.request.urlopen(r) as x:return x.status,json.loads(x.read() or b'{}')
    except urllib.error.HTTPError as e:return e.code,e.read().decode()
D='/v1/'+drop.ROOT;w=edit.Site.put
def commit(tok,*W):return req('POST',D+':commit',dict(writes=list(W)),tok)[0]==200
def can(tok,p):return req('GET',f'{D}/{p}',None,tok)[0]==200
def raw(p):
    c,x=req('GET',f'{D}/{p}');return edit.fields(x) if c==200 else None
def doc(o,owner='keeper',camp='',secret=False):return dict(owner=owner,secret=secret,camp=camp,json=json.dumps(o))
def tool(*a):
    r=subprocess.run([sys.executable,os.path.join(T,'edit.py'),*a],capture_output=True,text=True);return r.returncode,r.stdout+r.stderr
E=subprocess.Popen(['java','-jar',sys.argv[1],'--host','127.0.0.1','--port',str(PORT)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    for _ in range(60):
        try:urllib.request.urlopen(f'http://127.0.0.1:{PORT}/').read();break
        except urllib.error.URLError:time.sleep(.5)
    c,x=req('PUT',f"/emulator/v1/projects/{drop.conf('projectId')}:securityRules",dict(rules=dict(files=[dict(name='r',content=open(os.path.join(H,'..','..','firestore.rules')).read())])));ok('rules are accepted '+str(x),c==200)
    P=lambda i,n,camp,**k:dict(dict(id=i,kind='person',n=n,camp=camp,say='',role='',note='',q='',tags='',group=''),**k)
    seed={'cover/front':dict(owner='keeper',img='data:x'),'campaigns/open1':doc(dict(id='open1',name='Open table')),'campaigns/sec1':doc(dict(id='sec1',name='Secret table'),secret=True),
     'campaigns/fr1':doc(dict(id='fr1',name='Friend table'),'friend'),'campaigns/frs':doc(dict(id='frs',name='Friend secret'),'friend','',True),
     'wiki/wa':doc(P('wa','Mabel','sec1',role='A cat',note='Mabel sleeps. Mabelline does not.'),camp='sec1',secret=True),'wiki/wb':doc(P('wb','Rowan','sec1',note='Feeds Mabel.'),camp='sec1',secret=True),
     'wiki/wc':doc(P('wc','Corin','open1'),camp='open1'),'wiki/wf':doc(P('wf','Theirs','fr1'),'friend','fr1'),'characters/cf':doc(dict(id='cf',name='Their hero'),'friend','open1'),'characters/c1':doc(dict(id='c1',name='Hero',notes='Likes tea',player='K',pronouns='',hp=9,stats=dict(STR=1),items=[dict(n='Rope',w=1)])),'characters/c2':doc(dict(id='c2',name='Hidden hero'),secret=True,camp='sec1')}
    ok('seeded',commit('owner',*[w(None,*k.split('/'),v) for k,v in seed.items()]))
    # what Claude's login can open
    for p,v in {'wiki/wa':1,'wiki/wc':1,'campaigns/sec1':1,'cover/front':1,'campaigns/fr1':0,'campaigns/frs':0,'wiki/wf':0,'characters/cf':0,'characters/c1':1,'characters/c2':1}.items():ok(f'helper {"reads" if v else "can not read"} {p}',can(HELP,p)==bool(v))
    q=lambda t,f,v:req('POST',D+':runQuery',dict(structuredQuery={'from':[dict(collectionId=t)],'where':dict(fieldFilter=dict(field=dict(fieldPath=f),op='EQUAL',value=edit.pack(v)))}),HELP)[0]==200
    ok('helper lists only the keeper\'s',q('wiki','owner','keeper') and not q('wiki','owner','friend') and not q('wiki','secret',False) and q('characters','owner','keeper') and not q('characters','owner','friend') and not q('characters','secret',False))
    # changes need an honest copy
    A=raw('wiki/wa');u=lambda was,i='wa',t='wiki':dict(t=t,id=i,was=was,at=1,why='x');N={**A,'json':'{"new":1}','edit':'e1'}
    ok('no change without a copy',not commit(HELP,w(None,'wiki','wa',N)));ok('no change with a false copy',not commit(HELP,w(None,'undo','e1',u({**A,'json':'{}'})),w(None,'wiki','wa',N)))
    ok('no change with a copy of something else',not commit(HELP,w(None,'undo','e1',u(raw('wiki/wb'),'wb')),w(None,'wiki','wa',N)))
    for n,x in dict(owner=dict(owner='helper'),camp=dict(camp='open1'),reveal=dict(secret=False),extra=dict(z='1')).items():ok('can not change '+n,not commit(HELP,w(None,'undo','e1',u(A)),w(None,'wiki','wa',{**N,**x})))
    S=raw('campaigns/sec1');ok('can not reveal a campaign',not commit(HELP,w(None,'undo','e1',u(S,'sec1','campaigns')),w(None,'campaigns','sec1',{**S,'secret':False,'edit':'e1'})))
    O=raw('campaigns/open1');ok('can not hide a campaign',not commit(HELP,w(None,'undo','e1',u(O,'open1','campaigns')),w(None,'campaigns','open1',{**O,'secret':True,'edit':'e1'})))
    F=raw('wiki/wf');ok('friend\'s entry is safe',not commit(HELP,w(None,'undo','e1',u(F,'wf')),w(None,'wiki','wf',{**F,'json':'{}','edit':'e1'})))
    ok('no plain delete',not commit(HELP,dict(delete=drop.ROOT+'/wiki/wa')) and not commit(HELP,dict(delete=drop.ROOT+'/campaigns/open1')));ok('a new campaign is the keeper\'s',commit(HELP,w(None,'campaigns','n1',doc(dict(id='n1',name='N'),'keeper'))) and not commit(HELP,w(None,'campaigns','n2',doc(dict(id='n2'),'helper'))));commit('owner',dict(delete=drop.ROOT+'/campaigns/n1'))
    C=raw('characters/c1');CF=raw('characters/cf');ok('no sheet change without a copy',not commit(HELP,w(None,'characters','c1',{**C,'json':'{}','edit':'e1'})) and not commit(HELP,dict(delete=drop.ROOT+'/characters/c1')))
    ok('friend\'s sheet is safe, even in the keeper\'s campaign',not commit(HELP,w(None,'undo','e1',u(CF,'cf','characters')),w(None,'characters','cf',{**CF,'json':'{}','edit':'e1'})) and not commit(HELP,w(None,'undo','gone-cf',u(CF,'cf','characters')),dict(delete=drop.ROOT+'/characters/cf')) and not commit(HELP,w(None,'characters','n1',doc(dict(id='n1'),'friend'))))
    ok('no open sheet in a secret campaign, or in a friend\'s',not commit(HELP,w(None,'characters','n1',doc(dict(id='n1'),camp='sec1'))) and not commit(HELP,w(None,'characters','n1',doc(dict(id='n1'),camp='fr1'))))
    H=raw('characters/c2');ok('can not open up a secret sheet',not commit(HELP,w(None,'undo','e1',u(H,'c2','characters')),w(None,'characters','c2',{**H,'secret':False,'edit':'e1'})))
    ok('no cover',not commit(HELP,w(None,'cover','front',dict(owner='keeper',img='y'))))
    ok('no open entry in a secret campaign',not commit(HELP,w(None,'wiki','n1',doc(P('n1','X','sec1'),camp='sec1'))));ok('no entry for a friend',not commit(HELP,w(None,'wiki','n1',doc(P('n1','X','fr1'),'friend','fr1'))) and not commit(HELP,w(None,'wiki','n1',doc(P('n1','X','fr1'),camp='fr1'))))
    # the tool
    before=raw('wiki/wa');c,t=tool('set','mabel','role=A grey cat');ok('practice run saves nothing',c==0 and 'A cat' in t and 'Nothing was saved' in t and raw('wiki/wa')==before)
    c,t=tool('set','mabel','role=A grey cat','--go');now=json.loads(raw('wiki/wa')['json']);ok('set',now['role']=='A grey cat' and now['note']==json.loads(before['json'])['note'] and raw('wiki/wa')['secret'] is True and raw('wiki/wa')['owner']=='keeper');uid=t.split('undo ')[1].split()[0]
    ok('Claude can not touch the copy',not commit(HELP,dict(delete=f'{drop.ROOT}/undo/{uid}')) and not commit(HELP,w(None,'undo',uid,u(raw('wiki/wa')))));ok('friend can not read copies',not can(FRI,'undo/'+uid) and not can(None,'undo/'+uid) and can(KEEP,'undo/'+uid))
    ok('undo',tool('undo',uid,'--go')[0]==0 and json.loads(raw('wiki/wa')['json'])==json.loads(before['json']))
    c,t=tool('swap','Mabel','Maud','--camp','Secret table','--go');wa=json.loads(raw('wiki/wa')['json']);ok('swap',wa['n']=='Maud' and wa['note']=='Maud sleeps. Mabelline does not.' and json.loads(raw('wiki/wb')['json'])['note']=='Feeds Maud.' and '2 places' in t)
    ok('old undo refuses to lose newer words',tool('undo',uid,'--go')[0]!=0)
    ok('campaign name',tool('set','Secret table','name=New name','--kind','campaign','--go')[0]==0 and json.loads(raw('campaigns/sec1')['json'])['name']=='New name' and raw('campaigns/sec1')['secret'])
    x=raw('wiki/wb');ok('remove',tool('remove','Rowan','--go')[0]==0 and raw('wiki/wb') is None);ok('put back',tool('undo','gone-wb','--go')[0]==0 and raw('wiki/wb')['json']==x['json'] and raw('wiki/wb')['secret'])
    ok('remove twice',tool('set','Rowan','q=Hm','--go')[0]==0 and tool('remove','Rowan','--go')[0]==0 and tool('undo','gone-wb','--go')[0]==0 and json.loads(raw('wiki/wb')['json'])['q']=='Hm')
    ok('friend sees Corin',can(FRI,'wiki/wc'));ok('hide',tool('hide','Corin','--go')[0]==0 and raw('wiki/wc')['secret'] and not can(FRI,'wiki/wc') and can(KEEP,'wiki/wc'))
    ok('reveal',tool('reveal','Corin','--go')[0]==0 and not raw('wiki/wc')['secret'] and can(FRI,'wiki/wc') and tool('hide','Corin','--go')[0]==0);ok('no reveal in a secret campaign',tool('reveal','Rowan','--go')[0]!=0)
    j=lambda:json.loads(raw('characters/c1')['json']);k=['--kind','character','--go'];c,t=tool('set','Hero','hp=12','stats.STR=2','items.0.n=Long rope','notes=Likes cake',*k);ok('sheet set',c==0 and j()=={**json.loads(C['json']),'hp':12,'stats':{'STR':2},'items':[{'n':'Long rope','w':1}],'notes':'Likes cake'})
    ok('sheet undo',tool('undo',t.split('undo ')[1].split()[0],'--go')[0]==0 and j()==json.loads(C['json']));ok('sheet refuses nonsense',all(tool('set','Hero',x,*k)[0]!=0 for x in('hp=lots','luck=3','id=zz','camp=zz','items=3','stats.LUCK=1','name= ')) and j()==json.loads(C['json']))
    ok('friend\'s sheet is not listed',tool('list','--kind','character')[1].count('ero')==2 and 'Their' not in tool('list','--kind','character')[1])
    ok('sheet removed and back',tool('remove','Hero',*k)[0]==0 and raw('characters/c1') is None and tool('undo','gone-c1','--go')[0]==0 and j()==json.loads(C['json']))
    ok('list keeps hidden names back','Corin' not in tool('list')[1] and 'Corin' in tool('list','--spoilers')[1])
    ok('add',tool('add','person','Zed','role=New','--camp','New name','--go')[0]==0 and tool('add','place','Mill','--camp','Open table','--go')[0]==0);z=[x for x in edit.Site().wiki.values() if edit.title(x) in('Zed','Mill')];ok('added right',sorted((edit.title(x),x['raw']['secret'],x['raw']['owner']) for x in z)==[('Mill',False,'keeper'),('Zed',True,'keeper')])
    from PIL import Image
    f=tempfile.mktemp('.png');Image.new('RGB',(300,600),'gray').save(f);ok('picture',tool('picture','Zed',f,'--go')[0]==0 and all(json.loads(raw('wiki/'+z['id'])['json'])[k].startswith('data:image/jpeg') for z in z if edit.title(z)=='Zed' for k in('img','full')))
    c,t=tool('history');ok('sheet picture',tool('picture','Hero',f,*k)[0]==0 and j()['img'].startswith('data:image/jpeg') and j()['hp']==9 and tool('nopicture','Hero',*k)[0]==0 and j()['img']=='');ok('history',c==0 and 'Removed Rowan' in t and 'Maud' in t);ok('list and show',tool('list')[0]==0 and 'Hero' not in tool('list')[1] and 'grey' not in tool('show','Maud')[1]);ok('unknown name',tool('set','Nobody','role=x','--go')[0]!=0)
    # everyone else as before
    X=raw('wiki/wa');ok('keeper edits and deletes',commit(KEEP,w(None,'wiki','wa',{k:v for k,v in X.items() if k!='edit'})) and commit(KEEP,dict(delete=drop.ROOT+'/wiki/wb')));ok('friend can not',not can(FRI,'wiki/wa') and not commit(FRI,w(None,'wiki','wa',X)) and can(FRI,'campaigns/open1') and commit(FRI,w(None,'wiki','wf',F)))
    # visitors, who aren't signed in: the keeper's open things, to read and nothing else
    commit('owner',w(None,'wiki','v1',doc(P('v1','Shown','open1'),camp='open1')),w(None,'wiki','v2',doc(P('v2','Kept back','open1',hid=1),camp='open1',secret=True)),w(None,'campaigns','dm1',doc(dict(id='dm1',dm=1),secret=True)),w(None,'wiki','v3',doc(P('v3','For the DM','dm1'),camp='dm1',secret=True)),w(None,'campaigns','frs',doc(dict(id='frs'),'friend','',True)),w(None,'pictures','p0',dict(name='X',camp='',img='x',full='x',at=1)))
    for p,v in {'cover/front':1,'campaigns/open1':1,'wiki/v1':1,'wiki/v2':0,'campaigns/dm1':0,'wiki/v3':0,'campaigns/sec1':0,'characters/c2':0,'characters/c1':1,'campaigns/fr1':0,'campaigns/frs':0,'wiki/wf':0,'characters/cf':0,'pictures/p0':0,'undo/'+uid:0}.items():ok(f'visitor {"reads" if v else "can not read"} {p}',raw(p) is not None and can(None,p)==bool(v))
    def lists(t,**f):
        c,x=req('POST',D+':runQuery',dict(structuredQuery={'from':[dict(collectionId=t)],**(dict(where=dict(compositeFilter=dict(op='AND',filters=[dict(fieldFilter=dict(field=dict(fieldPath=k),op='EQUAL',value=edit.pack(v))) for k,v in f.items()]))) if f else {})}),None)
        return sorted(r['document']['name'].rsplit('/',1)[1] for r in x if 'document' in r) if c==200 else None
    ok('visitor lists only open things',all(raw(f'{t}/{i}')['secret'] is False and raw(f'{t}/{i}')['owner']=='keeper' for t in('campaigns','wiki','characters') for i in lists(t,secret=False,owner='keeper')) and 'v1' in lists('wiki',secret=False,owner='keeper') and 'v2' not in lists('wiki',secret=False,owner='keeper'))
    ok('visitor can not ask for more',all(lists(t,**f) is None for t in('campaigns','wiki','characters') for f in({},dict(secret=False),dict(owner='keeper'),dict(secret=True,owner='keeper'),dict(secret=False,owner='friend'))) and all(lists(t) is None for t in('undo','pictures','cover')))
    V=raw('wiki/v1');ok('visitor changes nothing',not any([commit(None,w(None,'wiki','v1',{**V,'json':'{}'})),commit(None,dict(delete=drop.ROOT+'/wiki/v1')),commit(None,w(None,'wiki','v9',V)),commit(None,w(None,'campaigns','v9',doc(dict(id='v9')))),commit(None,w(None,'characters','v9',doc(dict(id='v9')))),commit(None,w(None,'cover','front',dict(owner='keeper',img='y'))),commit(None,w(None,'undo','v9',u(V,'v1'))),commit(None,w(None,'pictures','v9',dict(name='X',camp='',img='data:image/jpeg;base64,AA',full='data:image/jpeg;base64,AA',at=1)))]))
    # the keeper reads everything, whoever owns it, and changes only their own; nobody else gains anything
    commit('owner',w(None,'wiki','fs1',doc(P('fs1','Theirs too','frs'),'friend','frs',True)),w(None,'wiki','fh1',doc(P('fh1','Hidden by a friend','fr1',hid=1),'friend','fr1',True)),w(None,'characters','fs2',doc(dict(id='fs2',name='Shy'),'friend','',True)))
    secrets=['campaigns/frs','wiki/fs1','wiki/fh1','characters/fs2'];OTH=token('other','o@x.com');NEAR=token('near','k@x.com')
    ok('keeper reads a friend\'s secret things',all(can(KEEP,p) for p in secrets));ok('nobody else does',not any(can(t,p) for t in(OTH,NEAR,HELP,None) for p in secrets) and all(can(FRI,p) for p in secrets) and not can(FRI,'campaigns/sec1') and not can(FRI,'characters/c2'))
    sec=lambda t,tok,**f:req('POST',D+':runQuery',dict(structuredQuery={'from':[dict(collectionId=t)],'where':dict(fieldFilter=dict(field=dict(fieldPath='secret'),op='EQUAL',value=edit.pack(True)))}),tok)
    ok('only the keeper can list secret things',all(sec(t,KEEP)[0]==200 and all(sec(t,k)[0]!=200 for k in(FRI,OTH,NEAR,HELP,None)) for t in('campaigns','wiki','characters')) and 'fs1' in json.dumps(sec('wiki',KEEP)[1]))
    ok('keeper can not change a friend\'s things',not any([commit(KEEP,w(None,*p.split('/'),raw(p))) for p in[*secrets,'campaigns/fr1','wiki/wf']]+[commit(KEEP,dict(delete=drop.ROOT+'/'+p)) for p in[*secrets,'campaigns/fr1','wiki/wf']]))
    ok('nobody can take over as keeper',not commit(KEEP,dict(delete=drop.ROOT+'/cover/front')) and not any(commit(t,w(None,'cover','front',dict(owner=o,img='x'))) for t,o in((FRI,'friend'),(OTH,'other'),(HELP,'helper'),(None,'x'),(KEEP,'friend'))) and commit(KEEP,w(None,'cover','front',dict(owner='keeper',img=''))) and commit(KEEP,w(None,'cover','front',dict(owner='keeper',img='data:x'))))
    commit('owner',*[dict(delete=drop.ROOT+'/'+p) for p in(*secrets[1:],'pictures/p0','wiki/v1','wiki/v2','wiki/v3','campaigns/dm1')])
    pic=dict(name='Maud',camp='',img='data:image/jpeg;base64,AA',full='data:image/jpeg;base64,AA',at=1);ok('drop box still works',commit(HELP,w(None,'pictures','p1',pic)) and can(KEEP,'pictures/p1') and not can(FRI,'pictures/p1') and not commit(KEEP,w(None,'pictures','p2',pic)) and commit(KEEP,dict(delete=drop.ROOT+'/pictures/p1')))
finally:E.terminate()
print('\nEverything passed.' if not bad else f'\n{len(bad)} failed: '+'; '.join(bad));sys.exit(bool(bad))
