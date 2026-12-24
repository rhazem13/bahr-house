"""architect's drawing of the living room, from the geometry the path tracer saw: R = ink, G = shade to hatch"""
import sys,numpy as np; sys.path[:0]=['H:/Work/Personal/night-three/bahr/blender']
from exr import read,rgb,blur; from views import VIEWS; from PIL import Image,ImageFilter
B='H:/Work/Personal/night-three/bahr/'; d=read(B+'raw/living/sky'+(sys.argv[1] if len(sys.argv)>1 else '')+'.exr'); W0=4096
C=rgb(d,'Combined'); N=rgb(d,'Normal','XYZ'); A=np.nan_to_num(rgb(d,'Diffuse Color')); Z=d[[k for k in d if '.Depth.' in k][0]]; al=d[[k for k in d if k.endswith('Combined.A')][0]]
H,W=Z.shape; Z=np.minimum(Z,400); lon=((np.arange(W)+.5)/W-.5)*2*np.pi; lat=(.5-(np.arange(H)+.5)/H)*np.pi; cl=np.cos(lat)[:,None]
P=np.stack([np.sin(lon)[None]*cl,np.cos(lon)[None]*cl,np.sin(lat)[:,None]*np.ones((1,W))],-1)*Z[...,None]+np.array(VIEWS['living'])
def sh(a,dy,dx): return np.roll(a,(dy,dx),(0,1))
S=max(1,W//4096); e=np.zeros((H,W)); lz=np.log(Z+.05)
for dy,dx in((0,S),(S,0),(S,S),(S,-S)):
    a=np.abs(sh(lz,dy,dx)+sh(lz,-dy,-dx)-2*lz); e=np.maximum(e,np.clip((a-.012)/.05,0,1))
    n=1-(sh(N,dy,dx)*sh(N,-dy,-dx)).sum(-1); e=np.maximum(e,np.clip((n-.16)/.5,0,1)*.9)
    c=np.abs(sh(A,dy,dx)-sh(A,-dy,-dx)).sum(-1); e=np.maximum(e,np.clip((c-.22)/.5,0,1)*.4)
    e=np.maximum(e,np.clip(np.abs(sh(al,dy,dx)-sh(al,-dy,-dx))*1.4-.2,0,1))
al0=np.minimum.reduce([sh(al,0,0),sh(al,S,0),sh(al,-S,0),sh(al,0,S),sh(al,0,-S)]); e*=np.where(al0<.5,np.clip(np.abs(sh(al,S,S)-sh(al,-S,-S))*1.2,0,.8),1)
x,y,z=P[...,0],P[...,1],P[...,2]; rug=(z<.07)&(x>-1.42)&(x<2.55)&(y>-.6)&(y<2.5)
g=A.sum(-1); dark=blur(g,3*S)
e[rug]=(np.clip((1.32-dark)/.45,0,1)*.55)[rug]; out=(z<-1)&(y>12.4); e[out]*=.5
cur=((y>3.7)&(y<3.99)&(z<3)&(np.abs(x)<4.15))|((x<-3.93)&(x>-4.19)&(z<2.85)&(y<3)); e[cur]*=.42
fol=(y>11.5); e[fol]*=.6
L=C.sum(-1)/(g+.15); L=blur(L,9*S); s=np.clip(1-L/np.percentile(L,72),0,1)*al
def fit(a): return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W0,W0//2),Image.BOX if W>=W0 else Image.BICUBIC))
o=np.zeros((W0//2,W0,3)); o[...,0]=np.clip(fit(e)*1.25,0,1); o[...,1]=fit(s)
im=Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)); im.save(B+'web/public/a/line.avif',quality=58,subsampling='4:4:4',speed=4); im.crop((W0//2-700,700,W0//2+700,1400)).save(B+'raw/line.png')
import os; print(os.path.getsize(B+'web/public/a/line.avif')//1024,'KB')
