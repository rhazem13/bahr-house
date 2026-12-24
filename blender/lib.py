import bpy, bmesh, math, numpy as np, random
from mathutils import Vector, Matrix, Euler, noise as mn
TEX='H:/Work/Personal/night-three/bahr/tex/'
D=bpy.data; pi=math.pi
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def lin(h,a=True):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; c=[x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in c]
    return (*c,1) if a else c
def link(o): bpy.context.scene.collection.objects.link(o); return o
# ------------------------------------------------------------------ nodes
class NT:
    def __init__(s,m): s.t=m.node_tree; s.t.nodes.clear()
    def __call__(s,kind,_out=0,**kw):
        n=s.t.nodes.new('ShaderNode'+kind); ins={}
        for k,v in kw.items():
            if k[0]=='_': continue
            if hasattr(n,k) and not k.startswith('i_'): setattr(n,k,v)
            else: ins[k[2:] if k.startswith('i_') else k]=v
        for k,v in ins.items():
            key=int(k) if k.isdigit() else k.replace('_',' ')
            sock=n.inputs[key]
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,sock)
            elif isinstance(v,bpy.types.Node): s.t.links.new(v.outputs[0],sock)
            else: sock.default_value=v
        return n
    def math(s,op,a,b=0.,c=0.,clamp=False): return s('Math',operation=op,use_clamp=clamp,i_0=a,i_1=b,i_2=c).outputs[0]
    def mix(s,f,a,b,blend='MIX'):
        n=s.t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=blend
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[2]
    def ramp(s,f,stops,interp='LINEAR'):
        n=s.t.nodes.new('ShaderNodeValToRGB'); s.t.links.new(f,n.inputs[0]); e=n.color_ramp.elements; n.color_ramp.interpolation=interp
        while len(e)<len(stops): e.new(.5)
        for el,(p,c) in zip(e,stops): el.position=p; el.color=c if len(c)==4 else (*c,1)
        return n.outputs[0]
    def out(s,sh): 
        o=s.t.nodes.new('ShaderNodeOutputMaterial'); s.t.links.new(sh if isinstance(sh,bpy.types.NodeSocket) else sh.outputs[0],o.inputs[0])
    def noise(s,co,scale,detail=4,rough=.55,dist=0.,color=False):
        n=s('TexNoise',i_Vector=co,i_Scale=scale,i_Detail=detail,i_Roughness=rough,i_Distortion=dist); return n.outputs[1 if color else 0]
    def map(s,co,scale=(1,1,1),rot=(0,0,0),loc=(0,0,0)): return s('Mapping',i_Vector=co,i_Scale=scale,i_Rotation=rot,i_Location=loc).outputs[0]
    def bump(s,h,dist,strength=1.,normal=None):
        k=dict(i_Height=h,i_Distance=dist,i_Strength=strength)
        if normal is not None: k['i_Normal']=normal
        return s('Bump',**k).outputs[0]
def newmat(name,id=0):
    m=D.materials.new(name); m['mid']=id; return m
def simple(name,col,rough=.5,metal=0,id=0,spec=.5,var=.0,bump=0,bscale=60,coat=0,sheen=0,trans=0):
    if name in D.materials: return D.materials[name]
    m=newmat(name,id); n=NT(m); g=n('TexCoord'); co=g.outputs['Object']; c=lin(col) if isinstance(col,str) else col
    kw={}
    if var:
        v=n.noise(co,9,6,.6); c=n.mix(1.,c,n.ramp(v,[(.25,(1-var,)*3),(.75,(1+var*.4,)*3)]),'MULTIPLY')
        sm=n.noise(co,23,5,.65); rough=n('MapRange',i_Value=sm,**{'i_From_Min':.3,'i_From_Max':.7,'i_To_Min':max(.03,rough-.08),'i_To_Max':min(1,rough+.1)}).outputs[0]
    if bump: kw['i_Normal']=n.bump(n.noise(co,bscale,4),bump)
    n.out(n('BsdfPrincipled',**{'i_Base_Color':c,'i_Roughness':rough,'i_Metallic':metal,'i_Specular_IOR_Level':spec,'i_Coat_Weight':coat,'i_Coat_Roughness':.08,'i_Sheen_Weight':sheen,'i_Transmission_Weight':trans},**kw)); return m
