#!/usr/bin/env python3
"""Leave portraits in the site's picture drop box, for the site's keeper to put into the wiki with one tap.

  drop.py send "Owain" owain.png ["Saran" saran.png ...] [--camp "Siwan's story"]
  drop.py list
  drop.py remove "Owain"

Signs in as the picture login, whose password comes from STONETOP_PICTURES_PASSWORD. Keep that password in the
environment's settings, never in this public repository. edit.py changes the wiki directly, once the keeper has said yes; this is
for pictures the keeper would rather look at first.
Sending a name again replaces the picture that is waiting under it. Needs Pillow."""
import argparse,base64,hashlib,io,json,os,re,sys,time,urllib.error,urllib.parse,urllib.request
EMAIL='pictures@wonderstoneworkshop.com'
CONF=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','config.js')).read()
conf=lambda k:re.search(k+r':\s*"([^"]+)"',CONF).group(1)
AUTH=os.environ.get('STONETOP_AUTH_URL','https://identitytoolkit.googleapis.com')
STORE=os.environ.get('STONETOP_STORE_URL','https://firestore.googleapis.com')
ROOT=f"projects/{conf('projectId')}/databases/(default)/documents"
DOCS=f'{STORE}/v1/{ROOT}/pictures'

def call(method,url,body=None,token=None):
    h={'Content-Type':'application/json'}
    if token:h['Authorization']='Bearer '+token
    r=urllib.request.Request(url,method=method,headers=h,data=None if body is None else json.dumps(body).encode())
    try:
        with urllib.request.urlopen(r,timeout=60) as x:return json.loads(x.read() or b'{}')
    except urllib.error.HTTPError as e:
        try:why=json.loads(e.read())['error']['message']
        except Exception:why=e.reason
        sys.exit(f'The server said no ({e.code}): {why}')

def sign_in():
    pw=os.environ.get('STONETOP_PICTURES_PASSWORD')
    if not pw:sys.exit('STONETOP_PICTURES_PASSWORD is not set in this environment.')
    return call('POST',f"{AUTH}/v1/accounts:signInWithPassword?key={conf('apiKey')}",dict(email=EMAIL,password=pw,returnSecureToken=True))['idToken']

def jpeg(im,size,q):
    from PIL import Image
    b=io.BytesIO();im.resize(size,Image.LANCZOS).save(b,'JPEG',quality=q)
    return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()

def shrink(path):
    """the same crop and sizes as the wiki's own upload, in app.js"""
    from PIL import Image,ImageOps
    im=ImageOps.exif_transpose(Image.open(path)).convert('RGBA')
    im=Image.alpha_composite(Image.new('RGBA',im.size,'white'),im).convert('RGB');w,h=im.size
    sq=min(w,h)*(.6 if h>w*1.25 else 1);x=(w-sq)/2;z=min(1,640/w,1000/h)
    return jpeg(im.crop((round(x),0,round(x+sq),round(sq))),(480,480),85),jpeg(im,(round(w*z),round(h*z)),80)

ident=lambda name,camp:'p'+hashlib.sha256(f'{camp}|{name}'.lower().encode()).hexdigest()[:20]

def waiting(token):
    out,page=[],''
    while True:
        q=[('mask.fieldPaths','name'),('mask.fieldPaths','camp'),('mask.fieldPaths','at'),('pageSize','100')]+([('pageToken',page)] if page else [])
        r=call('GET',DOCS+'?'+urllib.parse.urlencode(q),token=token)
        out+=[(d['name'].rsplit('/',1)[1],d['fields']['name']['stringValue'],d['fields']['camp']['stringValue']) for d in r.get('documents',[])]
        page=r.get('nextPageToken')
        if not page:return out

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);s=p.add_subparsers(dest='do',required=True)
    a=s.add_parser('send');a.add_argument('pairs',nargs='+',metavar='NAME FILE');a.add_argument('--camp',default='')
    s.add_parser('list');a=s.add_parser('remove');a.add_argument('name');o=p.parse_args()
    if o.do=='send':
        if len(o.pairs)%2:p.error('give a name and a file for each picture')
        ready=[(n,*shrink(f)) for n,f in zip(o.pairs[::2],o.pairs[1::2])];token=sign_in()
        for n,img,full in ready:
            f=dict(name=dict(stringValue=n),camp=dict(stringValue=o.camp),img=dict(stringValue=img),full=dict(stringValue=full),at=dict(integerValue=str(int(time.time()*1000))))
            call('PATCH',f'{DOCS}/{ident(n,o.camp)}',dict(fields=f),token);print('Waiting for the keeper:',n)
        return
    token=sign_in();L=waiting(token)
    if o.do=='list':
        print('\n'.join(n+(f' ({c})' if c else '') for _,n,c in L) or 'The drop box is empty.');return
    hit=[i for i,n,_ in L if n.lower()==o.name.lower()]
    if not hit:sys.exit('Nothing is waiting under that name.')
    for i in hit:call('DELETE',f'{DOCS}/{i}',token=token)
    print('Taken back:',o.name)
if __name__=='__main__':main()
