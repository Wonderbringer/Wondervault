#!/usr/bin/env python3
"""Change the words and pictures in the keeper's campaigns, wikis and character sheets, straight on the live site.

  edit.py list [WORDS]                       campaigns and wiki entries, or only those that contain WORDS
  edit.py show "Mabel"                       everything written on one entry
  edit.py set "Mabel" role="The miller" note="First line"      n is the name; an empty value clears a field
  edit.py set "Mabel" age="16 to 18"          people only; numbers or words, as in age="elder"
  edit.py swap "Old words" "New words"       in every entry and campaign, whole words only, capitals matter
  edit.py picture "Mabel" mabel.png          or: nopicture "Mabel"
  edit.py add person "Mabel" role="The miller" [--hide]
  edit.py hide "Mabel"                       players can't see it; the keeper can, and can reveal it
  edit.py reveal "Mabel"                     to everyone in an open campaign, to its members in the others
  edit.py remove "Mabel"
  edit.py history                            what this tool changed, newest first
  edit.py undo ID                            put one change back

NOTHING IS SAVED WITHOUT --go. Run it without first, tell the keeper what will change, and add --go only once they said yes.
--camp "Name" picks a campaign when a name is in more than one. --kind campaign works on the campaign itself: set "Name" name="New name".
The keeper may be a player too: list counts hidden and sealed entries without naming them, unless --spoilers. Never
mention hidden, sealed or DM wiki material to the keeper unless they ask for it.
--kind character works on a character sheet, with list, show, set, picture, nopicture, remove and swap (name and notes).
On a sheet, set takes any field that show prints, as in hp=12, stats.STR=2 or items.0.n="Rope"; lists and groups as JSON.
Signs in like drop.py. firestore.rules lets this login into the keeper's own things only, and refuses any change that doesn't leave a copy of what was there before. Never paste what this prints into the public repository."""
import argparse,json,os,re,secrets,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from drop import STORE,ROOT,call,sign_in,shrink
API=f'{STORE}/v1/{ROOT}'
KINDS=['person','foe','place','thread','session','lore']
WORDS=dict(wiki=['n','say','age','role','tags','note','q','group','src'],campaigns=['name','gm','where','next'],characters=['name','pronouns','player','notes'])
EXTRA=dict(wiki=['from','base','mode','main'],campaigns=[],characters=[])
SAY=dict(n='name',say='how to say it',age='age',role='who they are',q='something they said',note='notes',gm='run by',img='picture',full='full picture',hid='hidden from players')

def pack(v):
    if isinstance(v,bool):return dict(booleanValue=v)
    if isinstance(v,int):return dict(integerValue=str(v))
    if isinstance(v,dict):return dict(mapValue=dict(fields={k:pack(x) for k,x in v.items()}))
    return dict(stringValue=v)
def unpack(v):
    (k,x),=v.items()
    return {a:unpack(b) for a,b in x.get('fields',{}).items()} if k=='mapValue' else int(x) if k=='integerValue' else x
fields=lambda d:{k:unpack(v) for k,v in d.get('fields',{}).items()}
plain=lambda s:re.sub(r'\s+',' ',re.sub(r'^the ','',s.strip(),flags=re.I).replace('\u2018',"'").replace('\u2019',"'")).lower()