def oak(axis='X',tone='bb9871',dark='85633f',id=0,name='oak',rough=.42):
    nm=f'{name}{axis}'
    if nm in D.materials: return D.materials[nm]
    m=newmat(nm,id); n=NT(m); g=n('TexCoord'); oi=n('ObjectInfo')
    off=n('VectorMath',operation='SCALE',i_0=(13.,7.,5.),i_Scale=oi.outputs['Random']).outputs[0]
    co=n('VectorMath',operation='ADD',i_0=g.outputs['Object'],i_1=off).outputs[0]
    s={'X':(.5,7,7),'Y':(7,.5,7),'Z':(7,7,.5)}[axis]; f={'X':(4,190,190),'Y':(190,4,190),'Z':(190,190,4)}[axis]
    wp=n.noise(n.map(co,s),.8,3,.5); fb=n.noise(n.map(co,f),1.,3,.6); wd=n.noise(n.map(co,s),2.2,4,.6)
    r=n.math('FRACT',n.math('MULTIPLY',wp,13.)); ring=n.ramp(r,[(0,(0,0,0)),(.72,(1,1,1)),(.95,(.85,)*3),(1,(0,0,0))])
    v=n.math('ADD',n.math('MULTIPLY',ring,.42),n.math('ADD',n.math('MULTIPLY',fb,.42),n.math('MULTIPLY',wd,.22)))
    c=n.ramp(v,[(.22,lin(tone)),(.62,tuple(.5*(a+b) for a,b in zip(lin(tone),lin(dark)))),(.95,lin(dark))])
    tn=n.math('ADD',.9,n.math('MULTIPLY',oi.outputs['Random'],.2)); c=n.mix(1.,c,n('CombineColor',i_0=tn,i_1=tn,i_2=tn).outputs[0],'MULTIPLY')
    n.out(n('BsdfPrincipled',i_Base_Color=c,i_Roughness=n.math('ADD',rough-.1,n.math('MULTIPLY',fb,.25)),i_Normal=n.bump(v,.0012,.5))); return m
def plaster(name='plaster',col='efe9df',id=1,rough=.85,amp=1.):
    if name in D.materials: return D.materials[name]
    m=newmat(name,id); n=NT(m); p=n('NewGeometry').outputs['Position']
    a=n.noise(p,1.1,5,.6,.6); b=n.noise(p,7,6,.62,.4); c=n.noise(p,70,3,.6)
    tr=n.noise(n.map(p,(5,5,1.6),(.3,.2,.5)),3.,4,.7,1.2)
    col=n.mix(1.,lin(col),n.ramp(n.math('ADD',n.math('MULTIPLY',a,.6),n.math('MULTIPLY',tr,.4)),[(.3,(.93,.92,.905)),(.7,(1.03,1.03,1.03))]),'MULTIPLY')
    h=n.math('ADD',n.math('ADD',n.math('MULTIPLY',b,.010*amp),n.math('MULTIPLY',tr,.0045*amp)),n.math('MULTIPLY',c,.0007*amp))
    n.out(n('BsdfPrincipled',i_Base_Color=col,i_Roughness=rough,i_Specular_IOR_Level=.3,i_Normal=n.bump(h,1.,.55))); return m
