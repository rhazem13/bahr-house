from lib import *
from living import bowl,vase,book,lemon_mesh,rounded_slab
from kitchen import branch_in
from shell import height,SEA
def lounger(loc,rot,mat,k):
    o=[]; ox=oak('X',tone='a98e6c',dark='74583c',name='teak'); oy=oak('Y',tone='a98e6c',dark='74583c',name='teak')
    for s in(-1,1): o.append(box('lr',(.05,2.0,.09),(s*.34,0,.27),oy,b=.01))
    for i in range(16): o.append(box('ls',(.64,.055,.018),(0,-.95+i*.075,.30),ox,b=.004))
    for x in(-.34,.34):
        for y in(-.85,.8): o.append(box('ll',(.055,.07,.26),(x,y,.13),oak('Z',tone='a98e6c',dark='74583c',name='teak'),b=.01))
    a=.62; 
    for i in range(11): o.append(box('lb',(.64,.055,.018),(0,-.0+.24+.0+math.cos(a)*(i*.075-.0),.32+math.sin(a)*i*.075),ox,(a,0,0),.004))
    c=cushion('lc',.66,1.22,.11,mat,80+k,pressure=1.2,shrink=-.012,res=30,bend=40); c.location=(0,-.36,.365); o.append(c)
    c=cushion('lc2',.66,.88,.11,mat,81+k,pressure=1.2,shrink=-.012,res=30,bend=40); c.location=(0,.24+math.cos(a)*.40-.04,.37+math.sin(a)*.40+.02); c.rotation_euler=(a,0,0); o.append(c)
    c=cushion('lc3',.50,.26,.15,fabric('stripeb','f0eadd',0,scale=420,slub=.06),82+k,pressure=1.6,shrink=-.03,res=30); c.location=(0,.80,.80); c.rotation_euler=(a+.1,0,0); o.append(c)
    return group(o,loc,rot)
def agave(loc,R,seed):
    r=random.Random(seed); m=leafmat('agave','7d9484','9db09c',back='8fa595',trans=.08,rough=.5); fr=[]
    for i in range(42): b=i*2.39996; e=.12+1.25*(1-i/42)**.8; fr.append(((loc[0]+.03*math.cos(b),loc[1]+.03*math.sin(b),loc[2]+.02+.002*i),(math.cos(b)*math.sin(e),math.sin(b)*math.sin(e),math.cos(e)),(-math.cos(b)*math.cos(e),-math.sin(b)*math.cos(e),math.sin(e))))
    scatter_leaves('agave',fr,m,R,R*.22,curl=-.12,fold=.35,n=9,var=.12,seed=seed)
def lavender(loc,seed,R=.32):
    r=random.Random(seed); g=leafmat('lavg','7f8d72','9aa68a',trans=.2); vi=simple('lavf','7d6ba0',.8,var=.25); fr=[];F=[]
    for i in range(420):
        a=r.uniform(0,6.28); q=r.random()**.6; d=Vector((math.cos(a)*q*.75,math.sin(a)*q*.75,1)).normalized(); L=R*r.uniform(.9,1.5); p=Vector(loc)+Vector((math.cos(a),math.sin(a),0))*q*.10
        for k in range(2): fr.append((p+d*L*r.uniform(0,.5),d+Vector((r.uniform(-.4,.4),r.uniform(-.4,.4),0)),(math.cos(a),math.sin(a),.2)))
        if i%3==0:
            tip=p+d*L
            for k in range(9): b=k*2.4; F.append((tip+d*.007*k,Vector((math.cos(b),math.sin(b),.8)),d))
    scatter_leaves('lavl',fr,g,.13,.008,n=3,seed=seed); scatter_leaves('lavf',F,vi,.012,.009,n=2,seed=seed)
def bougain(pts,seed,n=1500,name='boug'):
    r=random.Random(seed); m=newmat('bract',8) if 'bract' not in D.materials else D.materials['bract']
    if 'ok' not in m:
        q=NT(m); g=q('NewGeometry'); c=q.mix(g.outputs['Random Per Island'],lin('b8305f'),lin('d9628a')); q.out(q('MixShader',i_0=.4,i_1=q('BsdfPrincipled',i_Base_Color=c,i_Roughness=.7).outputs[0],i_2=q('BsdfTranslucent',i_Color=c).outputs[0])); m['ok']=1
    g=leafmat('bougl','4a6b33','6d8f45',trans=.3); fr=[];fl=[]; S=spline(pts,14); tube('bvine',S,[.018*(1-.6*i/len(S)) for i in range(len(S))],bark(),8)
    for i in range(n):
        t=r.random()**.8; p=S[int(t*(len(S)-1))]; o=Vector((r.gauss(0,1),r.gauss(0,.55),r.gauss(0,1)))*.26*(.5+.7*math.sin(3.1*t)**.5); o.z-=abs(o.x)*.25; q=p+o; d=Vector((r.uniform(-1,1),r.uniform(.0,1),r.uniform(-.8,.6)))
        if mn.noise(q*2.2+Vector((seed,0,0)))>-.08 and o.length>.12:
            for k in range(3): b=k*2.1; fl.append((q,Vector((math.cos(b),.5,math.sin(b))),(0,1,0)))
        else: fr.append((q,d,(0,1,.3)))
    scatter_leaves(name,fl,m,.042,.034,curl=-.2,fold=.3,n=3,seed=seed); scatter_leaves(name+'g',fr,g,.055,.036,n=3,seed=seed)
