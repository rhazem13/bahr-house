"""The house: walls, arches, floors, ceiling, terrace, pool, land. X right, Y to the sea, Z up, metres."""
from lib import *
ZC=3.35; T=.42
def arch_wall(name,x0,x1,z1,arches,y0,y1,mat,axis='X',z0=0.,niches=()):
    """wall slab along x with real arched openings; arches = (centre,width,crown,sill,shape)"""
    bm=bmesh.new(); N=40
    def outline(c,w,h,sill,kind='arch'):
        r=w/2
        if kind=='rect': return [(c-r,sill),(c+r,sill),(c+r,h),(c-r,h)]
        return [(c-r,sill),(c+r,sill)]+[(c+r*math.cos(pi*k/N),h-r+r*math.sin(pi*k/N)) for k in range(N+1)]
    # 2D fill through curve object: outer loop + holes
    cu=D.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=(y1-y0)/2; cu.bevel_depth=0
    def spl(P):
        s=cu.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for p,q in zip(s.points,P): p.co=(q[0],q[1],0,1)
    # doors reaching the floor become notches of the outer loop
    out=[(x0,z0)]
    for a in sorted(arches):
        if a[3]<=z0+1e-6: o=outline(*a); out+=[o[0]]+o[2:][::-1][:]+[o[1]] if (len(a)<5 or a[4]=='arch') else [o[0],o[3],o[2],o[1]]
    out+=[(x1,z0),(x1,z1),(x0,z1)]; clean=[out[0]]
    for p in out[1:]:
        if math.dist(p,clean[-1])>1e-4: clean.append(p)
    spl(clean)
    for a in arches:
        if a[3]>z0+1e-6: spl(outline(*a))
    tmp=D.objects.new(name+'c',cu); link(tmp); bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); me=D.meshes.new_from_object(tmp.evaluated_get(dg),depsgraph=dg); D.objects.remove(tmp)
    me.materials.clear(); me.materials.append(mat); o=link(D.objects.new(name,me))
    # curve plane XY → XZ, extrude along Y
    M=Matrix(((1,0,0,0),(0,0,-1,(y0+y1)/2),(0,1,0,0),(0,0,0,1)))
    if axis=='Y': M=Matrix(((0,0,1,(y0+y1)/2),(1,0,0,0),(0,1,0,0),(0,0,0,1)))
    me.transform(M); me.update()
    bmm=bmesh.new(); bmm.from_mesh(me); bmesh.ops.remove_doubles(bmm,verts=bmm.verts,dist=1e-4); bmesh.ops.dissolve_limit(bmm,angle_limit=.02,verts=bmm.verts,edges=bmm.edges); bmesh.ops.recalc_face_normals(bmm,faces=bmm.faces); bmm.to_mesh(me); bmm.free()
    return bev(o,.018,4,.7)
