# Builds models/skater.glb: a smooth-skinned skater made from the CC0 MakeHuman base body
# (via kriogenx0/modelhub zombies/blood-night/Walker.glb, rigged on the CC0 Mesh2Motion skeleton).
# Only the body geometry, skin weights and skeleton are reused. Everything you see on it is made here:
# the skin, face, hair and eye textures, and the tee, work pants and beanie, which are new shells
# grown from the body surface and painted in code.
#   python3 tools/build_skater.py <path to modelhub>/zombies/blood-night/Walker.glb models/skater.glb && python3 tools/embed_skater.py
import sys,io,json,struct,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,__import__('os').path.dirname(__file__))
import glb

SRC=sys.argv[1] if len(sys.argv)>1 else '../modelhub/zombies/blood-night/Walker.glb'
OUT=sys.argv[2] if len(sys.argv)>2 else 'models/skater.glb'
j,acc=glb.load(SRC)
pr=j['meshes'][0]['primitives']
def prim(p):
    a=p['attributes'];return dict(P=acc(a['POSITION']).astype(np.float32),N=acc(a['NORMAL']).astype(np.float32),UV=acc(a['TEXCOORD_0']).astype(np.float32),
        J=acc(a['JOINTS_0']).astype(np.uint8),W=acc(a['WEIGHTS_0']).astype(np.float32),I=acc(p['indices']).astype(np.uint32).reshape(-1,3))
body=prim(pr[0]);eyes=prim(pr[1])
P,N=body['P'],body['N']
x,y,z=P[:,0],P[:,1],P[:,2];ax=np.abs(x)
sm=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
def weld():
    key=np.round(P*1e5).astype(np.int64);_,inv=np.unique(key,axis=0,return_inverse=True);return inv.ravel()
def smoothRegion(w,iters,lam=.5):
    inv=weld();NW=inv.max()+1;T=body['I']
    e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);e=np.unique(np.sort(inv[e],1),axis=0)
    wp=np.zeros((NW,3));wp[inv]=P;ww=np.zeros(NW);ww[inv]=w
    deg=np.zeros(NW);np.add.at(deg,e[:,0],1);np.add.at(deg,e[:,1],1)
    def lap(p):
        s=np.zeros_like(p);np.add.at(s,e[:,0],p[e[:,1]]);np.add.at(s,e[:,1],p[e[:,0]]);return s/np.maximum(deg,1)[:,None]-p
    for _ in range(iters):wp+=lam*ww[:,None]*lap(wp);wp-=(lam+.02)*ww[:,None]*lap(wp)
    P[:]=wp[inv]
# soften the aged folds of the face (keep the eyelids and lips crisp)
eyeD=np.minimum(np.hypot((ax-.0303)/.03,(y-1.664)/.02),9)
fw=sm(1.505,1.54,y)*sm(.6,1.4,eyeD)*(z>-.02)*sm(.6,1.2,np.hypot(x/.03,(y-1.567)/.016))
smoothRegion(fw*.9,8)
# lift the corners of the mouth a little
for s_ in(1,-1):
    d=np.hypot((x-s_*.025)/.014,(y-1.573)/.01);P[:,1]+=.004*np.exp(-d*d)*(z>.08)
# a flatter belly
P[:,2]-=.02*sm(.03,.1,z)*np.exp(-((y-1.06)/.11)**2)*sm(.17,.08,ax)
x,y,z=P[:,0],P[:,1],P[:,2];ax=np.abs(x)

# ---------- noise ----------
rng=np.random.default_rng(7)
PERM=rng.permutation(256);PERM=np.concatenate([PERM,PERM])
GR=rng.normal(size=(256,3));GR/=np.linalg.norm(GR,axis=1,keepdims=True)
def vnoise(p,f):
    q=p*f;i=np.floor(q).astype(int);t=q-i;u=t*t*(3-2*t);out=0
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                h=PERM[(PERM[(PERM[(i[:,0]+dx)&255]+i[:,1]+dy)&255]+i[:,2]+dz)&255]
                g=GR[h];d=t-np.array([dx,dy,dz]);w=(u[:,0] if dx else 1-u[:,0])*(u[:,1] if dy else 1-u[:,1])*(u[:,2] if dz else 1-u[:,2])
                out=out+w*(g*d).sum(1)
    return out*1.6