def palm(loc,H,seed):
    r=random.Random(seed); x,y,z=loc; lean=r.uniform(-.12,.12); T=spline([(x,y,z-.3),(x+lean*H*.3,y,z+H*.4),(x+lean*H,y,z+H)],14); n=len(T); tube('ptrunk',T,[(.19-.05*i/n)*(1+.10*(i%2)) for i in range(n)],bark(),14)
    m=leafmat('palml','66794a','8b9a5c',trans=.25); top=T[-1]; fr=[]
    for k in range(30):
        a=k*2.39996; e=r.uniform(-.35,1.25); L=r.uniform(2.0,2.8); p=Vector(top); d=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); pts=[p.copy()]
        for i in range(18): d=(d-Vector((0,0,.075+.05*(e<.3)))).normalized(); p=p+d*L/18; pts.append(p.copy())
        tube('rach',pts,[.018*(1-.85*i/18) for i in range(19)],m,4)
        for i in range(3,19):
            t=(pts[i]-pts[i-1]).normalized(); sd=t.cross(Vector((0,0,1))).normalized()
            for s in(-1,1):
                for j in(0,.5): fr.append((pts[i-1].lerp(pts[i],j),t*.75+sd*s+Vector((0,0,-.18)),(0,0,1)))
    scatter_leaves('frond',fr,m,.55,.032,curl=.25,fold=.5,n=3,var=.3,seed=seed)