def build_shell():
    W=plaster('plaster','f0eae0',1); acc=plaster('plasterA','efe8dc',4,amp=1.3); ext=plaster('plasterX','f3efe7',0,amp=1.6)
    fl=floor_mat('floor','travertine',2)
    # sea wall, one piece from living to bedroom
    arch_wall('wall_sea',-4.62,15.0,3.9,[(-2.6,1.9,2.85,0),(0,1.9,2.85,0),(2.6,1.9,2.85,0),(7.1,2.6,2.95,0),(12.3,2.6,2.95,0)],4,4+T,W)
    arch_wall('wall_left',-4.42,4.05,3.9,[(-1.7,1.55,2.7,0),(1.5,1.55,2.7,0)],-4.62,-4.2,W,'Y')
    arch_wall('wall_back',-4.62,15.0,3.9,[(-2.75,1.15,2.45,0),(8.6,1.5,2.35,1.05,'rect')],-4.42,-4,W)
    # accent wall behind the sofa, with the kitchen arch
    arch_wall('wall_kit',-4.05,4.05,3.4,[(1.75,2.5,2.8,0)],4.2,4.55,acc,'Y')
    arch_wall('wall_bed',-4.05,4.05,3.4,[(1.6,1.15,2.5,0)],9.75,10.1,W,'Y')
    arch_wall('wall_right',-4.42,4.05,3.9,[],14.6,15.0,W,'Y')
    # floor and roof
    box('floor',(19.4,8.6,.1),(5.2,0.1,-.05),fl,b=0)
    box('ceiling',(19.6,8.8,.3),(5.19,0,ZC+.15),W,b=0)
    ok=oak('Y',tone='a98e6c',dark='74583c',name='beam',rough=.6)
    for i in range(7): 
        o=box('beam',(.13,8.1,.17),(-3.6+i*1.2,0,ZC-.075),ok,b=.008); wobble(o,.004,i)
    for i in range(4): o=box('beam',(.13,8.1,.17),(5.35+i*1.2,0,ZC-.075),ok,b=.008); wobble(o,.004,i+9)
    for i in range(4): o=box('beam',(.13,8.1,.17),(10.6+i*1.2,0,ZC-.075),ok,b=.008); wobble(o,.004,i+19)
    # skirting shadow-gap: thin plinth
    # parapet and terrace
    dk=floor_mat('deck','deck',12,bump=.004)
    box('terrace',(26,4.6,.12),(4,6.7,-.08),dk,b=0); box('deckL',(6.4,17,.12),(-7.8,.5,-.081),dk,b=0)
    stone=simple('coping','e2d8c6',.6,var=.12,bump=.001,bscale=50)
    # pool
    pt=pooltile(); x0,x1,y0,y1=-3.6,6.4,9.0,12.4
    box('poolfloor',(x1-x0+.4,y1-y0+.4,.1),((x0+x1)/2,(y0+y1)/2,-1.5),pt,b=0)
    box('poolS',(x1-x0+.4,.2,1.5),((x0+x1)/2,y0-.1,-.79),pt,b=0); box('poolN',(x1-x0+.4,.2,1.36),((x0+x1)/2,y1+.1,-.79),pt,b=.01)
    box('poolW',(.2,y1-y0,1.5),(x0-.1,(y0+y1)/2,-.79),pt,b=0); box('poolE',(.2,y1-y0,1.5),(x1+.1,(y0+y1)/2,-.79),pt,b=0)
    for a in [((x1-x0+1.,.42,.06),((x0+x1)/2,y0-.2,0)),((.5,y1-y0+.1,.06),(x0-.25,(y0+y1)/2+.05,0)),((.5,y1-y0+.1,.06),(x1+.25,(y0+y1)/2+.05,0))]: box('coping',*a,stone,b=.012)
    wm=newmat('poolwater',7); n=NT(wm); p=n('NewGeometry').outputs['Position']
    h=n.math('ADD',n.math('MULTIPLY',n.noise(p,2.2,3,.5,.6),.05),n.math('MULTIPLY',n.noise(p,7,2,.5,.5),.012)); lp=n('LightPath')
    n.out(n('MixShader',i_0=lp.outputs['Is Shadow Ray'],i_1=n('BsdfGlass',i_Color=(.86,.97,.97,1),i_IOR=1.33,i_Normal=n.bump(h,1.,.35)).outputs[0],i_2=n('BsdfTransparent',i_Color=(.8,.95,.96,1)).outputs[0]))
    mesh('poolwater',[(x0,y0,-.1),(x1,y0,-.1),(x1,y1+.2,-.1),(x0,y1+.2,-.1)],[(0,1,2,3)],wm)
    # deck around the pool sides
    box('deckP1',(7.0,3.6,.12),(-7.6,10.7,-.08),dk,b=0); box('deckP2',(9.5,3.6,.12),(11.65,10.7,-.08),dk,b=0)
    # garden walls
    arch_wall('gardenL',-6,8.6,1.9,[(1.2,1.1,1.75,0)],-11.0,-10.7,ext,'Y',z0=-.1)
    land()
    # soft dunes behind the garden and the back court
    box('court',(26,8,.1),(4,-8.4,-.08),dk,b=0); box('courtwall',(26,.3,2.6),(4,-12.4,1.2),ext,b=.02)
def wobble(o,a,seed):
    s=o.modifiers.new('sd','SUBSURF') if False else None
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>1],cuts=16)
    for v in bm.verts: v.co+=mn.noise_vector(v.co*1.7+Vector((seed*5,0,0)))*a
    bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
