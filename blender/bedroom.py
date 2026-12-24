from lib import *
from living import bowl,vase,book,shade,lounge,rug
def build_bedroom():
    before=set(D.objects)
    cx=12.35; ox=oak('X'); oz=oak('Z'); lin_=fabric('bedlinen','f1ece1',0,scale=520,slub=.07); hb=fabric('headb','d6c7ae',5,scale=380,slub=.10); cer=D.materials['ceramic']; dk=D.materials['ceramicD']; iron=D.materials['blackiron']; pot=D.materials['terracotta']
    # headboard wall panel in upholstered channels, oak ledge
    for i in range(11): c=box('hb',(.30,.09,.98),(cx-1.5+i*.30,-3.93,.72),hb,b=.035,seg=6)
    box('hbl',(3.34,.12,.03),(cx,-3.94,1.225),ox,b=.005)
    box('bedbase',(1.86,2.06,.16),(cx,-2.83,.22),ox,b=.01); 
    for sx in(-.8,.8):
        for sy in(-3.7,-1.95): box('bl',(.07,.07,.15),(cx+sx,sy,.075),oz,b=.006)
    mt=box('mattress',(1.80,2.02,.25),(cx,-2.84,.425),lin_,b=.06,seg=6)
    P=[]
    for i,x in enumerate((-.46,.46)):
        c=cushion('bp',.80,.52,.2,lin_,60+i,pressure=1.6,shrink=-.05,res=40,bend=10); c.location=(cx+x,-3.62,.80); c.rotation_euler=(pi/2-.55,0,.05*(1-2*i)); P.append(c)
        c=cushion('bp2',.74,.50,.19,fabric('oatc','e9dfcc',0,scale=360,slub=.14),63+i,pressure=1.6,shrink=-.05,res=40,bend=10); c.location=(cx+x*1.02,-3.42,.76); c.rotation_euler=(pi/2-.75,0,-.06*(1-2*i)); P.append(c)
    sea=fabric('seac','4d6f73',0,scale=520,slub=.08); c=cushion('bp3',.62,.34,.16,sea,66,pressure=1.6,shrink=-.045,res=36,bend=10); c.location=(cx+.05,-3.18,.70); c.rotation_euler=(pi/2-.85,0,.08)
    fl=mesh('tmpfloor',[(9,-5,.0),(16,-5,.0),(16,1,.0),(9,1,.0)],[(0,1,2,3)])
    dv=drape('duvet',2.55,1.72,lin_,(cx,-2.10,.64),[mt,D.objects['bedbase'],fl],res=.03,frames=70,seed=21,thick=.03,wr=.02,bend=1.2,mass=.4,quality=8)
    th=fabric('throwbed','a8674a',0,scale=220,slub=.16,bump=.002,coord='UV'); drape('bedthrow',2.35,.62,th,(cx+.08,-1.62,.80),[dv,mt,D.objects['bedbase'],fl],rot=(0,0,.06),res=.026,frames=60,seed=23,thick=.007,wr=.012)
    D.objects.remove(fl)
    # bedsides, lamps
    for s in(-1,1):
        x=cx+s*1.28; box('ns',(.46,.38,.30),(x,-3.72,.36),oz,b=.008); box('nsd',(.43,.015,.13),(x,-3.528,.43),oz,b=.003); tube('nsh',[(x-.05,-3.51,.43),(x+.05,-3.51,.43)],.005,D.materials['brass'],8); box('nst',(.50,.42,.025),(x,-3.72,.522),ox,b=.005)
        for a in(-.19,.19):
            for b in(-.15,.15): tube('nl',[(x+a,-3.72+b,0),(x+a,-3.72+b,.22)],.013,oz,10)
        vase('bl',[(.05,0),(.10,.05),(.115,.13),(.06,.22),(.02,.26)],[pot,cer][s>0],(x+s*.06,-3.76,.535),.006); shade((x+s*.06,-3.76,.80),.165,.21,.42)
    book(.14,.20,.022,'d8cdbb',(cx-1.38,-3.62,.547),(0,0,.4)); book(.13,.19,.018,'2f5a63',(cx+1.17,-3.62,.545),(0,0,-.3)); 
    lathe('tumbler',[(0,0),(.031,0),(.033,.003),(.036,.095),(.0345,.0955),(.0315,.008),(0,.007)],glass(),(cx-1.17,-3.60,.535),40)
    # art above
    A=newmat('art2',0); n=NT(A); co=n('TexCoord').outputs['Object']; q=n('SeparateXYZ',i_Vector=co); r=n('VectorMath',operation='LENGTH',i_0=n('VectorMath',operation='MULTIPLY',i_0=n('VectorMath',operation='ADD',i_0=co,i_1=(0,0,-.10)).outputs[0],i_1=(1.,0,1.)).outputs[0]).outputs['Value']; w=n.math('MULTIPLY',n.noise(co,5,5,.6),.03)
    sun_=n.math('LESS_THAN',n.math('ADD',r,w),.145); sea_=n.math('LESS_THAN',n.math('ADD',q.outputs[2],n.math('MULTIPLY',n.math('SINE',n.math('MULTIPLY',q.outputs[0],9.)),.02)),-.10); s2=n.math('LESS_THAN',n.math('ADD',q.outputs[2],n.math('MULTIPLY',n.math('SINE',n.math('ADD',n.math('MULTIPLY',q.outputs[0],7.),1.)),.03)),-.22)
    c=n.mix(sun_,lin('efe7d8'),lin('c4714a')); c=n.mix(sea_,c,lin('8fb0ad')); c=n.mix(s2,c,lin('3f6d76')); n.out(n('BsdfPrincipled',i_Base_Color=c,i_Roughness=.9,i_Normal=n.bump(n.noise(co,300,2),.0008)))
    box('art',(.80,.02,1.05),(cx,-3.965,2.0),A,b=.002)
    for z in(-.54,.54): box('fr',(.86,.04,.02),(cx,-3.965,2.0+z),ox,b=.002)
    for x in(-.42,.42): box('fr',(.02,.04,1.10),(cx+x,-3.965,2.0),oz,b=.002)
    rug(cx,-1.55,3.2,2.3,-.015)
    # bench at the foot
    box('bench',(1.35,.38,.05),(cx,-1.12,.43),oak('X',tone='8c6540',dark='56391f',name='walnut'),b=.01)
    for x in(-.55,.55): box('bleg',(.05,.32,.41),(cx+x,-1.12,.205),oak('Z',tone='8c6540',dark='56391f',name='walnut'),b=.008)
    st=D.materials.get('straw'); 
    if st: o=dup(D.objects['hat'],(cx+.35,-1.12,.468),(0,0,.4))
    for i in range(3): book(.24-.02*i,.30-.02*i,.022,['efe6d6','8b8f72','2f5a63'][i],(cx-.3,-1.12,.468+i*.0245),(0,0,.1*i))
    bedset=[o for o in D.objects if o not in before]; bpy.context.view_layer.update(); M=Matrix.Translation((14.6,-1.2,0))@Matrix.Rotation(pi/2,4,'Z')@Matrix.Translation((-cx,4.0,0))
    for o in bedset: o.matrix_world=M@o.matrix_world
    before=set(D.objects)
    # wardrobe, oak slats, turned to the back wall below
    box('wc',(.58,2.3,2.55),(14.30,-.95,1.3),simple('carcass','8d7a60',.7),b=0)
    for i in range(4):
        y=-1.81+i*.575; box('wd',(.022,.569,2.5),(14.0,y,1.29),oz,b=.003)
        for k in range(19): box('sl',(.012,.012,2.40),(13.985,y-.255+k*.0283,1.29),oz,b=.0025,seg=2)
        tube('wh',[(13.965,y+(.26 if i%2==0 else -.26),1.0),(13.965,y+(.26 if i%2==0 else -.26),1.3)],.006,D.materials['brass'],8)
    ws=[o for o in D.objects if o not in before]; bpy.context.view_layer.update(); M=Matrix.Translation((12.55,-3.70,0))@Matrix.Rotation(-pi/2,4,'Z')@Matrix.Translation((-14.30,.95,0))
    for o in ws: o.matrix_world=M@o.matrix_world
    # reading corner by the sea arch
    A=lounge(fabric('oatc','e9dfcc',0),70); group(A,(13.55,2.45,0),-pi/2+.55)
    st_=lathe('stool2',[(0,0),(.15,0),(.16,.01),(.13,.12),(.12,.21),(.14,.33),(.165,.40),(.16,.41),(0,.41)],oak('Z',tone='a87b4b',dark='6d4928',name='oakS'),(12.95,3.15,0),56); vase('mug2',[(.034,0),(.04,.02),(.041,.07),(.04,.085)],cer,(12.95,3.15,.41),.004)
    vase('bigpot',[(.13,0),(.20,.09),(.215,.24),(.18,.36),(.195,.39)],cer,(10.75,3.25,0),.016,wob=.03); rubber((10.75,3.25,.33))
    sh=D.materials['sheer']; tube('rodb',[(10.55,3.86,3.08),(14.05,3.86,3.08)],.012,iron,12)
    for i,x in enumerate((10.72,13.88)): curtain('sheerB',.55,3.05,sh,(x,3.86,3.07),0,folds=7,depth=.05,seed=31+i,wind=-.16,gather=.1)
def rubber(p):
    r=random.Random(5); m=leafmat('rubberl','2f4d2c','4c6c38',back='7d8a5e',trans=.12,rough=.22); fr=[]; p=Vector(p)
    for k in range(5):
        a=k*1.26+.3; H=r.uniform(.7,1.45); e=spline([p,p+Vector((.05*math.cos(a),.05*math.sin(a),H*.35)),p+Vector((.13*math.cos(a),.13*math.sin(a),H*.7)),p+Vector((.22*math.cos(a),.22*math.sin(a),H))],10); tube('rs',e,[.009*(1-.5*i/len(e)) for i in range(len(e))],bark(),8)
        for i in range(8,len(e)): b=i*2.4; d=Vector((math.cos(b),math.sin(b),.55-.4*(1-i/len(e)))); fr.append((e[i],d,(0,0,1)))
    scatter_leaves('rubber',fr,m,.24,.115,curl=.35,fold=.35,n=9,var=.25,seed=6)