def fbm(p,f,o=4):
    s=0;a=.5
    for k in range(o):s=s+a*vnoise(p+k*17.3,f*2**k);a*=.5
    return s

# ---------- regions (bind pose: T pose, facing +z, y up, metres) ----------
HEM=.94;SLEEVE=.37;CUFF=.088;WAIST=1.0
rn=np.sqrt(x**2+((z+.012)*1.15)**2)
collar=1.425-.03*np.clip(z/.07,0,1)+3.0*np.maximum(0,rn-.074)
isArm=(ax>.2)&(y>1.28)
def teeIn(x,y,z):
    ax=np.abs(x);rn=np.sqrt(x**2+((z+.012)*1.15)**2);c=1.425-.03*np.clip(z/.07,0,1)+3.0*np.maximum(0,rn-.074)
    arm=(ax>.2)&(y>1.28)
    return (y>HEM)&(y<c)&(y<1.5)&((ax<.2)|(arm&(ax<SLEEVE)))&~((ax>.2)&(y<1.28)), c
tee,_=teeIn(x,y,z)
pants=(y<WAIST)&(y>CUFF)&(ax<.3)
beanieEdge=1.703-.08*np.clip((.10-z)/.2,0,1)
beanie=(y>beanieEdge)&(y>1.55)
# deep inside a garment: hide the skin there so it can never poke through
deepTee=tee&(y>HEM+.05)&(y<collar-.035)&~((ax>.2)&(ax>SLEEVE-.05))
deepPants=(y<WAIST-.05)&(y>CUFF+.06)&(ax<.3)
deepBeanie=(y>beanieEdge+.03)
inShoe=y<.10
hideV=deepTee|deepPants|deepBeanie|inShoe

# ---------- welding (UV seams duplicate vertices) ----------
key=np.round(P*1e5).astype(np.int64);_,wid,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
NW=inv.max()+1

def vertNormals(pos,tris):
    wpos=np.zeros((NW,3));wpos[inv[tris].ravel()]=pos[tris].reshape(-1,3)
    fn=np.cross(pos[tris[:,1]]-pos[tris[:,0]],pos[tris[:,2]]-pos[tris[:,0]])
    acc_=np.zeros((NW,3))
    for k in range(3):np.add.at(acc_,inv[tris[:,k]],fn)
    acc_/=np.linalg.norm(acc_,axis=1,keepdims=True)+1e-12
    return acc_[inv].astype(np.float32)

def shell(mask,offset,smooth_it=10,lam=.5):
    """grow a garment: the body triangles inside mask, smoothed and pushed out along the normal"""
    T=body['I'];keep=mask[T].any(1);tris=T[keep]
    used=np.unique(tris);remap=-np.ones(len(P),int);remap[used]=np.arange(len(used))
    # smoothing on welded vertices restricted to the garment
    wu=np.unique(inv[used]);wmap=-np.ones(NW,int);wmap[wu]=np.arange(len(wu))
    wp=np.zeros((len(wu),3));wp[wmap[inv[used]]]=P[used]
    e=np.concatenate([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]);e=wmap[inv[e]];e=np.unique(np.sort(e,1),axis=0)
    deg=np.zeros(len(wu));np.add.at(deg,e[:,0],1);np.add.at(deg,e[:,1],1)
    def lap(p):
        s=np.zeros_like(p);np.add.at(s,e[:,0],p[e[:,1]]);np.add.at(s,e[:,1],p[e[:,0]]);return s/np.maximum(deg,1)[:,None]-p
    for it in range(smooth_it):
        wp=wp+lam*lap(wp);wp=wp-(lam+.02)*lap(wp)  # Taubin: smooth without shrinking
    n=vertNormals(P,T)  # body normals (welded)
    pos=wp[wmap[inv[used]]]
    off=offset(P[used],n[used])
    pos=pos+n[used]*off[:,None]
    out=dict(P=pos.astype(np.float32),UV=body['UV'][used],J=body['J'][used],W=body['W'][used],I=remap[tris].astype(np.uint32),src=used)
    # normals of the shell itself, welded across seams
    sinv=inv[used];key2=np.unique(sinv,return_inverse=True)[1].ravel();M=key2.max()+1
    fn=np.cross(out['P'][out['I'][:,1]]-out['P'][out['I'][:,0]],out['P'][out['I'][:,2]]-out['P'][out['I'][:,0]])
    a=np.zeros((M,3))
    for k in range(3):np.add.at(a,key2[out['I'][:,k]],fn)
    a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-12;out['N']=a[key2].astype(np.float32)
    return out