def fabric(name,col,id=0,scale=520,col2=None,rough=.95,bump=.0011,sheen=.25,slub=.10,coord='Object',weave=True):
    """woven cloth: real over/under thread pattern in object space"""
    if name in D.materials: return D.materials[name]
    m=newmat(name,id); n=NT(m); g=n('TexCoord'); co=g.outputs[coord]
    q=n('SeparateXYZ',i_Vector=n('VectorMath',operation='ADD',i_0=co,i_1=n('VectorMath',operation='SCALE',i_0=n.noise(co,30,2,color=True),i_Scale=.004).outputs[0]).outputs[0])
    geo=n('NewGeometry'); 
    x=n.math('ADD',q.outputs[0],n.math('MULTIPLY',q.outputs[2],.73)); y=n.math('ADD',q.outputs[1],n.math('MULTIPLY',q.outputs[2],.69))
    sx=n.math('SINE',n.math('MULTIPLY',x,scale*2)); sy=n.math('SINE',n.math('MULTIPLY',y,scale*2))
    w=n.math('MULTIPLY',sx,sy); w=n.math('ADD',n.math('MULTIPLY',w,.5),.5)
    sl=n.noise(n.map(co,(8,190,60)),1.,4,.65); sl2=n.noise(n.map(co,(190,8,60)),1.,4,.65); big=n.noise(co,3.,4,.6)
    v=n.math('ADD',n.math('ADD',n.math('MULTIPLY',w,.35),n.math('MULTIPLY',sl,.4)),n.math('MULTIPLY',sl2,.4))
    c=lin(col); c2=lin(col2) if col2 else tuple(x*(1-3*slub) for x in c[:3])+(1,)
    cc=n.mix(n.ramp(v,[(.3,(1,1,1)),(.72,(0,0,0))]),c,c2)
    cc=n.mix(1.,cc,n.ramp(big,[(.3,(.93,)*3),(.7,(1.03,)*3)]),'MULTIPLY')
    wr=n.noise(co,14,3,.5,.8)
    nb=n.bump(wr,.006,.35); nb=n.bump(v,bump,.8,nb)
    n.out(n('BsdfPrincipled',i_Base_Color=cc,i_Roughness=rough,i_Specular_IOR_Level=.2,i_Sheen_Weight=sheen,i_Sheen_Roughness=.5,i_Normal=nb)); return m
def sheer(name='sheer',col='f3ede2',id=9):
    if name in D.materials: return D.materials[name]
    m=newmat(name,id); n=NT(m); co=n('TexCoord').outputs['UV']
    th=n.noise(n.map(co,(400,14,1)),1.,3,.7); 
    d=n('BsdfDiffuse',i_Color=lin(col)); t=n('BsdfTranslucent',i_Color=lin(col)); a=n('MixShader',i_0=.5,i_1=d.outputs[0],i_2=t.outputs[0])
    fc=n('LayerWeight',i_Blend=.35).outputs['Facing']
    op=n.math('ADD',n.math('ADD',.50,n.math('MULTIPLY',fc,.42)),n.math('MULTIPLY',th,.12),clamp=True)
    n.out(n('MixShader',i_0=op,i_1=n('BsdfTransparent').outputs[0],i_2=a.outputs[0])); return m
def floor_mat(name,key,id=2,size=3.6,bump=.0016,spec=.5,tint=None):
    m=newmat(name,id); n=NT(m); p=n('NewGeometry').outputs['Position']; co=n.map(p,(1/size,)*3)
    def img(f,cs):
        i=D.images.load(TEX+f,check_existing=True); i.colorspace_settings.name=cs; t=n('TexImage',i_Vector=co); t.image=i; t.interpolation='Cubic'; return t.outputs[0]
    c=img(f'floor_{key}.png','sRGB'); h=img(f'floor_{key}_h.png','Non-Color'); r=img(f'floor_{key}_r.png','Non-Color')
    if tint: c=n.mix(1.,c,tint,'MULTIPLY')
    big=n.noise(p,.7,3); wear=n.noise(p,3.,6,.7)
    rr=n.math('ADD',r,n('MapRange',i_Value=wear,**{'i_From_Min':.35,'i_From_Max':.7,'i_To_Min':-.05,'i_To_Max':.09}).outputs[0])
    n.out(n('BsdfPrincipled',i_Base_Color=c,i_Roughness=rr,i_Specular_IOR_Level=spec,i_Normal=n.bump(h,bump,.6,n.bump(big,.004,.25)))); return m
def glass(name='glass',col='ffffff',rough=0.,ior=1.45):
    if name in D.materials: return D.materials[name]
    m=newmat(name,0); n=NT(m); g=n('BsdfGlass',i_Color=lin(col),i_Roughness=rough,i_IOR=ior); lp=n('LightPath')
    n.out(n('MixShader',i_0=lp.outputs['Is Shadow Ray'],i_1=g.outputs[0],i_2=n('BsdfTransparent',i_Color=lin(col)).outputs[0])); return m
def emit(name,col,strength,id=0):
    if name in D.materials: return D.materials[name]
    m=newmat(name,id); n=NT(m); n.out(n('Emission',i_Color=lin(col) if isinstance(col,str) else col,i_Strength=strength)); m['lamp']=strength; return m