class Site:
    def __init__(self):
        self.token=sign_in();self.keeper=fields(call('GET',API+'/cover/front?mask.fieldPaths=owner',token=self.token))['owner']
        self.camps=self.load('campaigns');self.wiki=self.load('wiki');self._sheets=None
    @property
    def sheets(self):
        if self._sheets is None:self._sheets=self.load('characters')
        return self._sheets
    def load(self,t):
        q=dict(structuredQuery={'from':[dict(collectionId=t)],'where':dict(fieldFilter=dict(field=dict(fieldPath='owner'),op='EQUAL',value=dict(stringValue=self.keeper)))})
        out={}
        for r in call('POST',API+':runQuery',q,self.token):
            if 'document' in r:
                raw=fields(r['document']);i=r['document']['name'].rsplit('/',1)[1];o=json.loads(raw['json'])
                if t=='campaigns' and o.get('art'):continue
                out[i]=dict(t=t,id=i,raw=raw,o=o)
        return out
    def where(self,x):return x['o'].get('name','') if x['t']=='campaigns' else 'no campaign' if not x['raw']['camp'] else self.camps.get(x['raw']['camp'],{}).get('o',{}).get('name','?')
    def camp(self,name):
        L=[c for c in self.camps.values() if plain(c['o'].get('name',''))==plain(name)]
        if len(L)!=1:sys.exit(f'{len(L)} campaigns are called "{name}".')
        return L[0]
    def everything(self,camp,kind=''):
        c=camp and self.camp(camp)
        return [x for x in (self.sheets.values() if kind=='character' else [*self.camps.values(),*self.wiki.values()]) if not c or x is c or x['raw'].get('camp')==c['id']]
    def one(self,name,camp,kind):
        L=[x for x in self.everything(camp,kind) if (kind=='campaign' if x['t']=='campaigns' else kind=='character' if x['t']=='characters' else kind in ('',x['o'].get('kind'))) and plain(title(x))==plain(name)]
        if len(L)==1:return L[0]
        sys.exit(f'Nothing saved is called "{name}". An entry that is only the book\'s has to be added first, with base= its id in bookwiki.js.' if not L else
            f'"{name}" is in {len(L)} places. Add --camp or --kind: '+', '.join(f'{x["o"].get("kind","campaign")} in {self.where(x)}' for x in L))
    def commit(self,writes):call('POST',API+':commit',dict(writes=writes),self.token)
    def put(self,t,i,d,new=None):
        w=dict(update=dict(name=f'{ROOT}/{t}/{i}',fields={k:pack(v) for k,v in d.items()}))
        if new is not None:w['currentDocument']=dict(exists=not new)
        return w
    def copy(self,x,i,why):return self.put('undo',i,dict(t=x['t'],id=x['id'],was=x['raw'],at=int(time.time()*1000),why=why[:300]))
    def shows(self,t,o,raw):
        """whether the members of a members-only campaign may load this, as showsTo() in app.js has it"""
        c=self.camps.get(raw.get('camp'))
        return bool(t!='campaigns' and c and c['raw']['secret'] and raw['secret'] and not c['o'].get('dm') and not (o.get('hid') or o.get('seal') or o.get('mode')=='hide'))
    def change(self,x,o,why,secret=None):
        i=secrets.token_hex(6);d={**x['raw'],'json':json.dumps(o,ensure_ascii=False,separators=(',',':')),'edit':i}
        if secret is not None:d['secret']=secret
        shows=self.shows(x['t'],o,d)
        if shows or 'shown' in d:d['shown']=shows
        self.commit([self.copy(x,i,why),self.put(x['t'],x['id'],d,False)]);return i
    def remove(self,x,why):
        i='gone-'+x['id'];self.commit([self.copy(x,i,why),dict(delete=f'{ROOT}/{x["t"]}/{x["id"]}',currentDocument=dict(exists=True))]);return i

title=lambda x:x['o'].get('n' if x['t']=='wiki' else 'name','')
def brief(v):return '(nothing)' if v in ('',None) else '(a picture)' if isinstance(v,str) and v.startswith('data:') else str(v)
def diff(a,b):
    for k in dict.fromkeys([*a,*b]):
        if a.get(k)!=b.get(k):print(f'  {SAY.get(k,k)}\n    before: {brief(a.get(k))}\n    after:  {brief(b.get(k))}')

def sheet(o,L):
    """set fields of a character sheet that are already there, keeping each one's kind"""
    o=json.loads(json.dumps(o))
    for p in L:
        k,eq,v=p.partition('=');*way,last=k.split('.');at=o
        try:
            for w in way:at=at[int(w) if isinstance(at,list) else w]
            last=int(last) if isinstance(at,list) else last;old=at[last]
            if k in ('id','v','camp','book','owner','img','full') or not eq:raise KeyError
            new=v if isinstance(old,str) else json.loads(v)
            number=lambda x:isinstance(x,(int,float)) and not isinstance(x,bool)
            if type(new)!=type(old) and not (number(old) and number(new)):raise ValueError
        except (KeyError,IndexError,TypeError,ValueError):sys.exit(f'"{p}" doesn\'t fit this sheet. Look at it with show first.')
        at[last]=new
    if not o['name'].strip():sys.exit('A name can\'t be empty.')
    return o

