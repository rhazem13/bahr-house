from lib import *
from living import bowl,vase,book,lemon_mesh,shade,stone_table
def dchair(seed=0):
    """dining chair, front to -Y"""
    o=[]; ok=oak('Z',tone='a98259',dark='71512f',name='oakD2'); ox=oak('X',tone='a98259',dark='71512f',name='oakD2')
    for s in(-1,1):
        o.append(tube('cl',spline([(s*.225,-.21,0),(s*.215,-.20,.24),(s*.205,-.195,.44)],6),[.013+.006*i/12 for i in range(13)],ok,12))
        o.append(tube('cb',spline([(s*.215,.25,0),(s*.20,.20,.25),(s*.20,.20,.46),(s*.225,.265,.72)],6),[.013]*4+[.018]*11+[.013]*4,ok,12))
        o.append(tube('cr',[(s*.21,-.20,.29),(s*.20,.20,.29)],.010,oak('Y',tone='a98259',dark='71512f',name='oakD2'),8))
    for y,z,w in((-.20,.20,.21),(.20,.24,.20)): o.append(tube('cx',[(-w,y,z),(w,y,z)],.010,ox,8))
    bk=tube('top',spline([(-.265,.10,.70),(-.235,.235,.735),(-.10,.305,.745),(.10,.305,.745),(.235,.235,.735),(.265,.10,.70)],8),[.011]+[.017]*39+[.011],ox,14); 
    for v in bk.data.vertices: v.co.z=.73+(v.co.z-.73)*1.5
    o.append(bk); o.append(tube('spl',spline([(0,.20,.44),(0,.245,.58),(0,.30,.735)],6),.016,ok,10))
    cord=newmat('papercord',0) if 'papercord' not in D.materials else D.materials['papercord']
    if not cord.node_tree.nodes.get('Mix Shader') and 'done' not in cord:
        n=NT(cord); co=n('TexCoord').outputs['Object']; q=n('SeparateXYZ',i_Vector=co); a=n.math('ABSOLUTE',q.outputs[0]); b=n.math('ABSOLUTE',q.outputs[1]); g=n.math('GREATER_THAN',a,b)
        w=n.math('SINE',n.math('MULTIPLY',n.math('ADD',n.math('MULTIPLY',b,n.math('SUBTRACT',1.,n.math('SUBTRACT',1.,g))),n.math('MULTIPLY',a,n.math('SUBTRACT',1.,g))),1300.))
        n.out(n('BsdfPrincipled',i_Base_Color=n.mix(n.math('ADD',n.math('MULTIPLY',w,.5),.5),lin('c4aa80'),lin('ecdcba')),i_Roughness=.8,i_Normal=n.bump(w,.0016))); cord['done']=1
    v=[];f=[]; n=14
    for i in range(n+1):
        for j in range(n+1): x=i/n*2-1;y=j/n*2-1; e=max(abs(x),abs(y)); z=.462-.022*(1-x*x)*(1-y*y)-.014*max(0,(e-.86)/.14)**2; v.append((x*(.235-.012*y),y*.225,z))
    f=[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)]; st=mesh('cseat',v,f,cord,True); sd=st.modifiers.new('s','SOLIDIFY'); sd.thickness=.03; o.append(st)
    return o
def front(w,h,loc,mat,rot=0,handle='h'):
    o=[box('front',(w-.004,.021,h-.004),(0,0,0),mat,b=.0022)]; br=simple('brass','b08a4e',.28,metal=1,var=.12)
    if handle=='h': o.append(tube('hd',[(-.07,-.03,h/2-.05),(.07,-.03,h/2-.05)],.005,br,10)); [o.append(tube('hp',[(s*.055,-.01,h/2-.05),(s*.055,-.03,h/2-.05)],.004,br,8)) for s in(-1,1)]
    if handle=='v': o.append(tube('hd',[(w/2-.05,-.03,-.09),(w/2-.05,-.03,.09)],.005,br,10)); [o.append(tube('hp',[(w/2-.05,-.01,s*.07),(w/2-.05,-.03,s*.07)],.004,br,8)) for s in(-1,1)]
    return group(o,loc,rot)