def leafmat(name,c1,c2,back='9aa88a',rough=.45,trans=.35):
    if name in D.materials: return D.materials[name]
    m=newmat(name,8); n=NT(m); g=n('NewGeometry'); r=g.outputs['Random Per Island']; co=n('TexCoord').outputs['UV']
    v=n('SeparateXYZ',i_Vector=co); mid=n.math('ABSOLUTE',n.math('SUBTRACT',v.outputs[0],.5)); vein=n.ramp(mid,[(0,(1.35,1.3,1.1)),(.05,(1,1,1))])
    c=n.mix(r,lin(c1),lin(c2)); c=n.mix(1.,c,vein,'MULTIPLY'); c=n.mix(g.outputs['Backfacing'],c,lin(back))
    b=n('BsdfPrincipled',i_Base_Color=c,i_Roughness=rough); t=n('BsdfTranslucent',i_Color=n.mix(.5,c,(.35,.5,.08,1)))
    n.out(n('MixShader',i_0=trans,i_1=b.outputs[0],i_2=t.outputs[0])); return m
# ------------------------------------------------------------------ geometry
def mesh(name,v,f,mat=None,smooth=False,loc=(0,0,0),rot=(0,0,0),uv=None):
    me=D.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],[tuple(x) for x in f]); 
    if uv is not None:
        l=me.uv_layers.new(name='UV'); idx=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',idx); l.data.foreach_set('uv',np.asarray(uv,np.float32)[idx].ravel())
    me.validate(); o=D.objects.new(name,me); o.location=loc; o.rotation_euler=rot
    if mat: me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return link(o)
def bev(o,w=.004,seg=3,angle=.6):
    if w:
        b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=angle; b.harden_normals=False
        o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); wn=o.modifiers.new('w','WEIGHTED_NORMAL'); wn.keep_sharp=False
    return o
def box(name,size,loc,mat,rot=(0,0,0),b=.004,seg=3):
    x,y,z=[s/2 for s in size]
    v=[(sx*x,sy*y,sz*z) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    return bev(mesh(name,v,f,mat,loc=loc,rot=rot),b,seg)
def lathe(name,prof,mat,loc=(0,0,0),seg=64,rot=(0,0,0),wob=0.,sub=0,closed=False):
    v=[];f=[];n=len(prof); r0=random.random()*9
    for i in range(seg):
        a=2*pi*i/seg
        for j,(r,z) in enumerate(prof):
            k=1+wob*(mn.noise(Vector((math.cos(a)*1.2+r0,math.sin(a)*1.2,z*9+r0)))) if wob else 1
            v.append((r*k*math.cos(a),r*k*math.sin(a),z))
    for i in range(seg):
        for j in range(n-1 if not closed else n):
            a=i*n+j; b=((i+1)%seg)*n+j; c=((i+1)%seg)*n+(j+1)%n; d=i*n+(j+1)%n; f.append((a,b,c,d))
    o=mesh(name,v,f,mat,True,loc,rot)
    w=o.modifiers.new('m','WELD'); w.merge_threshold=1e-5
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    return o
def tube(name,pts,r,mat,res=10,smooth=True,taper=None,cyclic=False,loc=(0,0,0),rot=(0,0,0)):
    """swept tube with parallel transport; r scalar or list"""
    P=[Vector(p) for p in pts]; n=len(P); R=r if isinstance(r,(list,tuple)) else [r]*n; v=[];f=[]
    t=[((P[(i+1)%n] if cyclic else P[min(i+1,n-1)])-(P[i-1] if (cyclic or i) else P[0])).normalized() for i in range(n)]
    u=t[0].orthogonal().normalized()
    for i in range(n):
        u=(u-t[i]*u.dot(t[i])).normalized(); w=t[i].cross(u)
        for k in range(res): a=2*pi*k/res; v.append(P[i]+(u*math.cos(a)+w*math.sin(a))*R[i])
    m=n if cyclic else n-1
    for i in range(m):
        for k in range(res): a=i*res+k; b=i*res+(k+1)%res; j=(i+1)%n; f.append((a,b,j*res+(k+1)%res,j*res+k))
    if not cyclic: f.append(tuple(range(res))[::-1]); f.append(tuple((n-1)*res+k for k in range(res)))
    return mesh(name,v,f,mat,smooth,loc,rot)
def spline(ctrl,n=24):
    P=[Vector(p) for p in ctrl]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; out=[]
    for i in range(1,len(P)-2):
        for k in range(n):
            t=k/n; a,b,c,d=P[i-1:i+3]; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out+[P[-2]]
def dup(o,loc=None,rot=None,scale=None,mat=None):
    q=o.copy(); 
    if mat: q.data=o.data.copy(); q.data.materials.clear(); q.data.materials.append(mat)
    if loc is not None: q.location=loc
    if rot is not None: q.rotation_euler=rot
    if scale is not None: q.scale=scale if hasattr(scale,'__len__') else (scale,)*3
    return link(q)
def group(objs,loc=(0,0,0),rotz=0.,name='grp'):
    """bake a rigid move on a list of objects"""
    bpy.context.view_layer.update()
    M=Matrix.Translation(loc)@Matrix.Rotation(rotz,4,'Z')
    for o in objs: o.matrix_world=M@o.matrix_world
    return objs
def copygroup(objs,loc,rotz=0.):
    bpy.context.view_layer.update(); return group([dup_keep(o) for o in objs],loc,rotz)
def dup_keep(o): q=o.copy(); return link(q)
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=D.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg); o.modifiers.clear(); o.data=me; return o
def sim(objs_after,frames):
    s=bpy.context.scene
    for f in range(1,frames+1): s.frame_set(f)
