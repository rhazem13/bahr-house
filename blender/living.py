from lib import *
def sofa(L,mat,seed=0,nseat=2,depth=1.0):
    """local: length on X, front to -Y, origin floor centre"""
    o=[]; ok=oak('X'); H=.40
    o.append(box('sofabase',(L-.02,depth-.06,.17),(0,0,.175),mat,b=.035,seg=5))
    for x in(-L/2+.16,L/2-.16):
        for y in(-depth/2+.14,depth/2-.14): o.append(box('leg',(.05,.05,.10),(x,y,.05),oak('Z',tone='8a6238',dark='5b3b20',name='oakD'),b=.006))
    arm=cushion('arm',.62,depth-.02,.26,mat,seed+1,pressure=3.4,shrink=-.02,res=30,bend=30)
    for s in(-1,1):
        a=dup(arm,(s*(L/2-.12),0,.42),(0,pi/2,0)); a.scale=(.72,1,1); o.append(a)
        o.append(box('armcore',(.13,depth-.14,.34),(s*(L/2-.12),0,.40),mat,b=.05,seg=5))
    D.objects.remove(arm)
    back=box('backcore',(L-.3,.16,.44),(0,depth/2-.11,.45),mat,b=.06,seg=5); o.append(back)
    w=(L-.5)/nseat
    for i in range(nseat):
        x=-(L-.5)/2+w*(i+.5)
        c=cushion('seat',w*1.07,.86,.30,mat,seed+10+i,pressure=2.6,shrink=-.018,res=46,bend=30); c.location=(x,-.09,.375); c.scale=(1,1,.86); o.append(c)
        c=cushion('back',w*1.05,.60,.26,mat,seed+20+i,pressure=2.0,shrink=-.03,res=42,bend=18); c.location=(x,depth/2-.27,.70); c.rotation_euler=(pi/2-.24,0,random.uniform(-.03,.03)); o.append(c)
    return o
def lounge(mat,seed=0):
    """low oak armchair with woven cord back and linen cushion, front to -Y"""
    o=[]; ok=oak('Z'); oy=oak('Y'); ox=oak('X'); W=.70
    for s in(-1,1):
        x=s*W/2
        o.append(tube('leg',spline([(x,-.34,.0),(x,-.335,.3),(x,-.32,.555)],8),[.017]*4+[.019]*13,ok,14))
        o.append(tube('legb',spline([(x,.36,0),(x,.30,.28),(x,.33,.5),(x*.97,.47,.80)],8),[.019]*25,ok,14))
        a=tube('armr',spline([(x,-.40,.575),(x*1.03,-.2,.59),(x*1.03,.12,.575),(x,.36,.555)],8),[.012]+[.024]*23+[.014],oy,16); a.scale=(1,1,1); 
        for v in a.data.vertices: v.co.z=.58+(v.co.z-.58)*.62; v.co.x=x+(v.co.x-x)*1.35
        o.append(a); o.append(tube('rail',[(x,-.33,.27),(x,.31,.24)],.015,oy,12))
    for y,z in((-.335,.27),(.31,.24),(.455,.76),(.335,.47)): o.append(tube('cross',[(-W/2,y,z),(W/2,y,z)],.016,ox,12))
    cord=simple('cord','c9b28c',.9,var=.12,bump=.0006,bscale=400)
    for i in range(46):
        x=-W/2+.035+i*(W-.07)/45; o.append(tube('cord',spline([(x,.452,.775),(x,.415,.68),(x,.35,.55),(x,.337,.485)],5),.0042,cord,6))
    for i in range(12): o.append(tube('slat',[(-W/2,-.30+i*.05,.268-i*.0024),(W/2,-.30+i*.05,.268-i*.0024)],.008,ox,8))
    c=cushion('lseat',.70,.68,.17,mat,seed+3,pressure=2.0,shrink=-.02,res=40,bend=25); c.location=(0,-.03,.355); o.append(c)
    c=cushion('lback',.62,.46,.18,mat,seed+4,pressure=1.8,shrink=-.03,res=36,bend=16); c.location=(0,.245,.63); c.rotation_euler=(pi/2-.36,0,0); o.append(c)
    return o