def build_kitchen():
    F=oak('Z',tone='b3946c',dark='866845',id=6,name='kfront'); ctr=stone_counter(); cer=D.materials.get('ceramic') or simple('ceramic','e9e2d4',.35,var=.10,bump=.0006,bscale=45,coat=.25); dk=D.materials.get('ceramicD') or simple('ceramicD','3d5a5c',.3,var=.25,coat=.5)
    ox=oak('X'); br=simple('brass','b08a4e',.28,metal=1,var=.12); iron=simple('blackiron','26221e',.45,metal=.8,var=.2); steel=simple('steel','b9b6b0',.3,metal=1,var=.15); pot=D.materials.get('terracotta') or simple('terracotta','bd7a55',.85,var=.22,bump=.003,bscale=18)
    y0=-4.0; car=simple('carcass','8d7a60',.7); W=plaster()
    # back run
    box('kick',(4.75,.52,.10),(7.17,y0+.27,.05),simple('kick','3a332a',.8),b=0); box('carc',(4.75,.58,.76),(7.17,y0+.29,.48),car,b=0)
    x=4.80
    for i,w in enumerate((.60,.60,.90,.60,.60,.60,.85)):
        xc=x+w/2
        if i==2: [front(w,.38,(xc,y0+.60,.86-.195-.38*k),F) for k in(0,1)]
        elif i in(1,5): [front(w,.253,(xc,y0+.60,.86-.13-.253*k),F) for k in(0,1,2)]
        else: front(w,.76,(xc,y0+.60,.48),F,handle='v')
        x+=w
    box('ctr',(4.80,.64,.035),(7.17,y0+.32,.8805),ctr,b=.004); box('splash',(4.80,.02,.12),(7.17,y0+.011,.957),ctr,b=.003)
    # hob, plaster hood
    box('hob',(.78,.50,.008),(6.45,y0+.33,.902),simple('hobglass','0d0d0e',.12,coat=.5,var=.1),b=.003)
    v=[(-.52,.0,0),(.52,.0,0),(.52,.50,0),(-.52,.50,0),(-.52,0,.32),(.52,0,.32),(.52,.50,.24),(-.52,.50,.24),(-.27,0,1.6),(.27,0,1.6),(.27,.30,1.6),(-.27,.30,1.6)]
    bev(mesh('hood',v,[(3,2,1,0),(0,1,5,4),(3,7,6,2),(1,2,6,5),(0,4,7,3),(4,5,9,8),(7,11,10,6),(5,6,10,9),(4,8,11,7)],W,loc=(6.45,y0,1.78)),.03,5)
    # pots on the hob
    en=simple('enamel','2f4f57',.22,var=.08,coat=.8); cx,cy,cz=6.27,y0+.36,.908
    lathe('pot',[(0,0),(.10,0),(.118,.012),(.122,.12),(.126,.124),(.118,.128),(.112,.02),(0,.012)],en,(cx,cy,cz),64); lathe('lid',[(.124,.126),(.10,.142),(.03,.152),(.012,.156),(.012,.17),(.022,.178),(.018,.19),(0,.192)],en,(cx,cy,cz),64)
    for s in(-1,1): tube('ear',spline([(cx+s*.12,cy-.03,cz+.10),(cx+s*.155,cy-.02,cz+.105),(cx+s*.155,cy+.02,cz+.105),(cx+s*.12,cy+.03,cz+.10)],5),.006,en,8)
    # oak shelves either side
    for xs,w in((5.35,1.05),(7.38,.62)):
        for z in(1.50,1.90): box('shelf',(w,.24,.035),(xs,y0+.12,z),ox,b=.004)
    P=[(0,0),(.05,0),(.055,.004),(.115,.014),(.116,.018),(.055,.009),(0,.009)]
    for i in range(7): lathe('plate',P,cer,(5.05,y0+.13,1.519+i*.0085),56)
    for i in range(4): bowl('sb',.075,.05,[cer,dk][i%2],(5.33,y0+.12,1.519+i*.021))
    for i in range(3): lathe('jar',[(0,0),(.045,0),(.048,.004),(.048,.13),(.04,.145),(.04,.152),(.037,.152),(.037,.143),(.044,.128),(.044,.008),(0,.006)],glass(),(5.55+i*.115,y0+.12,1.518),40); lathe('fill',[(0,.007),(.0435,.007),(.0435,.05+.025*i),(0,.053+.025*i)],simple(['lentil','rice','bean'][i],['a8643a','efe6d0','6b3a26'][i],.8,var=.4,bump=.004,bscale=220),(5.55+i*.115,y0+.12,1.518),40); lathe('cork',[(0,.142),(.037,.142),(.039,.175),(0,.175)],simple('cork','b98d5e',.9,var=.3,bump=.002,bscale=90),(5.55+i*.115,y0+.12,1.518),32)
    vase('kv',[(.05,0),(.09,.07),(.085,.16),(.045,.22),(.055,.25)],pot,(5.05,y0+.12,1.918)); 
    for i,(c,h,t) in enumerate([('d8cdbb',.27,.03),('2f5a63',.25,.022),('a8674a',.26,.034),('8b8f72',.24,.02),('efe6d6',.27,.026)]): book(h*.8,h*.7,t,c,(5.36+i*.036,y0+.12,1.918+h*.4),(0,pi/2,0))
    for i in range(5): lathe('cup',[(0,0),(.028,0),(.036,.02),(.038,.07),(.035,.07),(.033,.02),(0,.006)],[cer,dk,cer][i%3],(7.16+i*.105,y0+.12,1.518),36)
    trail('pothos',(7.36,y0+.13,1.918),cer)
    # sink under the window, brass tap
    box('sink',(.62,.42,.02),(8.6,y0+.34,.9),simple('sinkc','f2ede2',.15,coat=.6),b=.008); box('sinkin',(.55,.35,.012),(8.6,y0+.34,.908),simple('sinkd','b9b2a4',.3,var=.1),b=.004)
    tube('tap',spline([(8.6,y0+.09,.90),(8.6,y0+.09,1.12),(8.6,y0+.10,1.24),(8.6,y0+.17,1.31),(8.6,y0+.26,1.27),(8.6,y0+.275,1.20)],8),.011,br,16); lathe('tapb',[(0,0),(.026,0),(.026,.02),(.014,.03),(0,.03)],br,(8.6,y0+.09,.90),32); tube('tapl',[(8.61,y0+.09,.99),(8.67,y0+.10,1.01)],.005,br,8)
    # counter life
    bd=oak('Y',tone='8c6540',dark='56391f',name='walnut'); b=box('board',(.28,.02,.40),(5.2,y0+.06,1.10),oak('Z',tone='8c6540',dark='56391f',name='walnut'),(-.13,0,0),.006); b=box('board2',(.22,.018,.30),(5.42,y0+.085,1.05),oak('Z'),(-.16,0,.0),.006)
    lathe('crock',[(0,0),(.055,0),(.06,.01),(.058,.15),(.052,.152),(.05,.02),(0,.015)],dk,(5.72,y0+.17,.898),48)
    for k in range(5): a=k*1.3; tube('ut',[(5.72+.02*math.cos(a),y0+.17+.02*math.sin(a),.92),(5.72+.055*math.cos(a),y0+.17+.05*math.sin(a),1.17+.03*(k%3))],.006,ox if k%2 else bd,8); lathe('sp',[(0,-.035),(.018,-.02),(.02,.01),(0,.035)],ox if k%2 else bd,(5.72+.058*math.cos(a),y0+.17+.053*math.sin(a),1.19+.03*(k%3)),16)
    og=glass('greenglass','7f9a4a'); lathe('oil',[(0,0),(.034,0),(.036,.004),(.036,.17),(.014,.22),(.012,.27),(.015,.272),(.0,.274)],og,(7.10,y0+.15,.898),40)
    basil('basil',(9.12,y0+.20,.898),pot)
    # tall units on the right wall
    box('tallc',(.58,1.86,2.40),(9.45,-2.42,1.25),car,b=0)
    for i in range(3): 
        for z,h in((.95,1.68),(2.13,.66)): front(.62,h,(9.15,-3.04+.62*i,z),F,-pi/2,'v' if z<2 else '')
    # island: stone top, same fronts, stools
    box('islc',(2.1,.72,.84),(7.25,-1.35,.46),car,b=0); box('islk',(2.0,.6,.08),(7.25,-1.35,.04),simple('kick','3a332a',.8),b=0)
    for i in range(3): front(.70,.76,(6.55+.70*i,-1.725,.48),F,0,'v')
    for i in range(3): front(.70,.76,(6.55+.70*i,-.975,.48),F,pi,'')
    for s in(-1,1): front(.74,.76,(7.25+s*1.063,-1.35,.48),F,s*pi/2,'')
    box('islt',(2.36,1.08,.05),(7.25,-1.25,.905),ctr,b=.006)
    for i in range(3): stool((6.55+i*.70,-.42,0),i)
    o_=simple('orange','dd8129',.45,var=.12,bump=.0006,bscale=240); bowl('fruit',.17,.10,dk,(7.75,-1.22,.93)); 
    for i,p in enumerate([(0,0,.055),(.08,.0,.062),(-.045,.07,.062),(-.045,-.07,.062),(.03,.03,.125),(.02,-.045,.122)]): lathe('or',[(0,-.036),(.01,-.0365),(.025,-.028),(.036,-.008),(.036,.010),(.024,.029),(.009,.0355),(0,.034)],o_,(7.75+p[0],-1.22+p[1],.93+p[2]),32,(i,i*2,0),wob=.04,sub=1)
    bb=box('bread board',(.46,.26,.022),(6.72,-1.3,.942),oak('X',tone='8c6540',dark='56391f',name='walnut'),(0,0,.2),.006); bread((6.70,-1.30,.955))
    tw=fabric('towel','e8e1d2',0,scale=300,slub=.1,coord='UV',col2='9fb3b0'); drape('tt',.42,.6,tw,(6.18,-1.30,.99),[D.objects['islt'],],res=.02,frames=40,seed=8,thick=.003)
    # dining
    T=(7.15,2.25); rs_=[]; top=box('dtop',(2.3,.96,.045),(T[0],T[1],.735),oak('X',tone='a98259',dark='71512f',name='oakD2'),b=.012,seg=4)
    for s in(-1,1): box('dleg',(.09,.70,.71),(T[0]+s*.80,T[1],.355),oak('Z',tone='a98259',dark='71512f',name='oakD2'),b=.02,seg=4)
    box('dbar',(1.55,.05,.12),(T[0],T[1],.60),ox,b=.008)
    C=dchair(); 
    for i,(x,y,r) in enumerate([(-.62,.72,pi+.05),(.02,.70,pi-.04),(.64,.76,pi+.1),(-.60,-.66,.06),(.06,-.72,-.05),(.72,-.80,.35)]): copygroup(C,(T[0]+x,T[1]+y,0),r+0)
    for q in C: D.objects.remove(q)
    ln=fabric('runner','cfc3ab',0,scale=300,slub=.14,coord='UV'); drape('runner',2.75,.36,ln,(T[0],T[1],.80),[top],res=.022,frames=45,seed=3,thick=.003,quality=6)
    vase('dv',[(.05,0),(.10,.07),(.115,.16),(.06,.27),(.042,.31),(.052,.34)],cer,(T[0]+.1,T[1]+.02,.768),.007,wob=.03); branch_in((T[0]+.1,T[1]+.02,1.02),5)
    for i,(x,y) in enumerate([(-.62,.30),(.02,.30),(.64,.30),(-.60,-.30),(.06,-.30),(.66,-.30)]):
        lathe('plate',[(r*1.15,z) for r,z in P],cer,(T[0]+x,T[1]+y,.7605),56); bowl('sb2',.07,.045,[dk,cer][i%2],(T[0]+x,T[1]+y,.770)); s=1 if y>0 else -1
        lathe('tumbler',[(0,0),(.031,0),(.033,.003),(.036,.095),(.0345,.0955),(.0315,.008),(0,.007)],glass(),(T[0]+x+.17*s,T[1]+y-.12*s,.759),40)
        nap=box('nap',(.10,.20,.008),(T[0]+x-.19*s,T[1]+y,.762),ln if i%2 else fabric('clayc','a8674a',0,scale=520,slub=.08),(0,0,.08*i-.2),.003)
        tube('fork',[(T[0]+x-.19*s,T[1]+y-.08,.769),(T[0]+x-.185*s,T[1]+y+.08,.771)],.0028,steel,6)
    # rattan pendant over the table, two ceramic ones over the island
    pendant((T[0],T[1],1.92))
    for x in(6.7,7.8): dome((x,-1.25,2.02),pot)
    # fruit crate, big jar on floor
    vase('floorjar',[(.13,0),(.22,.12),(.25,.32),(.17,.52),(.10,.60),(.13,.66)],pot,(5.02,3.45,0),.015,wob=.03); branch_in((5.02,3.45,.6),9,1.8)
    sh=D.materials.get('sheer') or sheer(); tube('rodk',[(5.35,3.86,3.08),(8.85,3.86,3.08)],.012,iron,12)
    for i,x in enumerate((5.55,8.65)): curtain('sheerK',.55,3.05,sh,(x,3.86,3.07),0,folds=7,depth=.05,seed=21+i,wind=-.12,gather=.1)
    tree('backtree',(8.9,-7.6,-.05),3.6,.09,bark(),D.materials['olive'],seed=9,levels=4,leaves_per=26,trunk=.36,spread=.85,leafL=.085,leafW=.021)