def cushion(name,w,d,h,mat,seed=0,pressure=3.,shrink=-.08,res=44,frames=34,pipe=True,crush=0.,loc=(0,0,0),rot=(0,0,0),bend=8):
    """two sewn panels blown up by the cloth solver: gives real seam wrinkles"""
    random.seed(seed); nx=res; ny=max(8,int(res*d/w)); v=[];f=[]
    def sidx(i,j,s): 
        if i in(0,nx) or j in(0,ny): s=0
        return key.setdefault((i,j,s),len(key))
    key={}; co={}
    for s in(0,1):
        for i in range(nx+1):
            for j in range(ny+1):
                k=sidx(i,j,s); x=(i/nx-.5)*w; y=(j/ny-.5)*d; e=min(1,8*min(i/nx,1-i/nx,j/ny,1-j/ny)); 
                # rounded corners
                co[k]=(x,y,(1 if s else -1)*h*.5*(e**.6)*.6*(0 if (i in(0,nx) or j in(0,ny)) else 1)+random.uniform(-.001,.001))
    for s in(0,1):
        for i in range(nx):
            for j in range(ny):
                q=(sidx(i,j,s),sidx(i+1,j,s),sidx(i+1,j+1,s),sidx(i,j+1,s)); f.append(q if s else q[::-1])
    o=mesh(name,[co[k] for k in range(len(co))],f,mat,True)
    c=o.modifiers.new('c','CLOTH'); st=c.settings; st.quality=6; st.mass=.25; st.tension_stiffness=22; st.compression_stiffness=22; st.shear_stiffness=6; st.bending_stiffness=bend*.05
    st.use_pressure=True; st.uniform_pressure_force=pressure; st.shrink_min=shrink; st.effector_weights.gravity=0; c.collision_settings.use_collision=False; c.point_cache.frame_end=frames
    sim(o,frames); apply(o); bpy.context.scene.frame_set(1)
    su=o.modifiers.new('s','SUBSURF'); su.levels=su.render_levels=1
    if crush: # karate-chop dent
        for vv in o.data.vertices:
            t=math.exp(-(vv.co.x/(w*.22))**2)*max(0,vv.co.y/d+.5)**2; vv.co.y-=t*crush
    o.location=loc; o.rotation_euler=rot; return o