def teeOff(p,n):
    x,y,z=p.T;ax=np.abs(x)
    o=.011+.009*sm(1.12,HEM,y)
    arm=ax>.2;o=np.where(arm,.012+.022*sm(.22,SLEEVE,ax),o)
    o+=.006*sm(.06,.14,ax)*(y>1.3)*(~arm)  # drape off the shoulders
    o+=.003*fbm(p,9,2)*sm(HEM+.02,HEM+.1,y)
    return o
def pantsOff(p,n):
    x,y,z=p.T;ax=np.abs(x)
    o=.012+.034*sm(.85,.25,y)
    inner=(ax<.11)&(y<.9);o=np.where(inner,o*(1-.65*np.clip(-n[:,0]*np.sign(x),0,1)),o)  # less between the legs
    o+=.004*fbm(p*[1,2.5,1],7,2)
    return o
def beanieOff(p,n):
    x,y,z=p.T
    rim=sm(beanieEdgeF(z)+.05,beanieEdgeF(z),y)
    return .014+.006*rim+.026*sm(1.70,1.79,y)*sm(.02,-.09,z)
beanieEdgeF=lambda z:1.703-.08*np.clip((.10-z)/.2,0,1)

TEE=shell(tee,teeOff,14);PANTS=shell(pants,pantsOff,14);BEANIE=shell(beanie,beanieOff,6)
# the body without what is covered
BT=body['I'][~hideV[body['I']].all(1)]
print('tris body',len(BT),'tee',len(TEE['I']),'pants',len(PANTS['I']),'beanie',len(BEANIE['I']))

# ---------- texture baking: rasterise the triangles in UV space and paint by 3D position ----------
def raster(m,tris,S):
    tid=-np.ones((S,S),np.int32);bw=np.zeros((S,S,3),np.float32)
    uv=m['UV']*S-.5
    for t,(a,b,c) in enumerate(tris):
        A,B,C=uv[a],uv[b],uv[c]
        x0=int(max(0,math.floor(min(A[0],B[0],C[0]))));x1=int(min(S-1,math.ceil(max(A[0],B[0],C[0]))))
        y0=int(max(0,math.floor(min(A[1],B[1],C[1]))));y1=int(min(S-1,math.ceil(max(A[1],B[1],C[1]))))
        if x1<x0 or y1<y0:continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
        d=(B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1])
        if abs(d)<1e-12:continue
        l0=((B[1]-C[1])*(X-C[0])+(C[0]-B[0])*(Y-C[1]))/d;l1=((C[1]-A[1])*(X-C[0])+(A[0]-C[0])*(Y-C[1]))/d;l2=1-l0-l1
        e=-.6/S*0  # exact coverage; dilation fills the gaps
        ins=(l0>=-.02)&(l1>=-.02)&(l2>=-.02)
        tid[Y[ins],X[ins]]=t;bw[Y[ins],X[ins]]=np.stack([l0[ins],l1[ins],l2[ins]],1)
    return tid,bw
def attrs(m,tris,tid,bw,src_pos):
    ok=tid>=0;T=tris[tid[ok]];b=bw[ok]
    pos=(src_pos[T]*b[:,:,None]).sum(1)
    return ok,pos