def stone_counter():
    m=newmat('counter',15); n=NT(m); p=n('NewGeometry').outputs['Position']; a=n.noise(p,1.6,8,.62,1.4); r=n.math('ABSOLUTE',n.math('SUBTRACT',a,.5)); b=n.noise(p,5,6,.6)
    c=n.mix(n.ramp(r,[(0,(1,1,1)),(.05,(0,0,0))]),n.mix(b,lin('ece6da'),lin('dcd2c0')),lin('b8a68c')); n.out(n('BsdfPrincipled',i_Base_Color=c,i_Roughness=n.math('ADD',.22,n.math('MULTIPLY',b,.16)),i_Normal=n.bump(b,.0006))); return m
def stool(loc,k):
    ok=oak('Z',tone='a98259',dark='71512f',name='oakD2'); o=[lathe('sseat',[(0,.652),(.11,.655),(.16,.672),(.172,.668),(.172,.645),(.15,.63),(0,.628)],oak('X',tone='a98259',dark='71512f',name='oakD2'),seg=56)]
    for i in range(4): a=pi/4+i*pi/2; o.append(tube('sl',[(.11*math.cos(a),.11*math.sin(a),.635),(.19*math.cos(a),.19*math.sin(a),0)],[.016,.011],ok,12))
    o.append(tube('ring',[(.158*math.cos(2*pi*i/40),.158*math.sin(2*pi*i/40),.24) for i in range(40)],.006,D.materials['blackiron'],8,cyclic=True)); group(o,loc,k*.3)
