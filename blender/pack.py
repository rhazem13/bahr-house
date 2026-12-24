"""raw passes -> browser files. pack.py view [_t]"""
import sys,os,json,numpy as np; sys.path[:0]=['H:/Work/Personal/night-three/bahr/blender']
from exr import read,rgb; from PIL import Image
B='H:/Work/Personal/night-three/bahr/'; view=sys.argv[1]; sfx=sys.argv[2] if len(sys.argv)>2 else ''
R=B+f'raw/{view}/'; O=B+f'web/public/a/{view}/'; os.makedirs(O,exist_ok=True)
EPS=.05
def enc(x,M,c): return np.log1p(np.clip(x,0,M)*c)/np.log1p(M*c)
def u8(a): return (np.clip(a,0,1)*255+.5).astype(np.uint8)
def srgb(x): x=np.clip(x,0,1); return np.where(x<.0031308,x*12.92,1.055*x**(1/2.4)-.055)
def half(a,k=2): h,w=a.shape[:2]; return a[:h//k*k,:w//k*k].reshape(h//k,k,w//k,k,-1).mean((1,3)).squeeze()
def fit(a,w):
    while a.shape[1]>=2*w: a=half(a)
    if a.shape[1]!=w: a=np.stack([np.asarray(Image.fromarray(a[...,i].astype(np.float32)).resize((w,w//2),Image.BICUBIC)) for i in range(a.shape[2])],-1)
    return a
def save(name,a,q=72,sub='4:2:0'): Image.fromarray(a).save(O+name+'.avif',quality=q,subsampling=sub,speed=4); return os.path.getsize(O+name+'.avif')
tot=0
d=read(R+f'sky{sfx}.exr'); C=rgb(d,'Combined'); A=d[[k for k in d if k.endswith('Combined.A')][0]]; alb=rgb(d,'Diffuse Color'); N=rgb(d,'Normal','XYZ')
for a in (C,alb,N): np.nan_to_num(a,copy=False)
ec=u8(enc(C,1.2,60)); sk=np.dstack([ec,u8(A)]); al=u8(srgb(alb)); H,W=A.shape; print(W,H,'max',C.max())
if W>=6144:
    T=W//4
    for r in range(2):
        for c in range(4): tot+=save(f's{r}{c}',sk[r*T:r*T+T,c*T:c*T+T],90); tot+=save(f'b{r}{c}',al[r*T:r*T+T,c*T:c*T+T],88)
if W>=6144:
    r=lambda a:np.asarray(Image.fromarray(a).resize((4096,2048),Image.LANCZOS)); tot+=save('s_m',r(sk),86); tot+=save('b_m',r(al),84)
l2=lambda a:fit(a,1536)
tot+=save('s_lo',np.dstack([u8(enc(l2(C),1.2,60)),u8(l2(A[...,None].astype(np.float32)).squeeze())]),80); tot+=save('b_lo',u8(srgb(l2(alb))),76)
n2=fit(N,2048); n2/=np.maximum(np.linalg.norm(n2,axis=2,keepdims=True),1e-3); tot+=save('n',u8(n2*.5+.5),90,'4:4:4')
alb2=fit(alb,2048); C2=fit(C,2048)
man={}
def demod(f,w,M,c,name,q=90):
    global tot
    e=read(f); x=rgb(e,'Combined'); a=rgb(e,'Diffuse Color'); x=np.nan_to_num(x); L=x/(np.nan_to_num(a)+EPS); L=fit(L,w); s=save(name,u8(enc(L,M,c)),95 if name in('lamps','glow') else q,'4:4:4' if name in('lamps','glow') else '4:2:0'); tot+=s; print(name,s//1024,'KB p99.9',np.percentile(L,99.9)); return L
for n,M,c in (('glow',2.5,40),('lamps',20,400),('skyF1',2.5,40),('skyF2',2.5,40)):
    if os.path.exists(R+n+sfx+'.exr'): demod(R+n+sfx+'.exr',2048,M,c,n)
for i in range(10):
    if os.path.exists(R+f'sun{i}{sfx}.exr'): demod(R+f'sun{i}{sfx}.exr',1536,3,30,f'sun{i}',86)
base=fit(C/(alb+EPS),768)
for n in ('S1','S2','W1','W2','K1','K2'):
    f=R+f'sky{n}{sfx}.exr'
    if os.path.exists(f):
        e=read(f); L=fit(np.nan_to_num(rgb(e,'Combined')/(rgb(e,'Diffuse Color')+EPS)),768); r=fit(np.clip((L+.01)/(base+.01),.25,2),1536); tot+=save('r'+n,u8(r/2),85)
print('total MB',tot/1e6)