def dilate(img,ok,n=8):
    img=img.copy();ok=ok.copy()
    for _ in range(n):
        acc_=np.zeros_like(img);cnt=np.zeros(ok.shape)
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):
            s=np.roll(np.roll(ok,dy,0),dx,1);acc_+=np.roll(np.roll(img,dy,0),dx,1)*s[...,None];cnt+=s
        new=(~ok)&(cnt>0);img[new]=acc_[new]/cnt[new][:,None];ok=ok|new
    return img
def toJpg(rgb,q=88):
    im=Image.fromarray(np.clip(rgb*255,0,255).astype(np.uint8));b=io.BytesIO();im.save(b,'JPEG',quality=q,optimize=True);return b.getvalue()
hexc=lambda h:np.array([(h>>16&255)/255,(h>>8&255)/255,(h&255)/255])
def cavityAO(pos,tris,iters=12,depth=.012,strength=.5):
    """ambient occlusion from shape: how far a smoothed copy of the surface sits outside each point (creases, sockets, armpits)"""
    k=np.unique(np.round(pos*1e5).astype(np.int64),axis=0,return_inverse=True)[1].ravel();M=k.max()+1
    wp=np.zeros((M,3));wp[k]=pos;e=np.concatenate([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]);e=np.unique(np.sort(k[e],1),axis=0)
    deg=np.zeros(M);np.add.at(deg,e[:,0],1);np.add.at(deg,e[:,1],1)
    fn=np.cross(pos[tris[:,1]]-pos[tris[:,0]],pos[tris[:,2]]-pos[tris[:,0]]);n=np.zeros((M,3))
    for c in range(3):np.add.at(n,k[tris[:,c]],fn)
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;sp=wp.copy()
    for _ in range(iters):
        s_=np.zeros_like(sp);np.add.at(s_,e[:,0],sp[e[:,1]]);np.add.at(s_,e[:,1],sp[e[:,0]]);sp=sp*.5+.5*s_/np.maximum(deg,1)[:,None]
    d=((sp-wp)*n).sum(1);return (1-np.clip(d/depth,0,1)*strength)[k].astype(np.float32)
def mix(a,b,t):return a*(1-t[:,None])+b*t[:,None]

# --- skin, face and hair ---
S=1024
tid,bw=raster(body,body['I'],S)
ok,p=attrs(body,body['I'],tid,bw,P)
nb=vertNormals(P,body['I']);_,pn=attrs(body,body['I'],tid,bw,nb)
px,py,pz=p.T;pax=np.abs(px)
skin=hexc(0xc99a7c)[None]*(1+.05*fbm(p,6)[:,None])
skin=mix(skin,hexc(0xb97e66)[None].repeat(len(p),0),np.clip(.35+fbm(p,25,2)*.6,0,1)*.25)  # blotchy warmth
skin*=1+.03*vnoise(p,140)[:,None]  # pores
face=(py>1.5)&(pz>.0)
# cheeks and nose a little flushed
fl=np.exp(-(((pax-.052)/.025)**2+((py-1.615)/.022)**2))*(pz>.07)+.7*np.exp(-((px/.014)**2+((py-1.615)/.02)**2))*(pz>.13)
skin=mix(skin,hexc(0xc47b68)[None].repeat(len(p),0),np.clip(fl,0,1)*.45)
# ears
ear=(pax>.07)&(py>1.6)&(py<1.7)&(pz<.06)&(pz>-.05)&(py>1.5);skin=mix(skin,hexc(0xbf806a)[None].repeat(len(p),0),ear*.35)
# lips
lip=((px/.025)**2+((py-1.5745)/.0105)**2);lipm=sm(1.0,.55,lip)*(pz>.118)
skin=mix(skin,hexc(0xb36d62)[None].repeat(len(p),0),lipm*.55)
# eye area: lids and shadow
for s in(1,-1):
    d=np.sqrt(((px-s*.0303)/.024)**2+((py-1.664)/.016)**2)
    skin=mix(skin,hexc(0x8d5e4c)[None].repeat(len(p),0),sm(1.5,.9,d)*(pz>.09)*.35)
    lash=sm(.0035,0,np.abs(py-(1.6715-((px-s*.03)/.017)**2*.008)))*(np.abs(px-s*.03)<.017)*(pz>.1)
    skin=mix(skin,hexc(0x2a1a14)[None].repeat(len(p),0),lash*.8)
    # eyebrows: an arch of fine hairs
    u=(pax-.011)/.05;arc=1.6845+.005*np.sin(np.clip(u,0,1)*math.pi*.9)
    th=.0062*(1-.55*np.clip(u,0,1))
    br=(px*s>0)*sm(0,.15,u)*sm(1,.8,u)*sm(th,th*.2,np.abs(py-arc))*(pz>.085)
    hairs=np.clip(.6+.7*vnoise(p*[1,6,1],420),0,1)
    skin=mix(skin,hexc(0x3a2519)[None].repeat(len(p),0),br*(.45+.45*hairs))