def branch_in(p,seed,H=.55):
    r=random.Random(seed); olv=D.materials.get('olive') or leafmat('olive','5f7350','7d8c62',back='b3bca4',trans=.22,rough=.4); fr=[]; p=Vector(p)
    for k in range(8):
        a=k*2.4; o=r.uniform(.3,.6)*H; e=[p-Vector((0,0,.18)),p+Vector((.015*math.cos(a),.015*math.sin(a),.02)),p+Vector((o*.5*math.cos(a),o*.5*math.sin(a),H*r.uniform(.45,.6))),p+Vector((o*math.cos(a),o*math.sin(a),H*r.uniform(.65,1.)))]
        pts=spline(e,9); tube('br',pts,[.0035*(1-.7*i/len(pts)) for i in range(len(pts))],bark(),6)
        for i in range(12,len(pts)-1):
            for s in(-1,1):
                t=(pts[i+1]-pts[i]).normalized(); sd=(Matrix.Rotation(r.uniform(0,6),3,t)@t.orthogonal()).normalized(); fr.append((pts[i],t*.7+sd,(0,0,1)))
    scatter_leaves('brl',fr,olv,.065*max(1,H*.8),.017*max(1,H*.8),seed=seed)
def trail(name,p,cer):
    r=random.Random(3); m=leafmat('pothosl','3f6b35','6f9a4a',trans=.3,rough=.3); fr=[]; vase('tp',[(.06,0),(.085,.05),(.08,.12),(.085,.13)],cer,p)
    for k in range(13):
        a=r.uniform(pi*.05,pi*.95); q=Vector(p)+Vector((0,0,.13)); L=r.uniform(.15,.75) if k>3 else .12; e=[q,q+Vector((.07*math.cos(a),.06*math.sin(a),.06)),q+Vector((.16*math.cos(a),.12*math.sin(a)+.02,-.05)),q+Vector((.18*math.cos(a)+r.uniform(-.04,.04),.13*math.sin(a)+.03,-L))]
        pts=spline(e,8); tube('vine',pts,.0018,m,5)
        for i in range(4,len(pts)-1,2): fr.append((pts[i],Vector((r.uniform(-1,1),r.uniform(.2,1),-r.uniform(.2,.9))),(0,1,.6)))
    scatter_leaves(name,fr,m,.075,.055,curl=.25,seed=2)