def book(w,h,t,col,loc,rot=(0,0,0),id=0):
    cov=simple('bk'+col,col,.65,var=.10,bump=.0002,bscale=900); pg=simple('pages','eee6d4',.9,var=.08); o=[]
    o.append(box('cover',(w,h,.0026),(0,0,t/2),cov,b=.0009,seg=2)); o.append(box('cover',(w,h,.0026),(0,0,-t/2),cov,b=.0009,seg=2))
    o.append(box('spine',(.003,h,t+.0026),(-w/2,0,0),cov,b=.001,seg=2)); o.append(box('pages',(w-.007,h-.008,t-.002),(-.001,0,0),pg,b=.0008,seg=1))
    M=Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4(); bpy.context.view_layer.update()
    for q in o: q.matrix_world=M@q.matrix_world
    return o
def lemon_mesh(mat):
    pr=[(0,-.043),(.005,-.0425),(.0085,-.039),(.016,-.034),(.0245,-.022),(.0295,-.008),(.030,.006),(.0265,.020),(.019,.031),(.010,.037),(.0065,.042),(.003,.0445),(0,.045)]
    return lathe('lemon',pr,mat,seg=40,sub=1,wob=.05)
def bowl(name,R,H,mat,loc,t=.006,foot=.4):
    out=[(0,0),(R*foot,0),(R*foot*1.02,.008)]; 
    for i in range(1,15): a=i/14; out.append((R*foot+(R-R*foot)*math.sin(a*pi/2),.008+(H-.008)*(1-math.cos(a*pi/2))))
    inn=[(r-t if r>t else 0,z+t*.8) for r,z in out[2:]][::-1]; pr=out+[(R-t*.35,H+t*.45)]+inn+[(0,.008+t)]
    return lathe(name,pr,mat,loc,72,wob=.02)
def vase(name,prof,mat,loc,t=.006,seg=72,wob=.02):
    P=[Vector((r,0,z)) for r,z in prof]; sp=spline(P,8); out=[(0,prof[0][1])]+[(p.x,p.z) for p in sp]; inn=[(max(.002,p.x-t),p.z) for p in sp[::-1] if p.z>prof[0][1]+t]
    return lathe(name,out+inn+[(0,prof[0][1]+t)],mat,loc,seg,wob=wob)
def rug(x,y,w,d,rot=0.):
    m=newmat('wool',3); n=NT(m); a=n.t.nodes.new('ShaderNodeAttribute'); a.attribute_name='tint'; a.attribute_type='GEOMETRY'
    b=n('BsdfPrincipled',i_Base_Color=a.outputs[0],i_Roughness=1.,i_Specular_IOR_Level=.05,i_Sheen_Weight=.35); n.out(b)
    base=simple('rugbase','d9ccb4',.95,id=3); o=[box('rug',(w-.02,d-.02,.012),(x,y,.007),base,b=.004)]
    rs=np.random.RandomState(4); N=330000; px=rs.uniform(-w/2,w/2,N); py=rs.uniform(-d/2,d/2,N)
    e=.006*np.sin(py*23)+.005*np.sin(py*57); px=np.where(np.abs(px)>w/2-.012,px*.995+e,px)
    # hand-drawn diamonds
    wx=px+.014*np.sin(py*9+1)+.01*np.sin(py*23); wy=py+.016*np.sin(px*8)+.01*np.sin(px*19+2)
    P=.86; Q=.70; f1=np.abs(((wx/P+wy/Q)%1)-.5); f2=np.abs(((wx/P-wy/Q)%1)-.5); line=np.minimum(.5-f1,.5-f2)
    dark=(line<.022)|((np.abs(np.abs(wx)-(w/2-.10))<.010))|((np.abs(np.abs(wy)-(d/2-.10))<.010)); mid=(np.maximum(.5-f1,.5-f2)<.13)&(rs.rand(N)<.93)
    c=np.tile(np.array(lin('ece1cd',False)),(N,1)); c[mid]=np.array(lin('c89a72',False)); c[dark]=np.array(lin('4a3a30',False)); c*=(1+.13*rs.randn(N))[:,None]
    L=rs.uniform(.016,.030,N); an=rs.uniform(0,2*pi,N)+.0; big=np.array([mn.noise(Vector((a*3,b*3,1))) for a,b in zip(px[::50],py[::50])]).repeat(50)[:N]*2
    lx=np.cos(an)*.010+.006*np.cos(big*3); ly=np.sin(an)*.010+.006*np.sin(big*3); k=5; pts=np.zeros((N,k,3))
    for i in range(k):
        t=i/(k-1); pts[:,i,0]=px+lx*t*t*1.1+np.cos(an+t*5)*.0028*t; pts[:,i,1]=py+ly*t*t*1.1+np.sin(an+t*5)*.0028*t; pts[:,i,2]=.012+L*t*(1-.25*t)
    h=curves('rughair',pts,np.linspace(.0021,.0009,k)[None],m,np.clip(c,0,1),(x,y,0)); o.append(h)
    # fringe
    fN=int(d/.011); fy=np.linspace(-d/2,d/2,fN).repeat(2); sx=np.tile([-1,1],fN); fp=np.zeros((fN*2,6,3)); ph=rs.uniform(0,6,fN*2)
    for i in range(6): t=i/5; fp[:,i,0]=sx*(w/2+.075*t); fp[:,i,1]=fy+.006*np.sin(ph+t*4)*t; fp[:,i,2]=.014*(1-t)+.004+.003*np.sin(ph*2+t*6)
    o.append(curves('fringe',fp,np.full((1,6),.0024),m,np.tile(np.array(lin('e6d8bf',False)),(fN*2,1)),(x,y,0)))
    for q in o: q.rotation_euler=(0,0,rot)
    return o