# stubble on the jaw, chin and upper lip
st=(py<1.598)&(py>1.525)&(pz>.02)&face&(pn[:,1]>-.3)
jaw=sm(.6,1,np.clip((pz+.02)/.12,0,1))*sm(1.49,1.52,py)*sm(1.60,1.585,py)*(1-sm(.6,1.0,lip)*0)
stub=np.clip(vnoise(p,900)*2,0,1)*(lip>1.15)
skin=mix(skin,hexc(0x6b4f40)[None].repeat(len(p),0),st*stub*.12+st*.03)
# short hair showing under the beanie: sideburns and the back
hairC=hexc(0x2b1d15)[None].repeat(len(p),0)
side=(pax>.06)&(py>1.615)&(pz<.068)&(pz>.035)&(py<beanieEdgeF(pz)+.02)&(pax<.095)
back=(pz<-.03)&(py>1.585)&(py<beanieEdgeF(pz)+.02)&~((pax>.065)&(pz>-.06)&(py<1.69)&(py>1.59))
hm=back*1.0
hm*=np.clip(sm(1.585,1.60,py)*(.75+.35*vnoise(p*[1,3,1],500)),0,1)
skin=mix(skin,hairC,hm*.92)
# knuckles and palms
hand=(pax>.62)&(py>1.35)
skin=mix(skin,hexc(0xd8a890)[None].repeat(len(p),0),hand*(pn[:,1]<-.5)*.35)
# shading baked into the skin: crease occlusion, and contact shadow where the tee, sleeves and beanie meet skin
aoV=cavityAO(P,body['I']);_,ao=attrs(body,body['I'],tid,bw,aoV[:,None]);ao=ao[:,0]
_,colY=teeIn(px,py,pz)
cs=sm(.03,0,py-colY)*(py>=colY)*(pax<.2)*(py>1.3)
cs=np.maximum(cs,sm(.035,0,pax-SLEEVE)*(pax>=SLEEVE)*(py>1.28))
cs=np.maximum(cs,sm(.022,0,beanieEdgeF(pz)-py)*(py<=beanieEdgeF(pz))*(py>1.55))
skin=skin*(ao*(1-.38*cs))[:,None]
img=np.zeros((S,S,3));img[ok]=np.clip(skin,0,1)
SKIN_JPG=toJpg(dilate(img,ok,10))

# --- tee and beanie share a texture (their UV islands never overlap) ---
def garmentTex(parts,S=1024):
    img=np.zeros((S,S,3));al=np.zeros((S,S,3));okA=np.zeros((S,S),bool)
    for m,fn,region in parts:
        tid,bw=raster(m,m['I'],S);ok,p=attrs(m,m['I'],tid,bw,P[m['src']])
        _,n=attrs(m,m['I'],tid,bw,m['N'])
        aoV=cavityAO(m['P'],m['I'],10,.015,.45);_,ao=attrs(m,m['I'],tid,bw,aoV[:,None])
        img[ok]=np.clip(fn(p,n)*ao,0,1);al[ok]=region(p)[:,None]*1.0;okA|=ok
    return toJpg(dilate(img,okA,10)),toJpg(dilate(al,okA,4),80)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',150)