def basil(name,p,pot):
    r=random.Random(8); m=leafmat('basill','4f8436','7cab4c',trans=.35,rough=.35); vase('bp',[(.05,0),(.07,.05),(.075,.11),(.08,.12)],pot,p); fr=[]
    for k in range(170): a=r.uniform(0,6.28); q=math.sqrt(r.random())*.11; z=.12+.17*(1-(q/.13)**2)*r.uniform(.4,1); fr.append(((p[0]+q*math.cos(a),p[1]+q*math.sin(a),p[2]+z),(math.cos(a),math.sin(a),r.uniform(-.1,.6)),(0,0,1)))
    scatter_leaves(name,fr,m,.045,.03,curl=.3,seed=4)
def bread(p):
    m=newmat('crust',0); n=NT(m); co=n('TexCoord').outputs['Object']; a=n.noise(co,16,6,.7); q=n('SeparateXYZ',i_Vector=co); sl=n.math('SINE',n.math('ADD',n.math('MULTIPLY',q.outputs[0],95.),n.math('MULTIPLY',q.outputs[1],40.))); cut=n.ramp(n.math('MULTIPLY',sl,1.),[(.80,(0,0,0)),(.93,(1,1,1))]); 
    n.out(n('BsdfPrincipled',i_Base_Color=n.mix(cut,n.ramp(a,[(.3,lin('8a4f22')),(.7,lin('c98a4a'))]),lin('ecd3a4')),i_Roughness=.7,i_Normal=n.bump(n.math('SUBTRACT',n.math('MULTIPLY',a,.6),n.math('MULTIPLY',cut,.4)),.02,.8)))
    o=lathe('bread',[(0,-.15),(.03,-.145),(.055,-.11),(.066,-.04),(.067,.03),(.056,.10),(.03,.145),(0,.15)],m,(p[0],p[1],p[2]+.045),48,(0,pi/2,.35),wob=.10,sub=1); o.scale=(.75,1,1)