def paper_lamp(loc,R=.27):
    """floor lamp: turned oak stem with a pleated linen shade"""
    x,y,z=loc; o=[]; br=simple('brass','b08a4e',.28,metal=1,var=.12)
    o.append(lathe('lampbase',[(0,0),(.145,0),(.15,.006),(.148,.02),(.14,.028),(.02,.034),(0,.034)],simple('stoneT','d8c9ae',.5,var=.2,bump=.001,bscale=40),loc))
    o.append(tube('stem',[(x,y,z+.03),(x,y,z+1.62)],.011,br,16)); return o+shade((x,y,z+1.38),R)
def shade(loc,R=.27,H=.34,watt=1.,taper=.78):
    m=D.materials.get('shade')
    if not m:
        m=newmat('shade',9); n=NT(m); co=n('TexCoord').outputs['UV']; f=n.noise(n.map(co,(700,30,1)),1.,3,.7); c=n.mix(f,lin('f3e6cb'),lin('e2cfa8'))
        n.out(n('MixShader',i_0=.62,i_1=n('BsdfDiffuse',i_Color=c).outputs[0],i_2=n('BsdfTranslucent',i_Color=c).outputs[0]))
    v=[];f=[];uv=[];N=360
    for i in range(N):
        a=2*pi*i/N; k=1+.012*math.cos(a*90)
        for j in range(9): t=j/8; r=R*k*(1+(taper-1)*t); v.append((r*math.cos(a),r*math.sin(a),H*t)); uv.append((i/N,t*.2))
    for i in range(N):
        for j in range(8): b=(i+1)%N; f.append((i*9+j,b*9+j,b*9+j+1,i*9+j+1))
    o=[mesh('shade',v,f,m,True,loc,uv=uv)]
    bu=lathe('bulb',[(0,-.03),(.02,-.025),(.03,0),(.022,.025),(.012,.04),(0,.045)],emit('bulb','ffd9a0',60*watt),(loc[0],loc[1],loc[2]+H*.45),24); o.append(bu)
    o.append(lathe('rim',[(R-.002,0),(R+.004,.0),(R+.004,.012),(R-.002,.012)],simple('rimm','d9c49a',.8),loc,72,closed=True))
    return o