def drape(name,w,d,mat,loc,colliders,rot=(0,0,0),res=.02,frames=60,thick=.004,quality=8,bend=.4,seed=0,mass=.3,friction=15,wr=.004):
    nx=int(w/res); ny=int(d/res); random.seed(seed)
    v=[((i/nx-.5)*w,(j/ny-.5)*d,wr*3*mn.noise(Vector((i*.07+seed,j*.07,seed)))) for i in range(nx+1) for j in range(ny+1)]
    f=[(i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1) for i in range(nx) for j in range(ny)]
    uv=[(i/nx*w,j/ny*d) for i in range(nx+1) for j in range(ny+1)]
    o=mesh(name,v,f,mat,True,loc,rot,uv); tmp=[]
    for c in colliders:
        if not any(m.type=='COLLISION' for m in c.modifiers): c.modifiers.new('col','COLLISION'); tmp.append(c); c.collision.thickness_outer=.004; c.collision.cloth_friction=friction
    c=o.modifiers.new('c','CLOTH'); st=c.settings; st.quality=quality; st.mass=mass; st.tension_stiffness=18; st.compression_stiffness=18; st.shear_stiffness=5; st.bending_stiffness=bend; st.air_damping=1.2
    c.collision_settings.distance_min=.006; c.collision_settings.collision_quality=3; c.collision_settings.use_self_collision=True; c.collision_settings.self_distance_min=.006; c.point_cache.frame_end=frames
    sim(o,frames); apply(o); bpy.context.scene.frame_set(1)
    for c in tmp: c.modifiers.remove([m for m in c.modifiers if m.type=='COLLISION'][0])
    s=o.modifiers.new('t','SOLIDIFY'); s.thickness=thick; s.offset=0; su=o.modifiers.new('s','SUBSURF'); su.levels=su.render_levels=1
    return o
def curtain(name,width,height,mat,loc,rotz=0,folds=9,depth=.07,seed=0,gather=.0,wind=0.,hem=.04):
    """pleated panel, hung from its top edge; pleats open downwards and wander"""
    nx=folds*18; nz=70; v=[];uv=[]; r=Vector((seed*3.1,seed*7.7,0))
    for i in range(nx+1):
        u=i/nx
        for j in range(nz+1):
            t=j/nz  # 0 top
            ph=folds*2*pi*u+1.1*mn.noise(Vector((u*4+seed,t*1.2,seed)))*(.4+t)+.5*math.sin(u*17+seed)
            a=depth*(.55+.45*t)*(1+.55*mn.noise(Vector((u*folds*.7,t*.9,seed+4))))
            sn=math.sin(ph); y=a*(sn*(1.25-.25*sn*sn))+.018*mn.noise(Vector((u*30,t*5,seed)))*t
            x=(u-.5)*width*(1-gather*math.sin(pi*min(1,t*1.15))**2)+a*.35*math.cos(ph*1+.4)*(.3+t)
            y+=wind*t*t*(.6+.6*mn.noise(Vector((u*2.3,t*1.1,seed+9)))); x+=wind*.25*t*t
            z=-height*t+(abs(wind)*.22*t*t)
            if t>.985: z+=.0
            v.append((x,y,z)); uv.append((u*width*2,t*height))
    f=[(i*(nz+1)+j,i*(nz+1)+j+1,(i+1)*(nz+1)+j+1,(i+1)*(nz+1)+j) for i in range(nx) for j in range(nz)]
    return mesh(name,v,f,mat,True,loc,(0,0,rotz),uv)
def leaf_shape(L,W,curl=.15,fold=.25,n=6,tip=1.6):
    """points across/along: returns verts (x across, y along, z up), faces, uv"""
    v=[];f=[];uv=[]
    for i in range(n+1):
        t=i/n; w=W*.5*(math.sin(pi*t**(.8))**.75)*(1-t**6*.3); z=-curl*L*t*t
        for k,s in enumerate((-1,0,1)): v.append((s*w,t*L,z+abs(s)*w*fold)); uv.append((s*.5+.5,t))
    for i in range(n):
        for k in(0,1): a=i*3+k; f.append((a,a+1,a+4,a+3))
    return np.array(v),f,uv
def scatter_leaves(name,frames,mat,L,W,curl=.15,fold=.25,n=5,var=.35,seed=1):
    """frames: list of (pos, dir, up). one merged mesh"""
    rs=np.random.RandomState(seed); V=[];F=[];U=[]; b,f,uv=leaf_shape(1,W/L,curl,fold,n); m=len(b)
    for k,(p,d,u) in enumerate(frames):
        d=Vector(d).normalized(); u=Vector(u); x=d.cross(u); x=x.normalized() if x.length>1e-4 else d.orthogonal().normalized(); z=x.cross(d)
        s=L*(1+var*rs.uniform(-1,1)); M=np.array([x,d,z]).T
        V.append((b*s)@M.T+np.array(p)); F+= [tuple(i+k*m for i in q) for q in f]; U+=uv
    return mesh(name,np.concatenate(V),F,mat,True,uv=U)
