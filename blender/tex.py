"""Floor textures, tileable, made with numpy. 3.6 m = 4096 px."""
import numpy as np, os
from PIL import Image
N=4096; OUT='H:/Work/Personal/night-three/bahr/tex/'
rs=np.random.RandomState(7)
def noise(fx,fy,seed,n=N,octaves=4,gain=.5):
    """tileable band-limited noise, fx/fy = cycles per tile"""
    r=np.random.RandomState(seed); out=np.zeros((n,n),np.float32); a=1
    X=np.fft.rfftfreq(n,1/n); Y=np.fft.fftfreq(n,1/n)
    w=np.fft.rfft2(r.randn(n,n).astype(np.float32))
    for o in range(octaves):
        k=2**o; d=np.sqrt((X[None]/(fx*k))**2+(Y[:,None]/(fy*k))**2)
        g=np.exp(-((d-1)**2)/.18)
        t=np.fft.irfft2(w*g,s=(n,n)); out+=a*(t/t.std()).astype(np.float32); a*=gain
    return out/out.std()
def smooth(e0,e1,x): t=np.clip((x-e0)/(e1-e0),0,1); return t*t*(3-2*t)
def roll(a,dy,dx): return np.roll(np.roll(a,int(dy),0),int(dx),1)
def lin(h): c=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]); return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def save(name,rgb,q=None):
    s=np.clip(rgb,0,1); s=np.where(s<.0031308,s*12.92,1.055*s**(1/2.4)-.055)
    Image.fromarray((s*255+rs.rand(*s.shape)*.99).astype(np.uint8)[::-1]).save(OUT+name)