def build_living():
    lin_=fabric('sofa','ddd1bd',5,scale=430,slub=.09); st=fabric('stripe','eee6d8',0,scale=600); 
    clay=fabric('clayc','a8674a',0,scale=520,slub=.08); sea=fabric('seac','4d6f73',0,scale=520,slub=.08); oat=fabric('oatc','e9dfcc',0,scale=360,slub=.14); och=fabric('ochre','b99557',0,scale=520)
    # ---- sofa, faces left
    S=sofa(2.75,lin_,3); group(S,(2.72,.85,0),-pi/2)
    def pil(w,d,mat,loc,rot,seed,cr=.05): 
        c=cushion('pillow',w,d,.16,mat,seed,pressure=1.7,shrink=-.045,crush=cr,res=40,bend=12); c.location=loc; c.rotation_euler=rot; return c
    pil(.52,.52,clay,(2.62,1.84,.74),(pi/2-.35,0,-pi/2+.25),31); pil(.58,.42,sea,(2.47,1.66,.68),(pi/2-.5,.06,-pi/2+.1),32,.02)
    pil(.55,.55,oat,(2.62,-.12,.75),(pi/2-.33,0,-pi/2-.28),33); 
    # throw over the near arm
    tw=fabric('throw','8fa39a',0,scale=260,slub=.16,bump=.002,coord='UV'); 
    drape('throwb',.72,1.75,tw,(2.45,-.42,1.12),[o for o in S],rot=(0,0,pi/2+.12),res=.022,frames=70,seed=5,thick=.006,wr=.01)
    # ---- armchairs
    A=lounge(oat,40); B=copygroup(A,(-1.45,1.75,0),pi/2+.22); group(A,(-1.38,.30,0),pi/2-.18)
    pil(.46,.34,och,(-1.52,.31,.60),(pi/2-.45,0,pi/2-.18),36,.02)
    # ---- rug
    rug(.55,.95,3.7,2.9,.02)
    # ---- coffee table: thick rounded travertine slab on two drums
    tr=D.materials.get('stonetable') or stone_table(); rr=rounded_slab('table',1.25,.78,.075,.24,tr,(.45,.95,.36)); 
    for y in(-.27,.27): lathe('drum',[(0,0),(.168,0),(.175,.007),(.175,.313),(.168,.32),(0,.32)],tr,(.45+y*1.1,.95+y*.10,.02),80)
    cer=simple('ceramic','e9e2d4',.35,var=.10,bump=.0006,bscale=45,coat=.25); dk=simple('ceramicD','3d5a5c',.3,var=.25,bump=.0006,bscale=45,coat=.5)
    z=.398; bowl('lemonbowl',.165,.075,cer,(.30,.88,z)); lm=simple('lemon','eec22e',.42,var=.12,bump=.0005,bscale=260); 
    l=lemon_mesh(lm); P=[(0,0,.052),(.075,.02,.058),(-.05,.066,.058),(-.062,-.042,.058),(.03,-.076,.058),(.012,.022,.112),(-.03,-.02,.106)]
    for i,p in enumerate(P): dup(l,(.30+p[0],.88+p[1],z+p[2]),(random.uniform(1.2,1.9),random.uniform(-.3,.3),i*1.7))
    D.objects.remove(l)
    lf=leafmat('lemonleaf','3f6a2a','5d8a3a',trans=.25); scatter_leaves('lleaf',[((.33,.91,z+.15),(.8,.6,.35),(0,0,1)),((.30,.86,z+.145),(-.5,.8,.3),(0,0,1)),((.33,.90,z+.15),(.2,1,.5),(0,0,1))],lf,.075,.034)
    book(.24,.30,.028,'d8cdbb',(.72,1.10,z+.016),(0,0,.25)); book(.21,.27,.022,'2f5a63',(.715,1.095,z+.0435),(0,0,.12)); book(.17,.23,.018,'b9673f',(.72,1.10,z+.066),(0,0,-.2))
    vase('smallv',[(.028,0),(.05,.03),(.055,.07),(.03,.115),(.018,.14),(.022,.158)],dk,(.62,.74,z)); 
    twig=[];
    for k in range(3):
        a=k*2.1; pts=spline([(.62,.74,z+.05),(.62+.02*math.cos(a),.74+.02*math.sin(a),z+.2),(.62+.10*math.cos(a),.74+.10*math.sin(a),z+.36+.03*k),(.62+.19*math.cos(a),.74+.19*math.sin(a),z+.44+.05*k)],8); tube('twig',pts,[.0022]*len(pts),bark(),5)
        for i in range(9,len(pts)-1):
            for s in(-1,1): d=(pts[i+1]-pts[i]).normalized(); sd=d.cross(Vector((0,0,1))).normalized()*s; twig.append((pts[i],d*.6+sd+Vector((0,0,random.uniform(-.1,.4))),(0,0,1)))
    olv=leafmat('olive','5f7350','7d8c62',back='b3bca4',trans=.22,rough=.4); scatter_leaves('twigl',twig,olv,.045,.011)
    gl=glass(); 
    for gx,gy in((.12,1.13),): lathe('tumbler',[(0,0),(.031,0),(.033,.003),(.036,.095),(.0345,.0955),(.0315,.008),(0,.007)],gl,(gx,gy,z),48)
    for i,(cx,cy,ch,cr_) in enumerate(((.02,.66,.13,.036),(.115,.615,.085,.040),(.20,.70,.055,.036))):
        lathe('cndl',[(0,0),(cr_,0),(cr_+.001,.004),(cr_,ch-.004),(cr_-.006,ch),(cr_-.012,ch-.006),(0,ch-.008)],simple('wax','f3ead8',.5),(cx,cy,z+.004),40,wob=.02); lathe('cdish',[(0,0),(cr_+.014,0),(cr_+.02,.006),(cr_+.016,.007),(0,.004)],dk,(cx,cy,z),40)
        lathe('flame',[(0,-.012),(.007,.0),(.0085,.009),(.005,.026),(0,.042)],emit('flame','ffb25e',900),(cx,cy,z+ch+.010),12)
    # ---- side table + lamp next to the sofa's far end, floor lamp
    paper_lamp((3.15,2.72,0))
    st_=[lathe('stool',[(0,0),(.17,0),(.18,.01),(.15,.12),(.14,.21),(.155,.33),(.185,.43),(.18,.44),(0,.44)],oak('Z',tone='a87b4b',dark='6d4928',name='oakS'),(-1.95,1.03,0),64)]
    vase('mug',[(.034,0),(.04,.02),(.041,.07),(.04,.085)],cer,(-1.98,1.06,.44),.004); book(.13,.19,.02,'7c8f86',(-1.88,.98,.451),(0,0,.5))
    # ---- curtains on the sea arches and the garden arches
    sh=sheer(); br=simple('blackiron','26221e',.45,metal=.8,var=.2)
    tube('rod',[(-4.05,3.86,3.02),(4.05,3.86,3.02)],.012,br,12)
    for i,(x,w,wd) in enumerate([(-3.86,.55,-.10),(-1.30,.62,-.22),(1.30,.60,-.16),(3.86,.55,-.08)]): curtain('sheerS',w,2.99,sh,(x,3.86,3.01),0,folds=7,depth=.05,seed=i+1,wind=wd,gather=.1)
    tube('rodL',[(-4.06,-3.0,2.86),(-4.06,2.9,2.86)],.012,br,12)
    for i,(y,w,wd) in enumerate([(-2.72,.5,.05),(-.10,.7,.10),(2.52,.5,.04)]): curtain('sheerL',w,2.83,sh,(-4.06,y,2.85),pi/2,folds=7,depth=.05,seed=i+11,wind=-wd,gather=.1)
    # ---- big pot with olive tree in the sea corner
    pot=simple('terracotta','bd7a55',.85,var=.22,bump=.003,bscale=18)
    vase('pot',[(.16,0),(.235,.10),(.27,.26),(.25,.40),(.22,.46),(.235,.49)],pot,(-3.45,3.12,0),.02,wob=.03); lathe('soil',[(0,.43),(.225,.43)],simple('soil','3b2e22',1,var=.4,bump=.01,bscale=60),(-3.45,3.12,0),40)
    tree('indoor',(-3.45,3.12,.40),2.0,.024,bark(),olv,seed=12,levels=3,leaves_per=26,trunk=.42,spread=.8,crown=.85,droop=.02,leafL=.06,leafW=.015)
    # ---- garden olive outside the left arches (its shadow plays on the floor)
    tree('garden',(-6.55,1.9,-.05),4.2,.10,bark(),olv,seed=4,levels=4,leaves_per=40,trunk=.36,spread=.85,leafL=.085,leafW=.021)
    from kitchen import branch_in
    vase('corner',[(.13,0),(.21,.12),(.24,.32),(.15,.54),(.085,.62),(.11,.68)],cer,(-3.72,-.10,0),.015,wob=.03); branch_in((-3.72,-.10,.62),19,1.35)
    back_wall(cer,dk,pot,olv)