def pendant(p,R=.36):
    ra=simple('rattan','c39c66',.6,var=.25); x,y,z=p; H=.30; o=[]; 
    prof=lambda t:(R*math.sin(pi*(.12+.60*t))**.8, z+H*(1-t)*1.0)
    for i in range(110):
        a=2*pi*i/110; pts=[]
        for k in range(11): t=k/10; r,h=prof(t); b=a+.55*t*(1 if i%2 else -1); pts.append((x+r*math.cos(b),y+r*math.sin(b),h))
        o.append(tube('rt',pts,.0026,ra,5))
    for t in(0,.25,.5,.75,1): r,h=prof(t); o.append(tube('rr',[(x+r*math.cos(2*pi*i/70),y+r*math.sin(2*pi*i/70),h) for i in range(70)],.005,ra,8,cyclic=True))
    tube('cordp',[(x,y,z+H),(x,y,3.35)],.003,D.materials['blackiron'],6); lathe('pb',[(0,-.05),(.035,-.04),(.05,0),(.035,.04),(.015,.07),(0,.075)],emit('bulbp','ffd6a0',55),(x,y,z+.12),32); return o
def dome(p,mat,R=.15):
    x,y,z=p; pr=[(R*math.sin(a),.17*math.cos(a)) for a in [pi/2*(1-i/14) for i in range(15)]]; lathe('dome',pr+[(max(0,r-.006),h-.006) for r,h in pr[::-1]],mat,p,64,wob=.02)
    tube('cordd',[(x,y,z+.17),(x,y,3.35)],.0028,D.materials['blackiron'],6); lathe('db',[(0,-.03),(.025,-.02),(.035,.01),(.02,.04),(0,.05)],emit('bulbd','ffd6a0',70),(x,y,z+.05),28)