def gray(name,g): Image.fromarray((np.clip(g,0,1)*255).astype(np.uint8)[::-1]).save(OUT+name)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
px=3600/N # mm
# ---------------- travertine, slabs 900 x 600 running bond
def travertine(out='travertine',jw=1.5,jd=.42,cs=('e4dac8','d0c0a6','eee7da'),tv=.045):
    warp=noise(2,3,1)*26+noise(9,14,2)*5
    base=noise(2.2,8,3,octaves=6,gain=.66); fine=noise(18,160,4,octaves=3); cloud=noise(5,7,5)
    pits=noise(150,330,6,octaves=3,gain=.8); pitmask=noise(3,18,8,octaves=4)
    idx=(yy*(1/1)); sw,sh=N//4,N//6
    row=(yy//sh).astype(int)%6; xo=(xx+(row%2)*sw//2)%N; col=(xo//sw).astype(int)%4
    sid=row*4+col; H=np.zeros((N,N),np.float32); P=H.copy(); tone=H.copy(); F=H.copy()
    for s in range(24):
        m=sid==s; a,b=rs.randint(0,N,2); fl=rs.rand()<.5
        def pick(q):
            q=roll(q,a,b); return (q[:, ::-1] if fl else q)[m]
        H[m]=pick(base)+.35*pick(cloud); F[m]=pick(fine); tone[m]=rs.randn()
        P[m]=pick(smooth(1.9,3.0,pits+.75*pitmask))
    yi=np.clip(yy+warp,0,N-1)
    fx=xo%sw; fy=yy%sh; d=np.minimum(np.minimum(fx,sw-fx),np.minimum(fy,sh-fy))*px
    d=d+noise(60,60,9)*.12
    j=1-smooth(jw*.47,jw,d)
    v=.55+.13*H+.035*F
    c1,c2,c3=map(lin,cs)
    t=np.clip(v,0,1)[...,None]
    rgb=np.where(t<.5,c2+(c1-c2)*(t*2),c1+(c3-c1)*(t*2-1))
    rgb=rgb*(1+tv*tone[...,None])
    rgb=rgb*(1-.34*P[...,None])*(1-jd*j[...,None])
    save(f'floor_{out}.png',rgb); gray(f'floor_{out}_h.png',.75-.5*P-.6*j+.02*F)
    gray(f'floor_{out}_r.png',.30+.06*cloud/2+.03*H+.35*P+.3*j)
# ---------------- oak, boards 180 mm x ~1800
def oak():
    bw=N//20; rgb=np.zeros((N,N,3),np.float32); h=np.zeros((N,N),np.float32); r=h.copy()
    long=noise(1.2,5,21,octaves=3); fib=noise(4,520,22,octaves=2); pores=noise(26,700,23,octaves=1); mid=noise(2,60,24,octaves=3)
    for i in range(20):
        y0=i*N//20; bw=(i+1)*N//20-y0; off=rs.randint(0,N); cuts=[off,(off+int(N*rs.uniform(.4,.6)))%N]
        for c in range(2):
            a=cuts[c]; L=(cuts[(c+1)%2]-a)%N; xs=(a+np.arange(L))%N; ry,rx=rs.randint(0,N,2)
            Y=np.arange(bw); g=lambda q:q[np.ix_((Y+ry)%N,(np.arange(L)+rx)%N)]
            cen=rs.uniform(-.6,1.6)*bw; yv=(Y[:,None]-cen)/bw
            u=(np.arange(L)[None]-L*rs.uniform(.2,.8))/N
            rad=np.sqrt((yv*1.0)**2+.02)+rs.uniform(.25,1.1)*u*u*3+.055*g(long)+.012*g(mid)
            ring=(rad*rs.uniform(11,17))%1; ring=smooth(0,.75,ring)*(1-smooth(.86,1,ring))
            v=.36*ring+.12*g(fib)+.12*g(mid)+.26
            p=smooth(1.1,2.2,g(pores))*(.35+.65*ring)
            ca,cb=lin('d9b98c'),lin('a97c4d'); tone=rs.uniform(-.09,.09); red=rs.uniform(-.03,.03)
            col=ca+(cb-ca)*np.clip(v,0,1)[...,None]; col=col*(1-.35*p[...,None])*(1+tone)*np.array([1+red,1,1-red*1.6])
            e=np.minimum(Y,bw-1-Y)[:,None]*px; ee=np.minimum(np.arange(L),L-1-np.arange(L))[None]*px
            j=1-smooth(.5,1.6,np.minimum(e,ee)); col=col*(1-.72*j[...,None])
            ix=np.ix_(y0+Y,xs); rgb[ix]=col; h[ix]=.8-.7*j-.18*p-.05*ring; r[ix]=.42+.1*ring+.2*p+.2*j
    save('floor_oak.png',rgb); gray('floor_oak_h.png',h); gray('floor_oak_r.png',r)
# ---------------- cement tile, 200 mm, hand-pressed; 18 tiles per side
def cement():
    n=18; T=N/n; wob=noise(40,40,31)*.9
    u=((xx+wob)/T); v=((yy+roll(wob,900,300))/T); iu=np.floor(u).astype(int)%n; iv=np.floor(v).astype(int)%n
    fu=u-np.floor(u); fv=v-np.floor(v); ax=np.abs(fu-.5); ay=np.abs(fv-.5)
    aa=lambda d: smooth(-.006,.006,d)
    cream,sea,ink,clay=lin('e8e0cf'),lin('7fa7a3'),lin('2f5560'),lin('c98d62')
    C=np.ones((N,N,3))*cream
    def put(m,c):
        nonlocal C; C=C*(1-m[...,None])+c*m[...,None]
    r=np.hypot(ax,ay); rc=np.hypot(.5-ax,.5-ay)
    put(aa(.36-rc),sea); put(aa(.29-rc),cream); put(aa(.235-rc),ink); put(aa(.10-rc),clay)
    # eight petal star in the centre
    th=np.arctan2(fv-.5,fu-.5); star=.205+.075*np.cos(4*th); star2=.13+.05*np.cos(4*th+np.pi)
    put(aa(star-r),ink); put(aa(star2-r),cream); put(aa(.045-r),clay)
    tone=rs.randn(n,n)[iv,iu]; patch=noise(6,6,33); sp=noise(330,330,34,octaves=2); wear=noise(12,12,35,octaves=5)
    g=1+.035*tone+.03*patch+.025*sp; C=C*g[...,None]
    w=.12*smooth(.3,1.8,wear); C=C*(1-w[...,None])+lin('d9d2c4')*w[...,None]
    d=np.minimum(.5-ax,.5-ay)*200; j=1-smooth(.5,1.1,d); C=C*(1-j[...,None])+lin('a89f90')*j[...,None]
    save('floor_cement.png',C); gray('floor_cement_h.png',.8-.6*j+.03*sp); gray('floor_cement_r.png',.42+.05*wear+.03*patch+.25*j)
travertine(); travertine('deck',9.,.62,('cbb896','b49e7a','d9c9ab'),.085); oak(); cement()
W=1200; im=Image.new('RGB',(W*3,W))
for i,k in enumerate(['travertine','oak','cement']): im.paste(Image.open(OUT+f'floor_{k}.png').resize((W,W),3),(i*W,0))
im.save(OUT+'../raw/tex_preview.png')