def stone_table():
    m=newmat('stonetable',14); n=NT(m); co=n('TexCoord').outputs['Object']; a=n.noise(n.map(co,(2,2,14)),1.3,7,.62,.6); pts=n.noise(n.map(co,(40,40,120)),1.,4,.7); pit=n.ramp(pts,[(.62,(0,0,0)),(.68,(1,1,1))]); pm=n.math('MULTIPLY',pit,n.ramp(n.noise(co,6,3),[(.42,(0,0,0)),(.6,(1,1,1))]))
    c=n.mix(n.ramp(a,[(.3,(0,0,0)),(.7,(1,1,1))]),lin('d9c7a8'),lin('efe5d2')); c=n.mix(n.math('MULTIPLY',pm,.45),c,lin('8f7a5c'))
    n.out(n('BsdfPrincipled',i_Base_Color=c,i_Roughness=n.math('ADD',.32,n.math('MULTIPLY',pm,.4)),i_Normal=n.bump(pm,-.003,.7))); return m
def rounded_slab(name,w,d,h,r,mat,loc):
    v=[]; N=16
    for sx,sy,a0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)):
        for k in range(N+1): a=a0+pi/2*k/N; v.append((sx*(w/2-r)+r*math.cos(a),sy*(d/2-r)+r*math.sin(a)))
    n=len(v); V=[(x,y,-h/2) for x,y in v]+[(x,y,h/2) for x,y in v]; F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return bev(mesh(name,V,F,mat,loc=loc),.012,5,.8)
