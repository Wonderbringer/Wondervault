"""Made-up campaign files for the tests. Nothing here comes from anyone's real game."""
import json,sys,struct,zlib,base64,os
o=sys.argv[1];os.makedirs(o,exist_ok=True)
w,h=300,500
raw=b''.join(b'\0'+bytes((40 if (x//20+y//20)%2 else 235) for x in range(w)) for y in range(h))
ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
png=b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,0,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b'')
open(o+'/picture.png','wb').write(png)
P='data:image/png;base64,'+base64.b64encode(png).decode();Q=P[:-8]+P[-8:]
def dump(n,**k):json.dump({'campaigns':[],'characters':[],'wiki':[],**k},open(f'{o}/{n}.json','w'),ensure_ascii=False)
ent=lambda i,k,n,**x:dict(id=f'w{i:03d}',camp='tessacamp',kind=k,n=n,note='A long enough note about '+n+'.',role='Someone in the village',q='A line they said.',group='Townsfolk',o=i,priv=1,**x)
people=['Enid','Mabel','Rowan','Corin','Sabel','Old Hugh']+['Neighbour %d'%i for i in range(1,15)]
W=[ent(i,'person',n) for i,n in enumerate(people)]
W+=[ent(30+i,'place','Spot %d'%i) for i in range(1,20)]+[ent(60+i,'foe','Beast %d'%i) for i in range(1,5)]+[ent(70+i,'thread','Question %d'%i) for i in range(1,9)]+[ent(80+i,'session','Session %d'%i) for i in range(1,6)]
C=dict(id='tessacamp',file='tessa',name='Tessa\u2019s story',gm='Someone',priv=1)
H=dict(id='tessa001',camp='tessacamp',book='wouldbe_hero',name='Tessa',bg='Impetuous Youth',hp=16,max=16,level=3,xp=11,notes='Some notes worth keeping.',stats=dict(STR=0,DEX=0,INT=-1,WIS=0,CON=0,CHA=1),img=P,full=P,moves=[dict(b='wouldbe_hero',n=n) for n in('Anger Is a Gift','Speak Truth to Power','Potential for Greatness','I Get Knocked Down','Better Part of Valor','Up With People')])
dump('Tessa campaign',campaigns=[C],characters=[H],wiki=W)
face=lambda n,**x:dict(id='u'+n.replace(' ',''),camp='tessacamp',kind='person',n=n,img=P,**x)
dump('Tessa update 4',update=1,campaigns=[{**C,'rev':4}],patch=dict(characters=[dict(id='tessa001',camp='tessacamp',book='wouldbe_hero',name='Tessa',img=P,full=P+'')],wiki=[face('Enid',full=P,main=1)]+[face(n) for n in people[1:7]]))
icons={k:P for k in 'blessed fox heavy judge lightbearer marshal ranger seeker wouldbe_hero'.split()}
png2=P.replace('image/png','image/webp')
dump('Stonetop artwork',campaigns=[dict(id='artx2',name='Picture',art=2,maps=[dict(img=png2,n='',pins=[])]),dict(id='artx3',name='Icons',art=3,maps=[],icons=icons)])
D=[dict(id='dm%03d'%i,camp='dmwiki',kind='foe',n='Broodfather' if i==0 else 'Creature %d'%i,group='Woods',role='Beast (Book II, p%d)'%i,note='HP 5',priv=1,o=i,**({'from':'book'}),**({'seal':1} if i%3==1 else {})) for i in range(60)]
dump('dmwiki',campaigns=[dict(id='dmwiki',name='DM wiki',priv=1,dm=1)],wiki=D)
