import struct,numpy as np
def read(path):
    """uncompressed multi-part scanline EXR -> {channel: float32 array}"""
    m=np.memmap(path,np.uint8,'r'); b=m[:200000].tobytes(); assert b[:4]==b'v/1\x01'; i=8; parts=[]
    def cs():
        nonlocal i
        e=b.index(b'\0',i); s=b[i:e].decode(); i=e+1; return s
    while b[i]!=0:
        at={}
        while (n:=cs()): cs(); z=struct.unpack_from('<I',b,i)[0]; at[n]=b[i+4:i+4+z]; i+=4+z
        parts.append(at)
    i+=1; out={}
    for at in parts:
        ch=[]; d=at['channels']; j=0
        while d[j]!=0: e=d.index(b'\0',j); ch.append((d[j:e].decode(),struct.unpack_from('<I',d,e+1)[0])); j=e+17
        x0,y0,x1,y1=struct.unpack('<4i',at['dataWindow']); w,h=x1-x0+1,y1-y0+1; assert at['compression']==b'\0'
        n=struct.unpack('<I',at['chunkCount'])[0]; assert n==h; off=np.frombuffer(m[i:i+8*n].tobytes(),np.uint64).astype(np.int64); i+=8*n
        line=sum(2 if t==1 else 4 for _,t in ch)*w
        if (np.diff(off)==line+12).all(): raw=m[off[0]:off[0]+(line+12)*h].reshape(h,line+12)[:,12:]
        else: raw=np.stack([m[o+12:o+12+line] for o in off])
        p=0
        for nm,t in ch: s=2 if t==1 else 4; out[nm]=np.ascontiguousarray(raw[:,p:p+s*w]).view({1:np.float16,2:np.float32}[t]).astype(np.float32); p+=s*w
    return out
def rgb(d,name,c='RGB'):
    k=[k for k in d if k.endswith('.'+name+'.'+c[0])][0][:-1]; return np.stack([d[k+x] for x in c],-1)
def blur(a,r):
    h,w=a.shape; g=np.exp(-2*(np.pi*r)**2*(np.fft.fftfreq(h)[:,None]**2+np.fft.rfftfreq(w)[None]**2)); return np.fft.irfft2(np.fft.rfft2(a)*g,s=a.shape)