def pairs(t,L):
    out={}
    for p in L:
        k,eq,v=p.partition('=')
        if not eq or k not in WORDS[t]+EXTRA[t]:sys.exit(f'"{p}" should look like field=words, with one of: '+', '.join(WORDS[t]+EXTRA[t]))
        out[k]=(1 if v else 0) if k=='main' else v
    if not out.get('n' if t=='wiki' else 'name','x').strip():sys.exit('A name can\'t be empty.')
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);s=p.add_subparsers(dest='do',required=True)
    def cmd(n,*args):
        a=s.add_parser(n)
        for x in args:a.add_argument(x,**(dict(nargs='*') if x=='pairs' else dict(nargs='?',default='') if x=='words' else {}))
        a.add_argument('--camp',default='');a.add_argument('--kind',default='',choices=['campaign','character',*KINDS,'']);a.add_argument('--go',action='store_true');return a
    cmd('list','words').add_argument('--spoilers',action='store_true');cmd('show','name');cmd('set','name','pairs');cmd('swap','old','new');cmd('picture','name','file');cmd('nopicture','name')
    cmd('add','what','name','pairs').add_argument('--hide',action='store_true');cmd('hide','name');cmd('reveal','name');cmd('remove','name');cmd('history');cmd('undo','id')
    o=p.parse_args();S=Site();done=lambda i:print('Saved. To put it back: edit.py undo '+i+' --go') if o.go else None
    def finish():
        if not o.go:print('\nNothing was saved. Once the keeper has said yes, run it again with --go.')
    if o.do=='list' and o.kind=='character':
        for x in S.everything(o.camp,'character'):print(f'{title(x)} ({S.where(x)})')
        return
    if o.do=='list':
        for c in S.camps.values():
            if o.camp and c is not S.camp(o.camp):continue
            L=[x for x in S.wiki.values() if x['raw']['camp']==c['id'] and o.words.lower() in ' '.join(str(x['o'].get(k,'')) for k in WORDS['wiki']).lower()]
            print(f'{title(c)} (campaign{", members only" if c["raw"]["secret"] else ""}{", the DM wiki" if c["o"].get("dm") else ""}): {len(L)} entries')
            if c['o'].get('dm') and not (o.camp or o.words):print('  not listed; use --camp to see it');continue
            shut=[x for x in L if x['o'].get('hid') or x['o'].get('seal') or x['o'].get('mode')=='hide']
            if shut and not o.spoilers:print(f'  {len(shut)} hidden, not named');L=[x for x in L if x not in shut]
            for x in sorted(L,key=lambda x:(x['o']['kind'],title(x))):print(f'  {x["o"]["kind"]:8}{title(x)}{"  [hidden]" if x["o"].get("hid") else ""}{"  [picture]" if x["o"].get("img") else ""}')
        return
    if o.do=='history':
        L=[(d['name'].rsplit('/',1)[1],fields(d)) for d in every(S,'undo')]
        for i,d in sorted(L,key=lambda x:-x[1]['at']):print(time.strftime('%Y-%m-%d %H:%M UTC',time.gmtime(d['at']/1000)),i,d['why'],sep='  ')
        if not L:print('Nothing has been changed yet.')
        return
    if o.do=='undo':
        u=fields(call('GET',f'{API}/undo/{o.id}',token=S.token));was=u['was'];x={'campaigns':S.camps,'wiki':S.wiki}.get(u['t'],None if u['t']!='characters' else S.sheets).get(u['id']);old=json.loads(was['json'])
        if o.id.startswith('gone-'):
            if x:sys.exit('That entry is already back.')
            print('Put back:',old.get('n') or old.get('name'))
            if o.go:S.commit([S.put(u['t'],u['id'],{k:v for k,v in was.items() if k!='edit'},True)]);print('Saved.')
            return finish()
        if not x:sys.exit('That entry has been removed since. Undo the removal first.')
        if x['raw'].get('edit')!=o.id:sys.exit('It has been changed again since, so undoing this would lose the newer change. Use set instead.')
        print(title(x),'in',S.where(x));diff(x['o'],old)
        if o.go:done(S.change(x,old,'Undid: '+u['why'][:280],was['secret']))
        return finish()
    if o.do=='swap':
        if not o.old.strip():sys.exit('Say which words to replace.')
        pat=re.compile(r'(?<!\w)'+re.escape(o.old)+r'(?!\w)');n=0
        for x in S.everything(o.camp,o.kind):
            if x['t']=='campaigns' and x['o'].get('dm') or not o.camp and S.camps.get(x['raw'].get('camp'),{}).get('o',{}).get('dm'):continue
            b={k:pat.sub(lambda m:o.new,v) if k in WORDS[x['t']] and isinstance(v,str) else v for k,v in x['o'].items()}
            if b==x['o']:continue
            n+=1;print(f'{title(x)} ({S.where(x)})');diff(x['o'],b)
            if o.go:done(S.change(x,b,f'{title(x)}: "{o.old}" became "{o.new}"'))
        print(f'{n} places.');return finish()
    if o.do=='add':
        if o.what not in KINDS:sys.exit('Add one of: '+', '.join(KINDS))
        L=[c for c in S.camps.values() if not c['o'].get('dm')];c=S.camp(o.camp) if o.camp else L[0] if len(L)==1 else sys.exit('Say which campaign with --camp.')
        if any(x['raw']['camp']==c['id'] and x['o']['kind']==o.what and plain(title(x))==plain(o.name) for x in S.wiki.values()):sys.exit('There is one by that name already.')
        i=secrets.token_hex(6);w=dict(id=i,kind=o.what,**{'n':o.name,'say':'','role':'','group':'Townsfolk' if o.what=='person' else '','note':'','q':'','tags':'',**pairs('wiki',o.pairs)})
        if w.get('age') and o.what!='person':sys.exit('Only people have an age.')
        if o.what=='session':w['o']=1+sum(x['raw']['camp']==c['id'] and x['o']['kind']=='session' for x in S.wiki.values())
        if o.hide:w['hid']=1
        print('New',o.what,'in',title(c)+(', hidden from players' if o.hide else ''));diff({},{k:v for k,v in w.items() if v and k in WORDS['wiki']+EXTRA['wiki']})
        d=dict(owner=S.keeper,secret=bool(c['raw']['secret'] or o.hide),camp=c['id'],json=json.dumps(w,ensure_ascii=False,separators=(',',':')))
        if S.shows('wiki',w,d):d['shown']=True
        if o.go:S.commit([S.put('wiki',i,d,True)]);print('Saved.')
        return finish()
    x=S.one(o.name,o.camp,o.kind);a=x['o'];t=x['t'];b=dict(a);secret=None;why=title(x)+': '
    if o.do=='show':
        print(title(x),'in',S.where(x))
        if t=='characters':
            for k,v in a.items():print(f'{k}: {brief(v) if isinstance(v,str) else json.dumps(v,ensure_ascii=False)}')
            return
        for k in [*WORDS[t],*EXTRA[t],'img','full','hid']:
            if a.get(k):print(f'\n{SAY.get(k,k)} [{k}]\n{brief(a[k])}')
        return
    if t=='campaigns' and o.do!='set':sys.exit('This only works on wiki entries.')
    if t=='characters' and o.do in ('hide','reveal'):sys.exit('A sheet follows its campaign, so it can\'t be hidden or revealed alone.')
    if o.do=='remove':
        print('Remove',title(x),'from',S.where(x)+('. The book\'s own version will show again; to leave it out, set mode=hide' if a.get('base') else ''))
        if o.go:done(S.remove(x,'Removed '+title(x)))
        return finish()
    if o.do=='set':
        if t=='wiki' and dict(x.split('=',1) for x in o.pairs if '=' in x).get('mode')=='hide' and not S.camps[x['raw']['camp']]['raw']['secret']:sys.exit('Visitors could still read what is written there. The keeper can leave a page of the book out on the site, under "Change for this campaign".')
        if t=='wiki' and a['kind']!='person' and any(p.startswith('age=') for p in o.pairs):sys.exit('Only people have an age.')
        b=sheet(a,o.pairs) if t=='characters' else {**b,**pairs(t,o.pairs)};why+='changed '+', '.join(SAY.get(k,k) for k in b if b[k]!=a.get(k))
    if o.do=='picture':b['img'],b['full']=shrink(o.file);why+='new picture'
    if o.do=='nopicture':b['img']='';b.pop('full',None);why+='took the picture away'
    if o.do=='hide':b['hid']=1;secret=True;why+='hidden from players'
    if o.do=='reveal':
        c=S.camps[x['raw']['camp']]
        if c['o'].get('dm'):sys.exit('The DM wiki is its owner\'s alone, so there is nobody to reveal it to.')
        b.pop('hid',None);secret=c['raw']['secret'];why+='revealed to players'
    if a==b:print('It already says that. Nothing to change.');return
    print(title(x),'in',S.where(x));diff(a,b)
    if o.go:done(S.change(x,b,why,secret))
    finish()

def every(S,t):
    page='';out=[]
    while True:
        r=call('GET',f'{API}/{t}?pageSize=50'+(f'&pageToken={page}' if page else ''),token=S.token);out+=r.get('documents',[]);page=r.get('nextPageToken')
        if not page:return out
if __name__=='__main__':main()
