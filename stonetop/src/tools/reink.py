import cv2,numpy as np,sys
rng=np.random.default_rng(11)
def smooth(p,n=40):
    p=np.array(p,float);t=np.linspace(0,1,n);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];d/=d[-1]
    if len(p)>2:
        c=[np.polyfit(d,p[:,k],min(3,len(p)-1)) for k in(0,1)];return np.stack([np.polyval(c[0],t),np.polyval(c[1],t)],1)
    return np.stack([np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])],1)
def stroke(im,p,w,taper=.6,val=0):
    """one pen line: wobbles, swells in the middle and thins at the ends"""
    n=len(p);t=np.linspace(0,1,n);ww=w*(1-taper*np.abs(2*t-1)**1.6)*(1+.18*np.sin(t*rng.uniform(4,12)+rng.uniform(0,6)))
    q=p+np.stack([np.convolve(rng.normal(0,1,n),np.ones(7)/7,'same'),np.convolve(rng.normal(0,1,n),np.ones(7)/7,'same')],1)*w*.28
    for a,b,k in zip(q[:-1],q[1:],ww):cv2.line(im,tuple(int(v*16) for v in a),tuple(int(v*16) for v in b),val,max(1,int(round(k))),cv2.LINE_AA,4)
def loosen(src,keep,erase=None,extra=None,S=2,out='o.png',light=.24,dens=1.25):
    g=cv2.imread(src,0);H,W=g.shape;g=cv2.resize(g,(W*S,H*S),interpolation=cv2.INTER_CUBIC)
    ink=(g<120).astype(np.uint8)
    # lines that were meant as drawing are thick or long; the even hatching is thin
    k=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
    bold=cv2.morphologyEx(ink,cv2.MORPH_OPEN,k(int(2.1*S)));bold=cv2.dilate(bold,k(1));bold&=ink;bold=cv2.morphologyEx(bold,cv2.MORPH_CLOSE,k(3*S))&cv2.dilate(ink,k(1))
    nb,lab,st,_=cv2.connectedComponentsWithStats(bold,connectivity=8);bold=np.isin(lab,np.where(st[:,4]>90*S*S)[0][1:] if st[0,4]>0 else []).astype(np.uint8)
    fig0=cv2.erode(cv2.morphologyEx(ink,cv2.MORPH_CLOSE,k(9*S)),k(1*S))
    solid=cv2.morphologyEx(ink,cv2.MORPH_OPEN,k(int(5*S)))           # really black places
    hat=((ink>0)&(cv2.dilate(bold,k(2))==0)).astype(np.float32);free=((cv2.dilate(bold,k(2))==0)&(fig0>0)).astype(np.float32)
    B=lambda a,r:cv2.GaussianBlur(a,(0,0),r*S)
    tone=B(hat,8)/np.maximum(B(free,8),.04);tone=np.clip(tone,0,1)
    mean=B(tone*fig0,55)/np.maximum(B(fig0.astype(np.float32),55),.05)
    tone=np.clip(.30+1.5*(tone-mean)+.62*(mean-.30),0,1);tone=np.maximum(tone,B(solid.astype(np.float32),5)*.9)
    K=np.zeros_like(ink)
    for p in keep:cv2.fillPoly(K,[(np.array(p)*S).astype(np.int32)],1)
    Ks=cv2.GaussianBlur(K.astype(np.float32),(0,0),5*S)
    if erase is not None:
        E=np.zeros_like(ink);
        for p in erase:cv2.fillPoly(E,[(np.array(p)*S).astype(np.int32)],1)
        bold[E>0]=0;t8=(np.clip(tone,0,1)*255).astype(np.uint8);tone=cv2.inpaint(t8,E,9,cv2.INPAINT_TELEA).astype(np.float32)/255
        tone[E>0]=np.minimum(tone[E>0],.36)
    fig=cv2.morphologyEx(ink,cv2.MORPH_CLOSE,k(9*S));fig=cv2.erode(fig,k(4*S))
    im=np.where(bold>0,0,255).astype(np.uint8);im=cv2.GaussianBlur(im,(0,0),.8*S);im=np.where(im<128,0,255).astype(np.uint8)
    # new shading: fewer, longer, uneven strokes, only where it is properly dark
    gx=cv2.GaussianBlur(cv2.Sobel(tone,cv2.CV_32F,1,0,ksize=5),(0,0),14*S);gy=cv2.GaussianBlur(cv2.Sobel(tone,cv2.CV_32F,0,1,ksize=5),(0,0),14*S)
    step=int(11*S/dens)
    for y in range(0,H*S,step):
        for x in range(0,W*S,step):
            X=int(x+rng.uniform(-.6,.6)*step);Y=int(y+rng.uniform(-.6,.6)*step)
            if not(0<=X<W*S and 0<=Y<H*S) or not fig[Y,X] or Ks[Y,X]>.5:continue
            t=tone[Y,X]
            if t<light or rng.random()>(t-light)/.40+.05:continue
            a=np.deg2rad(-60+(22 if rng.random()<.12 else 0)+rng.normal(0,6)+10*np.sin(X/(160*S))+12*np.sin(Y/(210*S)+1));L=S*rng.uniform(16,42)*(0.75+t);dx,dy=np.cos(a),np.sin(a);bend=rng.normal(0,.10)*L
            p=np.array([[X-dx*L/2,Y-dy*L/2],[X-dy*bend,Y+dx*bend],[X+dx*L/2,Y+dy*L/2]]);p=smooth(p,18)
            ix=np.clip(p.astype(int),0,[W*S-1,H*S-1]);ok=fig[ix[:,1],ix[:,0]]>0
            if ok.sum()<8:continue
            stroke(im,p[ok],S*rng.uniform(.95,1.75),.75)
    if extra:extra(im,S)
    a=np.clip((Ks-.35)/.3,0,1);orig=np.clip((g.astype(np.float32)-70)*255/95,0,255);res=orig*a+im*(1-a)
    res=cv2.resize(res.astype(np.uint8),(W,H),interpolation=cv2.INTER_AREA);cv2.imwrite(out,res);return res
if __name__=='__main__':
    D=sys.argv[1]
    # python3 reink.py picture.png out.png   (lists of polygons to leave as drawn, such as face and hands, go in `keep`)
    keep=[[tuple(map(float,q.split(','))) for q in p.split()] for p in sys.argv[3:]]
    loosen(D,keep or [[(0,0),(1,0),(1,1)]],out=sys.argv[2])
