import numpy as np; from PIL import Image; import sys; sys.path[:0]=['H:/Work/Personal/night-three/bahr/blender']
B='H:/Work/Personal/night-three/bahr/'; O=B+'web/public/a/'; rs=np.random.RandomState(1)
for k,(x,y) in {'travertine':(300,2100),'oak':(200,900),'cement':(0,0)}.items():
    im=Image.open(B+f'tex/floor_{k}.png').convert('RGB')
    if k!='travertine': im.resize((2048,2048),3).save(O+f'floor_{k}.avif',quality=84,speed=4)
    im.resize((720,720),3).save(O+f'pl_{k}.webp',quality=82); s=1100 if k!='cement' else 455; im.crop((x,y,x+s,y+s)).resize((260,260),3).save(O+f'sw_{k}.webp',quality=86)
from exr import blur
def nz(r): a=blur(rs.randn(300,300),r)[20:280,20:280]; return a/a.std()
yy,xx=np.mgrid[0:260,0:260]
def out(n,h,m): c=np.array([int(h[i:i+2],16) for i in(0,2,4)]); Image.fromarray(np.clip(c*m[...,None],0,255).astype(np.uint8)).save(O+f'sw_{n}.webp',quality=88)
for i,h in enumerate(('ddd1bd','9c5c42','41656b')):
    sl=np.repeat(blur(rs.randn(300,300),1),1,0)[:260,:260]; a=blur(rs.randn(260,1)@np.ones((1,260))+.6*rs.randn(260,260),1.); b=a.T; w=np.sin(xx*1.05+.3*nz(9))*np.sin(yy*1.05+.3*nz(9)); f=np.sin((xx*.8+yy*.5)/46+nz(30)*.8)
    out(f's{i}',h,1+.09*w+.11*a/a.std()*.5+.11*b/b.std()*.5+.10*f)
for i,h in enumerate(('efe8dc','cfa882','9fa88c')): g=nz(14)+.6*nz(5); out(f'w{i}',h,.985+.028*(g-np.roll(g,(2,2),(0,1)))*3+.012*nz(24))
im=np.asarray(Image.open(B+'tex/floor_oak.png').convert('RGB').crop((300,1050,760,1230)).rotate(90,expand=True).resize((260,665),3).crop((0,100,260,360))); Image.fromarray((im*np.array([.86,.84,.82])).astype(np.uint8)).save(O+'sw_k0.webp',quality=88)
for i,h in((1,'8a9a86'),(2,'2f4b57')):
    m=1+.012*nz(1)+.01*nz(20); m[:, 128:131]*=.55; m[:,131:133]*=1.12; out(f'k{i}',h,m)