logo=Image.new('L',(512,512),0);d=ImageDraw.Draw(logo)
d.ellipse((26,26,486,486),outline=255,width=34);d.text((256,262),'GNAR',font=font,fill=255,anchor='mm')
d.line((80,370,432,370),fill=255,width=18)
logo=np.asarray(logo.filter(ImageFilter.GaussianBlur(1.2)),np.float32)/255
def teeCol(p,n):
    x,y,z=p.T;ax=np.abs(x)
    c=hexc(0xe9e4d8)[None]*(1+.035*fbm(p,14,3)[:,None]+.02*vnoise(p,600)[:,None])
    _,col=teeIn(x,y,z)
    # rib collar, hem and sleeve hems
    rib=sm(.016,.012,col-y)*(ax<.2)
    c=mix(c,c*.9*(1+.06*np.sin(np.arctan2(x,z+.012)*90))[:,None],rib)
    hem=sm(.024,.02,y-HEM)*(ax<.2);c=mix(c,c*.94,hem);c=mix(c,c*.8,sm(.0016,0,np.abs(y-HEM-.022))*(ax<.2))
    sl=(ax>.2)&(y>1.28);c=mix(c,c*.94,sm(.022,.018,SLEEVE-ax)*sl);c=mix(c,c*.8,sm(.0016,0,np.abs(SLEEVE-.02-ax))*sl)
    # side seams and shoulder seams
    c=mix(c,c*.86,sm(.003,0,np.abs(z-.0))*(ax>.13)*(ax<.2)*(y<1.3)*(y>HEM+.02))
    c=mix(c,c*.86,sm(.003,0,np.abs(ax-.2))*(y>1.33))
    # soft creases
    cr=np.clip(fbm(p*[1.6,4,1.6],6,3),-1,1);c*=(1-.08*np.clip(cr,0,1)*sm(1.2,HEM,y))[:,None]
    # chest print, faded
    front=(n[:,2]>.35)&(ax<.11)&(y>1.21)&(y<1.39)
    u=np.clip(((x+.085)/.17)*511,0,511).astype(int);v=np.clip(((1.375-y)/.17)*511,0,511).astype(int)
    a=logo[v,u]*front*np.clip(.8+.4*vnoise(p,300),0,1)
    ring=(np.hypot((u-256)/256,(v-256)/256)>.78);col2=np.where(ring[:,None],hexc(0xc8452f)[None],hexc(0x24344f)[None])
    c=mix(c,col2,a)
    return c
def beanieCol(p,n):
    x,y,z=p.T
    a=np.arctan2(x,z);rib=.5+.5*np.sin(a*60)
    c=mix(hexc(0x2f5d50)[None].repeat(len(p),0),hexc(0x23483e)[None].repeat(len(p),0),rib**3)
    c*=(1+.05*vnoise(p*[3,1,3],700))[:,None]
    e=beanieEdgeF(z);cuff=sm(.052,.046,y-e)
    c=mix(c,c*.82,sm(.004,0,np.abs(y-e-.049))*1.0)
    tag=(np.abs(x+.045)<.009)&(z>.05)&(y>e+.016)&(y<e+.03)
    c[tag]=hexc(0xe9e4d8)
    return c