def tree(name,base,H,trunk_r,mat_bark,mat_leaf,seed=1,levels=4,leafL=.055,leafW=.013,spread=.75,leaves_per=26,trunk=.35,crown=1.,tips=3,droop=.1):
    rnd=random.Random(seed); frames=[]; tubes=[]
    def grow(p,d,L,r,l):
        pts=[Vector(p)]; q=Vector(p); d=Vector(d).normalized(); n=7
        for i in range(n):
            d=(d+Vector((rnd.uniform(-1,1),rnd.uniform(-1,1),rnd.uniform(-.6,1)*.7))*.17-Vector((0,0,droop*(1-l/levels)))).normalized(); q=q+d*(L/n); pts.append(q.copy())
        tubes.append((pts,[max(.0015,r*(1-.45*i/n)) for i in range(n+1)],l))
        if l<=1:
            for k in range(leaves_per):
                t=rnd.uniform(.05,1); i=min(n-1,int(t*n)); pp=pts[i].lerp(pts[i+1],t*n-i); a=rnd.uniform(0,2*pi); s=d.orthogonal().normalized(); s=Matrix.Rotation(a,3,d)@s
                frames.append((pp,(d*.7+s*rnd.uniform(.5,1.)).normalized(),(s*-.3+d*.5+Vector((0,0,1))*rnd.uniform(.2,1)).normalized()))
        if l>0:
            for k in range(tips+(1 if l==levels else 0)):
                t=rnd.uniform(.45,1) if k else 1; i=min(n,int(t*n)); a=rnd.uniform(0,2*pi); s=Matrix.Rotation(a+k*2.4,3,d)@d.orthogonal().normalized()
                grow(pts[i],d*(1-spread*.5)+s*spread*rnd.uniform(.6,1.1)*crown+Vector((0,0,.12)),L*rnd.uniform(.55,.8),r*rnd.uniform(.45,.62),l-1)
    grow((0,0,0),(.08,.03,1),H*trunk,trunk_r,levels)
    V=[];F=[];off=0
    for pts,rr,l in tubes:
        res={levels:14,levels-1:9}.get(l,4 if l<1 else 6)
        o=tube('_t',pts,rr,None,res); me=o.data; vv=[v.co.copy() for v in me.vertices]
        if l==levels:
            for v in vv: k=1+.22*mn.noise(v*9+Vector((seed,0,0))); c=pts[min(range(len(pts)),key=lambda i:(pts[i]-v).length)]; v[:]=c+(v-c)*k
        V+=vv; F+=[tuple(i+off for i in p.vertices) for p in me.polygons]; off+=len(vv); D.objects.remove(o); D.meshes.remove(me)
    b=mesh(name+'_wood',V,F,mat_bark,True,base); lf=scatter_leaves(name+'_leaves',frames,mat_leaf,leafL,leafW,seed=seed); lf.location=base; return [b,lf]
def bark(name='bark',c1='6f6456',c2='a59a88'):
    if name in D.materials: return D.materials[name]
    m=newmat(name,0); n=NT(m); co=n('TexCoord').outputs['Object']; a=n.noise(n.map(co,(26,26,5)),1.,6,.7,.8); 
    n.out(n('BsdfPrincipled',i_Base_Color=n.ramp(a,[(.3,lin(c1)),(.7,lin(c2))]),i_Roughness=.9,i_Normal=n.bump(a,.012,.9))); return m
def curves(name,pts,rad,mat,cols=None,loc=(0,0,0)):
    """pts: (n,k,3)"""
    n,k,_=pts.shape; h=D.hair_curves.new(name); h.add_curves([k]*n); h.attributes['position'].data.foreach_set('vector',pts.astype(np.float32).ravel())
    r=h.attributes.new('radius','FLOAT','POINT') if 'radius' not in h.attributes else h.attributes['radius']; r.data.foreach_set('value',np.broadcast_to(rad,(n,k)).astype(np.float32).ravel())
    if cols is not None: a=h.attributes.new('tint','FLOAT_VECTOR','CURVE'); a.data.foreach_set('vector',cols.astype(np.float32).ravel())
    h.materials.append(mat); o=D.objects.new(name,h); o.location=loc; return link(o)