def back_wall(cer,dk,pot,olv):
    """behind the first view: long oak console, sea painting, hats, basket, door"""
    ox=oak('X',tone='b88a58',dark='7a5230',name='oakC'); ax=1.35
    box('ctop',(2.5,.40,.045),(ax,-3.78,.74),ox,b=.006)
    for x in(ax-1.16,ax+1.16): box('cside',(.04,.38,.72),(x,-3.78,.36),oak('Z',tone='b88a58',dark='7a5230',name='oakCz'),b=.005)
    box('cshelf',(2.28,.36,.03),(ax,-3.78,.22),ox,b=.005)
    # painting: sea and sand in three broad bands
    m=newmat('painting',0); n=NT(m); co=n('TexCoord').outputs['Object']; s=n('SeparateXYZ',i_Vector=co); nz=n.noise(n.map(co,(3,1,9)),1.4,6,.7); z=n.math('ADD',s.outputs[2],n.math('MULTIPLY',n.math('SUBTRACT',nz,.5),.16)); zz=n.math('ADD',n.math('MULTIPLY',z,.9),.5)
    c=n.ramp(zz,[(.0,lin('d9c3a0')),(.24,lin('e8dcc6')),(.30,lin('9cc9c4')),(.40,lin('3f8f98')),(.56,lin('1f5a70')),(.585,lin('e9e4d8')),(1,lin('efe9dd'))]); wv=n.noise(co,420,2); 
    n.out(n('BsdfPrincipled',i_Base_Color=n.mix(1.,c,n.ramp(n.noise(n.map(co,(30,1,90)),1.,5,.7),[(.3,(.9,)*3),(.7,(1.04,)*3)]),'MULTIPLY'),i_Roughness=.8,i_Normal=n.bump(n.math('ADD',wv,n.math('MULTIPLY',nz,2.)),.0014)))
    box('canvas',(1.5,.035,1.05),(ax,-3.972,1.72),m,b=.004); fr=oak('X')
    for z in(-.54,.54): box('fr',(1.56,.05,.022),(ax,-3.968,1.72+z),fr,b=.002)
    for x in(-.769,.769): box('fr',(.022,.05,1.10),(ax+x,-3.968,1.72),oak('Z'),b=.002)
    vase('v1',[(.07,0),(.13,.08),(.15,.2),(.10,.33),(.05,.40),(.062,.44)],cer,(ax-.85,-3.76,.762),.008,wob=.03); vase('v2',[(.05,0),(.085,.06),(.08,.14),(.04,.19),(.045,.215)],dk,(ax-.58,-3.72,.762)); 
    fr2=[]
    for k in range(7):
        a=k*.9; p0=Vector((ax-.85,-3.76,1.15)); d=Vector((math.cos(a)*.35,math.sin(a)*.12+.08,.75)); pts=spline([p0,p0+d*.35,p0+d*.75+Vector((0,0,.02)),p0+d*1.05-Vector((0,0,.03))],8); tube('br',pts,.003,bark(),5)
        for i in range(6,len(pts)-1): 
            for s in(-1,1): t=(pts[i+1]-pts[i]).normalized(); fr2.append((pts[i],t*.5+t.cross(Vector((0,1,0))).normalized()*s+Vector((0,random.uniform(0,.6),0)),(0,.5,1)))
    scatter_leaves('brl',fr2,olv,.06,.018)
    for i,(c_,w,h,t) in enumerate([('2f5a63',.24,.32,.03),('d8cdbb',.23,.30,.026),('8a5a3c',.2,.27,.03)]): book(w,h,t,c_,(ax+.35,-3.77,.778+i*.029),(0,0,.05*i-.1))
    L=shade((ax+.88,-3.78,1.06),.17,.22,.45); vase('tl',[(.06,0),(.11,.07),(.10,.17),(.03,.25),(.018,.30)],pot,(ax+.88,-3.78,.762),.006)
    # basket with blanket
    bk=newmat('basket',0); n=NT(bk); co=n('TexCoord').outputs['UV']; s=n('SeparateXYZ',i_Vector=co); w1=n.math('SINE',n.math('MULTIPLY',s.outputs[0],2*pi*36)); w2=n.math('SINE',n.math('MULTIPLY',s.outputs[1],2*pi*16)); w_=n.math('MULTIPLY',w1,w2)
    n.out(n('BsdfPrincipled',i_Base_Color=n.mix(n.math('ADD',n.math('MULTIPLY',w_,.5),.5),lin('8a6a40'),lin('caa873')),i_Roughness=.8,i_Normal=n.bump(w_,.006,.9)))
    v=[];f=[];uv=[]
    for i in range(65):
        a=2*pi*i/64
        for j in range(13): t=j/12; r=.17+.05*math.sin(t*pi*.8); v.append((r*math.cos(a),r*math.sin(a),t*.30)); uv.append((i/64,t))
    f=[(i*13+j,(i+1)*13+j,(i+1)*13+j+1,i*13+j+1) for i in range(64) for j in range(12)]; b=mesh('basket',v,f,bk,True,(ax-.55,-3.76,.237),uv=uv); sd=b.modifiers.new('s','SOLIDIFY'); sd.thickness=.01
    dup(b,(ax+.55,-3.76,.237))
    c=cushion('bl',.36,.36,.26,fabric('throw2','b9c4bd',0,scale=260,slub=.16),51,res=30); c.location=(ax-.55,-3.76,.50)
    # back door, oak boards in the arch, glazed fan above
    for i in range(6): box('door',(.183,.045,1.98),(-3.23+i*.1905,-4.2,1.0),oak('Z',tone='8d6a45',dark='5a3d24',name='oakDoor'),b=.004)
    # hats on pegs near the door
    st=newmat('straw',0); n=NT(st); co=n('TexCoord').outputs['Object']; q=n('SeparateXYZ',i_Vector=co); r=n('VectorMath',operation='LENGTH',i_0=co).outputs['Value']; rg=n.math('SINE',n.math('MULTIPLY',r,900.)); n.out(n('BsdfPrincipled',i_Base_Color=n.mix(n.noise(co,60,4),lin('d9bd86'),lin('b8955c')),i_Roughness=.8,i_Normal=n.bump(rg,.0012)))
    pr=[(0,.115),(.05,.112),(.078,.095),(.088,.05),(.092,.004),(.12,-.004),(.19,.004),(.215,.012)]
    for i,(x,z) in enumerate([(-1.55,1.72),(-1.02,1.60)]):
        h=lathe('hat',[(p.x,p.z) for p in spline([Vector((r,0,q)) for r,q in pr],6)],st,(x,-3.975,z),72,rot=(-pi/2+.10,0,.2*i),wob=.05); h.modifiers.new('s','SOLIDIFY').thickness=.003
        tube('peg',[(x,-4.0,z+.10),(x,-3.9,z+.105)],.009,oak('Y'),10)
    # sandals under the pegs