def pantsCol(p,n):
    x,y,z=p.T;ax=np.abs(x)
    base=hexc(0x5d5a48)[None]
    tw=.5+.5*np.sin((y*1+x*.6+z*.6)*1400)  # twill
    c=base*(1+.06*fbm(p,10,3)[:,None]+.03*(tw[:,None]-.5)+.025*vnoise(p,500)[:,None])
    leg=y<.84
    # outer side seams with double stitching
    side=leg&(np.sign(x)*n[:,0]>.5);c=mix(c,c*.78,sm(.0035,0,np.abs(z-.0)+0*side)*side)
    # inseam
    ins=leg&(np.sign(x)*n[:,0]<-.5);c=mix(c,c*.8,sm(.003,0,np.abs(z))*ins)
    # front pockets
    pk=(z>0)&(y>.83)&(y<.99)&(ax>.08)&(ax<.2)
    line=np.abs((ax-.08)-(.99-y)*.75)
    c=mix(c,c*.72,sm(.004,.001,line)*pk)
    # fly
    c=mix(c,c*.8,sm(.003,0,np.abs(x-.018))*(z>0)*(y>.86)*(y<.98))
    # back pockets
    bp=(z<0)&(y>.76)&(y<.9)&(ax>.04)&(ax<.15)
    c=mix(c,c*.9,bp*1.0);edge=bp&((np.abs(ax-.04)<.004)|(np.abs(ax-.15)<.004)|(np.abs(y-.9)<.005)|(np.abs(y-.76)<.004))
    c=mix(c,c*.7,edge*1.0)
    # waistband and loops
    c=mix(c,c*.88,sm(WAIST-.045,WAIST-.04,y))
    # faded knees, creases behind the knee and bunching at the ankle
    kn=np.exp(-((y-.55)/.08)**2)*np.clip(n[:,2],0,1);c=mix(c,c*1.18,kn*.5)
    bk=np.exp(-((y-.53)/.05)**2)*np.clip(-n[:,2],0,1)*np.clip(.5+fbm(p*[1,5,1],9,2),0,1);c*=(1-.25*bk)[:,None]
    an=sm(.34,.14,y)*np.clip(.5+fbm(p*[1.5,6,1.5],8,2),0,1);c*=(1-.28*an)[:,None]
    # hem
    c=mix(c,c*.85,sm(.02,.016,y-CUFF));c=mix(c,c*.72,sm(.0016,0,np.abs(y-CUFF-.018)))
    return c
TOP_JPG,TOP_A=garmentTex([(TEE,teeCol,lambda p:teeIn(*p.T)[0]),(BEANIE,beanieCol,lambda p:p[:,1]>beanieEdgeF(p[:,2]))])
PANTS_JPG,PANTS_A=garmentTex([(PANTS,pantsCol,lambda p:(p[:,1]<WAIST)&(p[:,1]>CUFF))])

# --- eyes ---
E=eyes;ES=256
uvmn=E['UV'].min(0);uvmx=E['UV'].max(0);E['UV']=((E['UV']-uvmn)/(uvmx-uvmn)*.98+.01).astype(np.float32)
tid,bw=raster(E,E['I'],ES);ok,p=attrs(E,E['I'],tid,bw,E['P'])
c=np.zeros((len(p),3))+hexc(0xece6dc)
for s in(1,-1):
    m=p[:,0]*s>0;cen=E['P'][E['P'][:,0]*s>0].mean(0);d=p-cen;r=np.hypot(d[:,0],d[:,1])
    front=d[:,2]>0
    iris=m&front&(r<.0062);c[iris]=mix(hexc(0x5a3a22)[None].repeat(iris.sum(),0),hexc(0x2c1a10)[None].repeat(iris.sum(),0),np.clip(r[iris]/.0062,0,1)**2)
    c[iris]*=(1+.25*np.sin(np.arctan2(d[iris,1],d[iris,0])*40))[:,None]*.9+.1
    pup=m&front&(r<.0026);c[pup]=hexc(0x0a0706)
    vein=m&~(r<.0062)&front;c[vein]=mix(c[vein],hexc(0xd8b8a8)[None].repeat(vein.sum(),0),np.clip(r[vein]/.014,0,1)*.4)
img=np.zeros((ES,ES,3));img[ok]=np.clip(c,0,1);EYE_JPG=toJpg(dilate(img,ok,6),92)

# ---------- write the glb ----------
binb=bytearray();views=[];accs=[]
def addView(data,target=None):
    while len(binb)%4:binb.append(0)
    off=len(binb);binb.extend(data);v={'buffer':0,'byteOffset':off,'byteLength':len(data)}
    if target:v['target']=target
    views.append(v);return len(views)-1
def addAcc(arr,ctype,typ,target=34962,minmax=False,norm=False):
    v=addView(arr.tobytes(),target);a={'bufferView':v,'componentType':ctype,'count':int(arr.shape[0]),'type':typ}
    if norm:a['normalized']=True
    if minmax:a['min']=arr.min(0).tolist();a['max']=arr.max(0).tolist()
    accs.append(a);return len(accs)-1