def build_terrace():
    pot=D.materials['terracotta']; cer=D.materials['ceramic']; iron=D.materials['blackiron']; olv=D.materials['olive']
    cv=fabric('canvasc','efe8da',0,scale=420,slub=.06); 
    lounger((-3.05,7.35,-.02),-.06+pi,cv,0) if False else None
    for i,(x,r) in enumerate(((-3.35,.05),(-2.15,-.03))): lounger((x,7.35,-.02),pi+r,cv,i*5)
    # striped towel over one of them
    tw=newmat('towelst',0); n=NT(tw); u=n('SeparateXYZ',i_Vector=n('TexCoord').outputs['UV']); f=n.math('FRACT',n.math('MULTIPLY',u.outputs[0],9.)); fz=n.noise(n('TexCoord').outputs['UV'],700,2); n.out(n('BsdfPrincipled',i_Base_Color=n.mix(n.math('GREATER_THAN',f,.62),lin('efe9dc'),lin('5f8587')),i_Roughness=1.,i_Sheen_Weight=.4,i_Normal=n.bump(fz,.002)))
    cl=[o for o in D.objects if o.name.startswith(('lc','lr'))]; drape('towel',.62,1.5,tw,(-2.15,7.72,.95),cl,rot=(0,0,-.05),res=.03,frames=50,seed=41,thick=.006,wr=.01)
    lathe('ttab',[(0,0),(.16,0),(.17,.01),(.17,.40),(.16,.41),(0,.41)],D.materials['stonetable'],(-2.76,7.15,-.02),64); gl=glass()
    lathe('tumbler',[(0,0),(.031,0),(.033,.003),(.036,.115),(.0345,.1155),(.0315,.008),(0,.007)],gl,(-2.80,7.18,.392),40); lathe('juice',[(0,.009),(.031,.009),(.0335,.085),(0,.085)],simple('juice','e9b84a',.1,trans=.6),(-2.80,7.18,.392),32); book(.15,.21,.022,'a8674a',(-2.69,7.09,.403),(0,0,.5))
    # umbrella
    ux,uy=-2.75,8.25; tube('upole',[(ux,uy,0),(ux,uy,2.65)],.022,oak('Z',tone='a98e6c',dark='74583c',name='teak'),16); lathe('ubase',[(0,0),(.27,0),(.28,.01),(.28,.06),(.26,.07),(0,.07)],D.materials['stonetable'],(ux,uy,-.02),56)
    um=newmat('canvasu',9); n=NT(um); c=lin('ede2cd'); n.out(n('MixShader',i_0=.3,i_1=n('BsdfDiffuse',i_Color=c).outputs[0],i_2=n('BsdfTranslucent',i_Color=c).outputs[0]))
    v=[];f=[];N=96;M=12
    for i in range(N):
        a=2*pi*i/N; k=(i%(N//8))/(N//8); sag=4*k*(1-k)
        for j in range(M+1): t=j/M; r=1.35*t*(1-.045*sag*t); v.append((r*math.cos(a),r*math.sin(a),2.60-.52*t**1.35-.05*sag*t*t-(.14 if j==M else 0)*1)) if j<M else v.append((1.352*math.cos(a)*(1-.045*sag),1.352*math.sin(a)*(1-.045*sag),2.60-.52-.05*sag-.13))
    f=[(i*(M+1)+j,((i+1)%N)*(M+1)+j,((i+1)%N)*(M+1)+j+1,i*(M+1)+j+1) for i in range(N) for j in range(M)]; mesh('ucan',v,f,um,True,(ux,uy,0))
    for i in range(8): a=2*pi*i/8; tube('urib',[(ux,uy,2.585),(ux+.75*math.cos(a),uy+.75*math.sin(a),2.34),(ux+1.33*math.cos(a),uy+1.33*math.sin(a),2.06)],.008,D.materials['oakX'],6)
    # pergola before the kitchen
    tz=oak('Z',tone='a98e6c',dark='74583c',name='teak'); ty=oak('Y',tone='a98e6c',dark='74583c',name='teak'); tx=oak('X',tone='a98e6c',dark='74583c',name='teak')
    for x in(4.9,9.4): box('pp',(.14,.14,2.75),(x,8.1,1.35),tz,b=.012)
    box('pb',(5.1,.10,.18),(7.15,8.1,2.80),tx,b=.01); box('pb',(5.1,.08,.16),(7.15,4.48,2.80),tx,b=.01)
    for i in range(24): box('pr',(.05,4.1,.11),(4.75+i*.209,6.35,2.945),ty,b=.006)
    # outdoor sofa bench under it: plaster with cushions, low table
    W=D.materials['plasterX']; box('bench',(3.3,.80,.40),(7.15,7.55,.18),W,b=.05,seg=6); box('benchb',(3.3,.20,.72),(7.15,8.0,.34),W,b=.05,seg=6)
    ot=fabric('outd','e2d6c0',0,scale=360,slub=.12)
    for i in range(3):
        c=cushion('oc',1.08,.74,.17,ot,90+i,pressure=1.6,shrink=-.012,res=34,bend=34); c.location=(6.07+i*1.08,7.50,.455)
        c=cushion('ob',1.0,.46,.20,ot,93+i,pressure=1.6,shrink=-.03,res=34,bend=18); c.location=(6.07+i*1.08,7.78,.72); c.rotation_euler=(pi/2-.2,0,0)
    for i,(x,m,r) in enumerate([(5.85,'clayc',.2),(8.45,'seac',-.2)]): c=cushion('op',.48,.48,.15,D.materials[m],97+i,pressure=1.6,shrink=-.045,res=34,crush=.04); c.location=(x,7.62,.74); c.rotation_euler=(pi/2-.4,0,r)
    rounded_slab('otab',1.2,.62,.07,.2,D.materials['stonetable'],(7.15,6.45,.36)); [lathe('odr',[(0,0),(.13,0),(.13,.33),(0,.33)],D.materials['stonetable'],(7.15+s*.3,6.45,-.02),56) for s in(-1,1)]
    vase('ov',[(.05,0),(.09,.06),(.085,.15),(.05,.21),(.058,.24)],D.materials['ceramicD'],(7.42,6.5,.395)); branch_in((7.42,6.5,.58),14,.45); bowl('ob2',.13,.07,cer,(6.95,6.42,.395)); 
    for i in range(4): a=i*1.57; lathe('or',[(0,-.036),(.01,-.0365),(.025,-.028),(.036,-.008),(.036,.010),(.024,.029),(.009,.0355),(0,.034)],D.materials['orange'],(6.95+.045*math.cos(a),6.42+.045*math.sin(a),.445),28,(i,i,0),sub=1)
    # two chairs by the water
    from living import lounge
    wh=fabric('outw','efe7d6',0,scale=360,slub=.10)
    for k,(x,a) in enumerate(((2.35,.32),(3.75,-.22))): group(lounge(wh,120+k*5),(x,7.55,-.02),pi+a)
    lathe('ctab',[(0,0),(.19,0),(.21,.02),(.09,.10),(.075,.30),(.20,.40),(.24,.42),(.24,.44),(0,.44)],D.materials['stonetable'],(3.02,7.75,-.02),64); vase('jug',[(.045,0),(.07,.05),(.068,.12),(.04,.18),(.05,.215)],D.materials['ceramicD'],(3.07,7.80,.42)); bowl('ob3',.10,.05,cer,(2.93,7.68,.42))
    # planting
    def pt(x,y,R,H,z=-.02): vase('gp',[(R*.62,0),(R*.92,H*.25),(R,H*.55),(R*.86,H*.9),(R*.93,H)],pot,(x,y,z),.02,wob=.03); lathe('gs',[(0,H*.9),(R*.84,H*.9)],D.materials['soil'],(x,y,z),32); return (x,y,z+H*.88)
    agave(pt(-1.30,4.95,.24,.42),.55,2); lavender(pt(1.30,4.90,.24,.36),3); lavender(pt(-3.95,4.95,.2,.32),5,.28); agave(pt(9.75,7.6,.27,.46),.6,7); lavender(pt(10.45,4.95,.24,.36),8); agave(pt(-4.35,8.75,.30,.48),.72,11); lavender(pt(.55,8.62,.22,.30),12,.26); lavender(pt(5.2,8.62,.22,.30),13,.26)
    b=pt(3.95,5.05,.32,.52); tree('terr',b,2.5,.035,bark(),olv,seed=22,levels=3,leaves_per=30,trunk=.42,spread=.8,leafL=.062,leafW=.016)
    bougain([(-4.75,4.62,0),(-4.7,4.72,1.4),(-4.55,4.75,2.6),(-3.9,4.78,3.25),(-2.8,4.75,3.45),(-1.5,4.72,3.55)],3,3000); bougain([(10.0,4.62,0),(9.95,4.72,1.6),(9.9,4.75,2.9),(10.4,4.75,3.45),(11.8,4.72,3.55)],6,2000,'boug2')
    # lanterns on the deck
    for i,(x,y,h) in enumerate(((1.55,5.45,.42),(1.78,5.62,.28),(-1.35,8.5,.34),(4.6,8.5,.40))): lantern((x,y,-.02),h)
    # facade top line and garden trees behind the wall
    palm((-15,21,-3),7.5,3); palm((-19.5,27,-3.6),8.6,4); palm((22,24,-3.4),8.0,5); palm((-13,3,-.5),7.0,8)
    # plaster wall lights
    for x,y,rz in((-1.3,4.44,0),(1.3,4.44,0),(4.7,4.44,0),(9.9,4.44,0)):
        r=.10; lathe('scon',[(r*math.sin(a),.16*math.cos(a)) for a in [pi*k/14 for k in range(4,15)]],plaster('plasterS','efe8dc',0),(x,y,2.05),40); lathe('sbulb',[(0,-.03),(.03,0),(0,.03)],emit('bulbs','ffcf95',90),(x,y+.045,2.08),16)
    # pool lights
    for x in(-2.2,1.4,5.0):
        l=D.lights.new('pool','AREA'); l.energy=60; l['lamp']=60.; l.size=.25; l.color=(.75,.95,1.); l.shape='DISK'; o=link(D.objects.new('poolL',l)); o.location=(x,9.03,-.75); o.rotation_euler=(pi/2+.1,0,0) if False else (math.radians(-80)+pi,0,0)
        o.rotation_euler=Vector((0,1,-.18)).to_track_quat('-Z','Y').to_euler()
def lantern(p,h):
    ir=D.materials['blackiron']; x,y,z=p; w=h*.27
    for a in(-1,1):
        for b in(-1,1): tube('lp',[(x+a*w,y+b*w,z),(x+a*w,y+b*w,z+h)],.007,ir,6)
    for q in(.008,h): box('lt',(w*2.2,w*2.2,.014),(x,y,z+q),ir,b=.003)
    box('ltop',(w*1.3,w*1.3,.03),(x,y,z+h+.02),ir,b=.006); tube('lring',[(x+.03*math.cos(t*.4),y,z+h+.06+.03*math.sin(t*.4)) for t in range(16)],.004,ir,6,cyclic=True)
    lathe('candle',[(0,0),(.033,0),(.034,h*.42),(.026,h*.41),(0,h*.40)],simple('wax','f3ead8',.5),(x,y,z+.015),32); lathe('flame',[(0,-.01),(.006,.0),(.0075,.008),(.004,.022),(0,.034)],emit('flame','ffb25e',900),(x,y,z+h*.42+.03),12)