def pooltile():
    m=newmat('pooltile',13); n=NT(m); p=n('NewGeometry').outputs['Position']
    s=n('SeparateXYZ',i_Vector=p); T=.1; g=[]
    for i in range(3):
        f=n.math('ABSOLUTE',n.math('SUBTRACT',n.math('FRACT',n.math('DIVIDE',s.outputs[i],T)),.5)); g.append(n.math('GREATER_THAN',f,.475))
    v=n('TexWhiteNoise',i_Vector=n('VectorMath',operation='FLOOR',i_0=n.map(p,(1/T,)*3)).outputs[0]).outputs[0]
    c=n.mix(v,lin('5fa9ac'),lin('86c4c1')); j=n.math('MAXIMUM',g[0],g[1])
    n.out(n('BsdfPrincipled',i_Base_Color=n.mix(n.math('MULTIPLY',j,.5),c,lin('d8e0d8')),i_Roughness=.25)); return m
SEA=-4.6
def shore(x): return 38+3.5*math.sin(x*.045+.6)+1.6*math.sin(x*.13+2)
def height(x,y):
    s=shore(x); t=min(1,max(0,(y-12.7)/8)); base=-.4-2.6*t*t*(3-2*t); b2=(y-20)/(s-20); 
    if y>20: base=-3.0+(SEA+3.0)*max(0,b2)**.8 if b2<1 else SEA-.12*(y-s)
    dune=1.1*mn.noise(Vector((x*.09,y*.13,3)))*math.exp(-((y-19)/6)**2)+.22*mn.noise(Vector((x*.5,y*.5,1)))*min(1,max(0,(s-y)/8))*t
    return base+dune+.03*mn.noise(Vector((x*2,y*2,0)))*min(1,max(0,(s-y)/3))
def land():
    sand=newmat('sand',11); n=NT(sand); p=n('NewGeometry').outputs['Position']; z=n('SeparateXYZ',i_Vector=p).outputs[2]
    a=n.noise(p,.35,6,.6); f=n.noise(p,9,6,.7); wet=n('MapRange',i_Value=z,**{'i_From_Min':SEA-.02,'i_From_Max':SEA+.22,'i_To_Min':1.,'i_To_Max':0.}).outputs[0]
    c=n.mix(n.ramp(a,[(.35,(0,0,0)),(.65,(1,1,1))]),lin('dccdb0'),lin('cdb890')); c=n.mix(1.,c,n.ramp(f,[(.3,(.86,)*3),(.7,(1.05,)*3)]),'MULTIPLY'); c=n.mix(n.math('MULTIPLY',wet,.65),c,lin('a88f6b'))
    n.out(n('BsdfPrincipled',i_Base_Color=c,i_Roughness=.95,i_Normal=n.bump(f,.03,.6)))
    xs=np.concatenate([-np.geomspace(1,260,60)[::-1],[0],np.geomspace(1,260,60)]); ys=np.concatenate([np.linspace(12.62,36,70),np.linspace(36.4,60,40)])
    v=[(x,y,height(x,y)) for x in xs for y in ys]; m=len(ys); f=[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(len(xs)-1) for j in range(m-1)]
    mesh('sand',v,f,sand,True)
    # land behind and to the sides
    v=[(-260,-200,-1.75),(260,-200,-1.75),(260,12.7,-1.75),(-260,12.7,-1.75)]; mesh('ground',v,[(0,1,2,3)],sand)
    sm=newmat('seabounce',10); n=NT(sm); n.out(n('BsdfPrincipled',i_Base_Color=lin('1f7f8e'),i_Roughness=.18,i_Specular_IOR_Level=.5))
    s=mesh('sea',[(-3000,30,SEA),(3000,30,SEA),(3000,6000,SEA),(-3000,6000,SEA)],[(0,1,2,3)],sm); s.visible_camera=False; s.visible_shadow=False
    # dune grass
    rs=np.random.RandomState(5); fr=[]
    for k in range(260):
        x=rs.uniform(-30,42); y=rs.normal(17.5,2.4); 
        if y<13.4 or y>27: continue
        z=height(x,y); h=rs.uniform(.35,.95)
        for b in range(rs.randint(30,60)):
            a=rs.uniform(0,2*pi); l=rs.uniform(.15,.75); fr.append(((x+rs.normal()*.10,y+rs.normal()*.10,z-.03),(math.cos(a)*l,math.sin(a)*l,1),(-math.cos(a),-math.sin(a),l)))
    scatter_leaves('dunegrass',fr,leafmat('grass','8f9a63','b5ac74',back='a5a877',trans=.3),.75,.012,curl=.35,fold=.3,n=4,var=.5,seed=3)