def primOut(m,tris,mat):
    used=np.unique(tris);rm=-np.ones(len(m['P']),int);rm[used]=np.arange(len(used))
    W=m['W'][used];W=W/W.sum(1,keepdims=True)
    att={'POSITION':addAcc(m['P'][used].astype(np.float32),5126,'VEC3',minmax=True),'NORMAL':addAcc(m['N'][used].astype(np.float32),5126,'VEC3'),
         'TEXCOORD_0':addAcc(m['UV'][used].astype(np.float32),5126,'VEC2'),'JOINTS_0':addAcc(m['J'][used].astype(np.uint8),5121,'VEC4'),'WEIGHTS_0':addAcc(W.astype(np.float32),5126,'VEC4')}
    ix=rm[tris].astype(np.uint16 if len(used)<65536 else np.uint32).ravel()
    return {'attributes':att,'indices':addAcc(ix,5123 if ix.dtype==np.uint16 else 5125,'SCALAR',34963),'material':mat}
images=[];textures=[]
def addImg(b,name):
    v=addView(b);images.append({'bufferView':v,'mimeType':'image/jpeg','name':name});textures.append({'source':len(images)-1,'sampler':0});return len(textures)-1
mats=[{'name':'skin','pbrMetallicRoughness':{'baseColorTexture':{'index':addImg(SKIN_JPG,'skin')},'metallicFactor':0,'roughnessFactor':.62}},
      {'name':'eyes','pbrMetallicRoughness':{'baseColorTexture':{'index':addImg(EYE_JPG,'eyes')},'metallicFactor':0,'roughnessFactor':.15}},
      {'name':'top','doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':addImg(TOP_JPG,'top')},'metallicFactor':0,'roughnessFactor':.92},'extras':{'alphaTexture':addImg(TOP_A,'topAlpha')}},
      {'name':'pants','doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':addImg(PANTS_JPG,'pants')},'metallicFactor':0,'roughnessFactor':.9},'extras':{'alphaTexture':addImg(PANTS_A,'pantsAlpha')}}]
TOPM={k:np.concatenate([TEE[k],BEANIE[k]]) for k in('P','N','UV','J','W')};TOPM['I']=np.concatenate([TEE['I'],BEANIE['I']+len(TEE['P'])])
body2=dict(body);body2['N']=vertNormals(P,body['I'])
prims=[primOut(body2,BT,0),primOut(eyes,eyes['I'],1),primOut(TOPM,TOPM['I'],2),primOut(PANTS,PANTS['I'],3)]
# nodes: copy the skeleton as it is
nodes=[dict(n) for n in j['nodes']]
meshNode=[i for i,n in enumerate(nodes) if 'mesh' in n][0]
nodes[meshNode]['mesh']=0;nodes[meshNode]['name']='Skater'
rig=[i for i,n in enumerate(nodes) if n.get('name','').endswith('Rig')][0];nodes[rig]['name']='SkaterRig'
skin=dict(j['skins'][0]);ib=acc(skin['inverseBindMatrices']).astype(np.float32);skin['inverseBindMatrices']=addAcc(ib,5126,'MAT4',target=None)
out={'asset':{'version':'2.0','generator':'gnar build_skater.py'},'scene':0,'scenes':[{'nodes':[rig]}],'nodes':nodes,
     'meshes':[{'name':'Skater','primitives':prims}],'skins':[skin],'materials':mats,'images':images,'textures':textures,
     'samplers':[{'magFilter':9729,'minFilter':9987}],'accessors':accs,'bufferViews':views,'buffers':[{'byteLength':0}]}
while len(binb)%4:binb.append(0)
out['buffers'][0]['byteLength']=len(binb)
js=json.dumps(out,separators=(',',':')).encode();js+=b' '*((4-len(js)%4)%4)
with open(OUT,'wb') as f:
    f.write(struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(binb)));f.write(struct.pack('<II',len(js),0x4E4F534A));f.write(js)
    f.write(struct.pack('<II',len(binb),0x004E4942));f.write(binb)
print('wrote',OUT,len(binb)//1024,'KB','skin',len(SKIN_JPG)//1024,'top',len(TOP_JPG)//1024,'pants',len(PANTS_JPG)//1024)
