export const COMMON = /* glsl */`#version 300 es
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp samplerCube; precision highp usampler2D; precision highp sampler2DShadow; precision highp sampler2DArrayShadow;
const float PI=3.14159265;
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
`
/** G-buffer: distance to the eye in 0.05 mm steps, 8 bits of material id */
export const GV = /* glsl */`#version 300 es
precision highp float; layout(location=0) in uvec4 q; uniform mat4 vp; uniform vec3 lo; uniform float ext; uniform float time; uniform int sway; out vec3 P; flat out uint id;
void main(){P=lo+vec3(q.xyz)*(ext/65535.); id=q.w;
 if(sway==1){float h=clamp(P.z*.35,0.,1.);float a=P.x*1.7+P.y*2.3;P.xy+=h*(.014*vec2(sin(time*1.1+a),cos(time*.9+a*1.3))+.007*vec2(sin(time*3.1+a*5.),cos(time*2.7+a*4.)));}
 gl_Position=vp*vec4(P,1.);}`
export const GF = /* glsl */`#version 300 es
precision highp float; precision highp int; in vec3 P; flat in uint id; uniform vec3 eye; uniform int ortho; layout(location=0) out uint o;
void main(){float d=ortho==1?(20.-P.z):distance(P,eye); o=(uint(min(d,800.)*20000.)<<8)|id;}`
export const ZF = `#version 300 es
precision highp float; void main(){}`
/** distance cube seen from a standing point: tells what that panorama could see */
export const CF = /* glsl */`#version 300 es
precision highp float; in vec3 P; flat in uint id; uniform vec3 eye; out vec4 o; void main(){o=vec4(distance(P,eye));}`
export const FSV = `#version 300 es
out vec2 uv; void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);uv=p*.5+.5;gl_Position=vec4(p,0,1);}`

/** sky and sea, used for the picture and for reflections */
export const SKY = /* glsl */`
uniform vec3 sunDir; uniform float sunUp; uniform vec3 skyZen,skyHor,skyGlow,sunCol,seaDeep,seaShal; uniform float time,night,cloud;
vec3 skyc(vec3 d,bool full){
 float z=max(d.z,0.); float m=pow(1.-z,5.); vec3 c=mix(skyZen,skyHor,clamp(m*.92+.10*pow(1.-z,28.),0.,1.));
 float az=dot(normalize(d.xy+1e-5),normalize(sunDir.xy)); float mu=dot(d,sunDir);
 float low=smoothstep(.55,.0,sunDir.z);
 c+=skyGlow*(pow(max(az*.5+.5,0.),5.)*exp(-z*5.5)*low + .55*pow(max(mu,0.),14.)*low);
 c+=sunCol*(.05*pow(max(mu,0.),60.)+.20*pow(max(mu,0.),900.))*sunUp;
 if(full){
  vec2 p=d.xy/(d.z+.12); float n=fbm(p*vec2(.9,1.9)+vec2(time*.004,3.)); float w=fbm(p*vec2(2.2,5.5)+n*2.2+vec2(time*.006,9.));
  float k=smoothstep(.50,.86,n*.62+w*.45)*smoothstep(.015,.16,d.z)*cloud;
  vec3 lit=mix(skyHor*1.12,skyGlow*1.5+skyHor*.75,low*(az*.5+.5))+sunCol*.05*sunUp; c=mix(c,lit,k*.62);
  float disc=smoothstep(.99994,.99997,mu); c+=sunCol*disc*30.*sunUp;
  if(night>.01){vec2 s=vec2(atan(d.x,d.y)*220.,d.z*260.);vec2 i=floor(s);float h=hash(i);vec2 f=fract(s)-.5-(vec2(hash(i+7.),hash(i+13.))-.5)*.7;
   c+=night*smoothstep(.014,.0,dot(f,f))*step(.985,h)*(h-.985)*60.*vec3(.8,.9,1.)*.22*smoothstep(.02,.2,d.z)*(.75+.25*sin(time*2.+h*900.));}
 }
 return c;}
const float SEA=-4.6;
float shore(float x){return 38.+3.5*sin(x*.045+.6)+1.6*sin(x*.13+2.);}
uniform sampler2D waveT;
vec3 seac(vec3 eye,vec3 d,out float shoreMask){
 float t=(SEA-eye.z)/min(d.z,-1e-4); vec3 P=eye+d*t; float off=P.y-shore(P.x);
 vec2 g=vec2(0); float px=t*.0009; // footprint
 vec2 q=P.xy; float tm=time;
 vec4 a=texture(waveT,q*.031+vec2(.011,-.020)*tm),b=texture(waveT,q*.083+vec2(-.021,-.031)*tm),c=texture(waveT,q*.23+vec2(.045,-.07)*tm);
 float calm=smoothstep(0.,40.,off)*.75+.25;
 g=((a.xy-.5)*1.05+(b.xy-.5)*.85+(c.xy-.5)*.55)*calm*.85; g.y*=1.25;
 float swell=sin(P.y*.32+P.x*.03+tm*.55+a.z*5.)*.5+.5; g.y+=.05*(swell-.5)*calm;
 float far=smoothstep(60.,1400.,t); g*=mix(1.,.42,far);
 vec3 n=normalize(vec3(-g,1.)); vec3 r=reflect(d,n); r.z=abs(r.z)+.02*far; r=normalize(r);
 float cosi=max(dot(-d,n),.0); float F=.02+.98*pow(1.-cosi,5.); F=mix(F,min(F,.52),far); F*=.86;
 float depth=max(off,0.); float bars=smoothstep(.25,.75,a.w*.6+b.w*.4);
 vec3 body=mix(seaShal*1.18,seaShal,smoothstep(0.,16.,depth)); body=mix(body,mix(seaShal,seaDeep,.55),smoothstep(22.,75.,depth+12.*(a.z-.5))); body=mix(body,seaDeep,smoothstep(60.,260.,depth+60.*(b.z-.5)));
 body*=.86+.28*bars*smoothstep(400.,20.,depth); body*=.9+.2*swell;
 vec3 col=mix(body,skyc(r,false),F);
 vec3 h=normalize(sunDir-d); float nh=max(dot(n,h),0.); float al=mix(.10,.22,far); float D=al*al/(PI*pow(nh*nh*(al*al-1.)+1.,2.)); col+=sunCol*sunUp*min(D,60.)*.028*(.35+.65*F)*smoothstep(-.01,.05,sunDir.z);
 // surf
 float w1=off-1.1-1.6*(sin(tm*.42+P.x*.05)*.5+.5)-1.3*a.z, w2=off-7.5-2.2*sin(tm*.31+P.x*.035+1.)-3.*a.z, w3=off-15.-3.*sin(tm*.23+P.x*.02+2.)-4.*b.z;
 float lace=smoothstep(.30,.72,c.w*.55+b.w*.55);
 float foam=smoothstep(1.1,.0,abs(w1))*.95+smoothstep(1.5,0.,w2>0.?w2*.8:-w2*3.)*lace*.9+smoothstep(1.4,0.,w3>0.?w3*.7:-w3*3.)*lace*.6+smoothstep(2.2,0.,off)*lace*.8;
 vec3 fl=(skyHor*.62+skyZen*.18)+sunCol*sunUp*max(sunDir.z,0.)*.30; col=mix(col,fl,clamp(foam,0.,1.)*.92);
 float hz=1.-exp(-t/1500.); vec3 hd=normalize(vec3(d.xy,.004)); col=mix(col,skyc(hd,false),hz*.88);
 shoreMask=smoothstep(-.6,.5,off-.9*sin(tm*.42+P.x*.05)*.5); return col;}
vec3 outside(vec3 eye,vec3 d){
 if(d.z>=0.) return skyc(d,true);
 float m; vec3 s=seac(eye,d,m); float k=smoothstep(-.0012,.0,d.z); return mix(s,skyc(normalize(vec3(d.xy,.002)),false),k);}
`
/** PLAIN: the same picture while no material has been changed. It builds in a quarter of the time, so the first visit opens with it */
export const MAIN = /* glsl */`
in vec2 uv; out vec4 o; uniform vec2 res; uniform mat3 cam; uniform vec2 tanf; uniform vec3 eye; uniform usampler2D gbuf; uniform int gscale;
uniform sampler2D skyA,albA; uniform sampler2DArray arrA,sunA;
#ifdef WALK
uniform sampler2D skyB,albB; uniform sampler2DArray arrB,sunB; uniform samplerCube visA,visB;
#endif
 uniform vec3 CA,CB; uniform float mv; // 0 → at A, 1 → at B
uniform sampler2DArray floorT; uniform sampler2DShadow shOpq; uniform sampler2DShadow shAux; uniform mat4 lvp; uniform mat4 lvp2; uniform float lz,lz2;
uniform int si; uniform float sf; uniform vec4 gains; /* sky, sun, glow, lamps */ uniform vec3 skyTint,glowTint,lampTint; uniform float expo,room; uniform vec2 have;
uniform ivec2 fl,sofa,wall,kit; uniform vec4 flP,sofaP,wallP,kitP; uniform vec3 sofaC[3],wallC[3],kitC[3];
 uniform float aspect; uniform float grain;
vec2 eq(vec3 d){return vec2(atan(d.x,d.y)/(2.*PI)+.5,.5-asin(clamp(d.z,-1.,1.))/PI);}
vec3 dec(vec3 y,float M,float c){return (exp(y*log(1.+M*c))-1.)/c;}
vec3 lin(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}
vec4 T(sampler2D t,vec2 u){return textureGrad(t,u,dFdx(vec2(0)),dFdy(vec2(0)));}
vec4 TA(sampler2DArray t,vec2 u,float l){return textureLod(t,vec3(u,l),0.);}
/** very dim light was stored with too few steps of colour to be opened up: keep its strength, give it one quiet tone */
vec3 calm(vec3 l,float t){float y=dot(l,vec3(.2126,.7152,.0722)); return mix(l,y*vec3(1.075,.985,.90),.92*(1.-smoothstep(t*.25,t,y)));}
struct Px{vec3 sky,sun,glow,lamp,alb,nrm;float a;};
float wave(vec3 P,vec4 c){float d=distance(P,c.xyz)+.10*(fbm(P.xy*3.+P.z*3.)-.5);return smoothstep(0.,-.16,d-c.w);}
float edge(vec3 P,vec4 c){float d=distance(P,c.xyz)+.10*(fbm(P.xy*3.+P.z*3.)-.5);return exp(-pow((d-c.w)/.05,2.));}
vec3 ratio(sampler2DArray s,vec2 u,int g,int v){return v==0?vec3(1):TA(s,u,float(10+g*2+v-1)).rgb*2.;}
/** lamp light is stored small: gather it only from texels of the same surface colour, so edges stay crisp */
vec3 lampAt(sampler2DArray ar,sampler2D al,vec2 u,vec3 a){vec2 z=vec2(2048,1024),g=u*z-.5,f=fract(g),b=floor(g)+.5; vec3 s=vec3(0); float W=0.; for(int i=0;i<4;i++){vec2 o=vec2(i&1,i>>1),q=(b+o)/z; float w=mix(1.-f.x,f.x,o.x)*mix(1.-f.y,f.y,o.y)+.03; vec3 e=lin(textureLod(al,q,0.).rgb)-a; w*=exp(-dot(e,e)*90.)+1e-3; s+=w*dec(max(TA(ar,q,1.).rgb+(hash(gl_FragCoord.xy+float(i)*17.)-.5)/200.,0.),20.,400.); W+=w;} return s/W;}
void look(sampler2D sk,sampler2D al,sampler2DArray ar,sampler2DArray sa,vec3 d,vec3 P,int id,out Px p){
 vec2 u=eq(d); vec4 s=textureLod(sk,u,0.); p.a=s.a; vec3 beauty=dec(s.rgb,1.2,60.); p.alb=lin(textureLod(al,u,0.).rgb); vec3 e=vec3(.05);
 vec3 demo=beauty/(p.alb+e); vec3 L=demo; vec3 alb=p.alb;
 vec3 r=vec3(1);
#ifndef PLAIN
 // floors
 if(fl.x+fl.y>0){float w=wave(P,flP);
  vec3 a=fl.x==0?demo:dec(TA(ar,u,float(1+fl.x)).rgb,2.5,40.), b=fl.y==0?demo:dec(TA(ar,u,float(1+fl.y)).rgb,2.5,40.);
  L=mix(a,b,w); if(id==2||id==12){vec2 q=P.xy/3.6; q.y=1.-q.y; vec2 gx=vec2(distance(P,eye)*.0011/3.6,0),gy=gx.yx;
   vec3 tint=id==12?vec3(.80,.745,.66):vec3(1); vec3 aa=fl.x==0?p.alb:lin(textureGrad(floorT,vec3(q,float(fl.x-1)),gx,gy).rgb)*tint, bb=fl.y==0?p.alb:lin(textureGrad(floorT,vec3(q,float(fl.y-1)),gx,gy).rgb)*tint; alb=mix(aa,bb,w);}}
 r=mix(ratio(sa,u,0,sofa.x),ratio(sa,u,0,sofa.y),wave(P,sofaP))*mix(ratio(sa,u,1,wall.x),ratio(sa,u,1,wall.y),wave(P,wallP))*mix(ratio(sa,u,2,kit.x),ratio(sa,u,2,kit.y),wave(P,kitP));
 if(id==5) alb*=mix(sofaC[sofa.x],sofaC[sofa.y],wave(P,sofaP))/sofaC[0];
 if(id==4) alb*=mix(wallC[wall.x],wallC[wall.y],wave(P,wallP))/wallC[0];
 if(id==6&&kit.x+kit.y>0){vec3 a=kit.x==0?p.alb:kitC[kit.x],b=kit.y==0?p.alb:kitC[kit.y];alb=mix(a,b,wave(P,kitP));}
#endif
 L=calm(L*r,.16); vec3 k=(alb+e);
 p.sky=L*k; vec3 x=mix(dec(TA(sa,u,float(si)).rgb,3.,30.),dec(TA(sa,u,float(si+1)).rgb,3.,30.),sf); p.sun=calm(x,.10)*k*r;
 p.glow=dec(TA(ar,u,0.).rgb,2.5,40.)*k*r; p.lamp=(lampTint.x>.01?lampAt(ar,al,u,lin(textureLod(al,u,0.).rgb)):vec3(0))*k*r; p.nrm=normalize(TA(ar,u,4.).rgb*2.-1.+1e-4); p.alb=alb;}
#ifdef WALK
/** nearest thing in this direction, widened a little so that outlines never bleed onto what is behind them */
float nearest(samplerCube c,vec3 v){vec3 a=normalize(v),x=normalize(abs(a.z)>.9?cross(a,vec3(0,1,0)):cross(a,vec3(0,0,1))),y=cross(a,x); float m=textureLod(c,a,0.).r; for(int i=0;i<8;i++){float q=float(i)*.7854,e=(i&1)==0?.0045:.0085; m=min(m,textureLod(c,a+(x*cos(q)+y*sin(q))*e,0.).r);} return m;}
void borrow(sampler2D sk,sampler2D al,sampler2DArray ar,sampler2DArray sa,vec3 d,float w,inout vec3 fs,inout vec3 fu,inout vec3 fg,inout vec3 fl2,inout vec3 fa,inout float W){
 vec2 u=eq(d); vec3 a=lin(textureLod(al,u,0.).rgb); vec4 s0=textureLod(sk,u,0.); w*=smoothstep(.9,1.,s0.a)*smoothstep(.01,.05,a.g); fs+=w*(fl.y>0?dec(TA(ar,u,float(1+fl.y)).rgb,2.5,40.):min(dec(s0.rgb,1.2,60.)/(a+.05),vec3(1.))); fu+=w*dec(TA(sa,u,float(si)).rgb,3.,30.); fg+=w*dec(TA(ar,u,0.).rgb,2.5,40.); fl2+=w*dec(TA(ar,u,1.).rgb,20.,400.); fa+=w*a; W+=w;}
#endif
vec2 G(int i){float r=sqrt((float(i)+.5)/12.),a=float(i)*2.39996; return r*vec2(cos(a),sin(a));}
float aux(vec2 p,float l,float z){return textureLod(shAux,vec3(clamp(p,.002,.998)*.5+vec2(mod(l,2.),floor(l*.5))*.5,z),0.);}
float shadow(vec3 P,vec3 N,int id,float rot){
 float lift=id==8?.006:(id==9?.02:(id==3?.03:.012)); float nl=dot(N,sunDir); vec3 Q=P+N*sign(nl)*lift*(1.2-abs(nl)*.6)+sunDir*(id==9?.09:.006);
 vec4 c=lvp*vec4(Q,1.); vec3 s=c.xyz*.5+.5; float cs=cos(rot),sn=sin(rot); mat2 R=mat2(cs,sn,-sn,cs); float v=0.;
 if(all(greaterThan(s.xy,vec2(.01)))&&all(lessThan(s.xy,vec2(.99)))){
  // how far away is the thing that blocks the sun? three slices towards the light
  float hg=.12; for(int i=0;i<3;i++){vec2 g=R*G(i*4+1); hg+=.30*(1.-textureLod(shOpq,vec3(s.xy+g*lz*.6,s.z-.45/lz2),0.))+.50*(1.-textureLod(shOpq,vec3(s.xy+g*lz*2.,s.z-1.6/lz2),0.))+.95*(1.-textureLod(shOpq,vec3(s.xy+g*lz*5.,s.z-4./lz2),0.));}
  float rad=max(hg*lz,.00035),leaf=0.,sheer=0.;
  for(int i=0;i<12;i++){vec2 u=s.xy+R*G(i)*rad; v+=textureLod(shOpq,vec3(u,s.z),0.); if((i&1)==0){leaf+=aux(s.xy+R*G(i)*max(rad,lz*2.),0.,s.z); sheer+=aux(s.xy+R*G(i)*lz*1.5,1.,s.z);}}
  v/=12.; v*=mix(id==8?.45:.08,1.,leaf/6.); if(id!=9) v*=mix(.40,1.,sheer/6.);
 } else {c=lvp2*vec4(Q+N*.05,1.); s=c.xyz*.5+.5; if(any(lessThan(s.xy,vec2(0)))||any(greaterThan(s.xy,vec2(1)))) return 1.; for(int i=0;i<6;i++) v+=aux(s.xy+R*G(i*2)*.0012,2.,s.z); v/=6.;}
 return v;}
vec3 agx(vec3 c){const mat3 A=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104);
 c=A*max(c,0.); c=clamp((log2(max(c,1e-10))+12.47393)/(4.026069+12.47393),0.,1.); vec3 x2=c*c,x4=x2*x2; c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232;
 c=pow(max(c,0.),vec3(1.22)); c=mix(c,c*c*(3.-2.*c),.22)*1.02; float l=dot(c,vec3(.2126,.7152,.0722)); c=l+(c-l)*1.10;
 const mat3 I=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116); return clamp(I*c,0.,1.);}
void main(){
 vec2 nd=uv*2.-1.; vec3 d=normalize(cam*vec3(nd*tanf,-1.)); ivec2 ip=ivec2(gl_FragCoord.xy)*gscale; ivec2 gs=textureSize(gbuf,0);
 uint g=texelFetch(gbuf,min(ip,gs-1),0).r; int id=int(g&255u); float dist=float(g>>8)/20000.; bool hit=dist>0.; vec3 P=hit?eye+d*dist:eye+d*4000.;
 
#ifdef WALK
 vec3 dA=normalize(P-CA), dB=normalize(P-CB); vec3 gX=dFdx(P),gY=dFdy(P),gN=cross(gX,gY); gN=length(gN)>0.?normalize(gN):gN;
#endif
 Px p; float w=0.;
#ifndef WALK
 look(skyA,albA,arrA,sunA,d,P,id,p);
#else
 { Px q; look(skyA,albA,arrA,sunA,dA,P,id,p); look(skyB,albB,arrB,sunB,dB,P,id,q);
  float ea=distance(P,CA),eb=distance(P,CB); float ga=.012/max(abs(dot(gN,dA)),.06),gb=.012/max(abs(dot(gN,dB)),.06); float fo=id==9?.22:0.; /* the folds of a curtain hide each other: the next fold is close enough */ float va=!hit?1.:smoothstep(fo+.12+(.02+ga)*ea,fo+.04+(.006+ga)*ea,ea-nearest(visA,P-CA)), vb=!hit?1.:smoothstep(fo+.12+(.02+gb)*eb,fo+.04+(.006+gb)*eb,eb-nearest(visB,P-CB));
  float t=smoothstep(.12,.88,mv); float a=(1.-t)*(va+.004),b=t*(vb+.004); w=b/(a+b);
  p.sky=mix(p.sky,q.sky,w);p.sun=mix(p.sun,q.sun,w);p.glow=mix(p.glow,q.glow,w);p.lamp=mix(p.lamp,q.lamp,w);p.alb=mix(p.alb,q.alb,w);p.nrm=normalize(mix(p.nrm,q.nrm,w));p.a=mix(p.a,q.a,w);
  if(hit&&id!=8) p.a=1.;
  if(!hit){p.sky=p.sun=p.glow=p.lamp=p.alb=vec3(0);p.a=0.;}
  // neither standpoint ever saw this spot: borrow light and colour from the seen parts of the same surface around it
  float seen=max(va,vb); if(hit&&seen<.96){ float s=1.-smoothstep(.3,.96,seen); vec3 ga0=id==8?vec3(.10,.14,.05):(id==7?vec3(.2,.5,.5):(id==1||id==4||id==9?vec3(.80,.75,.67):(id==2||id==12?vec3(.66,.61,.53):(id==5?sofaC[0]:p.alb)))), k0=1./(p.alb+.05); float W=.12*s+1e-5;
   vec3 fs=mix(vec3(.17,.16,.14)/room,clamp(p.sky*k0,vec3(.03)/room,vec3(.34)),smoothstep(.05,.2,dot(p.alb,vec3(.4))))*W,fu=min(p.sun*k0,vec3(.3))*W,fg=min(p.glow*k0,vec3(.3))*W,fl2=min(p.lamp*k0,vec3(.5))*W,fa=ga0*W;
   if(id!=8){ vec3 N=abs(gN.z)>.9?vec3(0,0,1):gN, U=normalize(abs(N.z)>.9?cross(N,vec3(0,1,0)):cross(N,vec3(0,0,1))), V=cross(N,U); float rot=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*.7854;
    for(int r=0;r<4;r++){float R=.14*pow(2.2,float(r)); for(int k=0;k<8;k++){float an=float(k)*.7854+rot; vec3 Q=P+(U*cos(an)+V*sin(an))*R; float qa=distance(Q,CA),qb=distance(Q,CB);
      float oa=1.-smoothstep(.02,.05+(.012+ga)*qa,abs(qa-nearest(visA,Q-CA))), ob=1.-smoothstep(.02,.05+(.012+gb)*qb,abs(qb-nearest(visB,Q-CB))); float ww=1./(R*sqrt(R));
      if(oa>.01) borrow(skyA,albA,arrA,sunA,normalize(Q-CA),oa*ww*(1.02-t),fs,fu,fg,fl2,fa,W); if(ob>.01) borrow(skyB,albB,arrB,sunB,normalize(Q-CB),ob*ww*(.02+t),fs,fu,fg,fl2,fa,W);}}}
   float m=1./W; fs=calm(fs*m,.16);fu=calm(fu*m,.10);fg*=m;fl2*=m; vec3 al=fa*m;
   if((id==2||id==12)&&fl.y>0) al=mix(al,q.alb,.85); if(id==5) al=sofaC[sofa.y]; if(id==4) al=wallC[wall.y];
   vec3 k=al+.05; p.sky=mix(p.sky,fs*k,s);p.sun=mix(p.sun,fu*k,s);p.glow=mix(p.glow,fg*k,s);p.lamp=mix(p.lamp,fl2*k,s);p.alb=mix(p.alb,al*((id==2||id==12||id==1||id==4)?1.:.3),s);p.nrm=normalize(mix(p.nrm,dot(gN,d)>0.?-gN:gN,s)+1e-4);p.a=mix(p.a,1.,s);}}
#endif
 vec3 c=p.sky*skyTint*gains.x+p.sun*sunCol*gains.y+p.glow*glowTint*gains.z+p.lamp*lampTint*gains.w;
 // sunlight: traced against the real geometry, every frame, four sub-pixels
 vec3 sunE=vec3(0);
 if(gains.y>.001){ float n4=gscale>1?4.:1.; float ign=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2831;
  float acc=0.,sp=0.;
  for(int k=0;k<int(n4);k++){ ivec2 q=ip+ivec2(k&1,k>>1); uint gg=texelFetch(gbuf,min(q,gs-1),0).r; float dd=float(gg>>8)/20000.; if(dd<=0.) continue; int j=int(gg&255u);
   vec2 nn=(vec2(q)+.5)/vec2(gs)*2.-1.; vec3 dk=normalize(cam*vec3(nn*tanf,-1.)); vec3 Pk=eye+dk*dd; vec3 N=j==3?normalize(vec3(p.nrm.xy*.35,1.)):p.nrm; float nl=dot(N,sunDir); float f=max(nl,0.);
   if(j==9) f=abs(nl)*.95;
#ifdef WALK
   if(j==9) f*=max(max(1.-mv*8.,mv*8.-7.),0.); // the light in a moving fold is a thread one pixel wide: it only flickers
#endif
   if(j==8) f=max(nl,0.)+.5*max(-nl,0.); if(f<=.002) continue;
   if(j==7){ f*=.0; }
   float v=shadow(Pk,N,j,ign+float(k)*1.7); acc+=f*v;
   if(j==2||j==14||j==15||j==12){vec3 h=normalize(sunDir-dk); float nh=max(dot(N,h),0.),al=(fl.y==1?.16:.12); float D=al*al/(PI*pow(nh*nh*(al*al-1.)+1.,2.)); float F=.04+.96*pow(1.-max(dot(sunDir,h),0.),5.); sp+=min(D*F*.25/max(.12,-dk.z),6.)*v*f/max(nl,.02)*.8;}
  }
  sunE=sunCol*gains.y*(p.alb*acc/n4+sp/n4*PI*.32);
  if(id==7){ // pool: light through moving water onto the tiles
   vec2 q=P.xy+d.xy/max(-d.z,.12)*.7; float t=time*.5; float z1=1.-abs(vn(q*3.1+vec2(t,t*.6))*2.-1.), z2=1.-abs(vn(q*3.7-vec2(t*.8,t*.5)+5.)*2.-1.); float ca=pow(z1*z2,3.)*3.4;
   vec3 N=vec3(0,0,1); sunE=sunCol*gains.y*vec3(.10,.34,.36)*(.55+ca)*max(sunDir.z,.0)*shadow(P,N,2,ign);
   vec2 rp=(texture(waveT,P.xy*.35+vec2(.02,.03)*time).xy-.5)*.35+(texture(waveT,P.xy*.9-vec2(.03,.01)*time).xy-.5)*.2; vec3 n=normalize(vec3(-rp,1.)); vec3 r=reflect(d,n); r.z=abs(r.z); vec3 h=normalize(sunDir-d); float nh=max(dot(n,h),0.); sunE+=sunCol*sunUp*min(.0036/(PI*pow(nh*nh*(.0036-1.)+1.,2.)),40.)*.03;
   c*=1.+.35*(z1*z2-.4)*(gains.w+.4)*.5; float F=.02+.98*pow(1.-max(dot(-d,n),0.),5.); c+=(skyc(r,false)-skyc(normalize(vec3(d.xy,-d.z)),false))*F*.8;}
  }
 c+=sunE; float inside=(1.-smoothstep(3.6,5.2,eye.y))*step(-4.6,eye.x); float outP=hit?max(smoothstep(4.2,4.9,P.y),smoothstep(-4.45,-4.9,P.x)):1.; float hold=mix(1.,.66/room,inside*outP*smoothstep(-.02,.12,sunDir.z)); c*=hold; vec3 bg=vec3(0); if(p.a<.999) bg=outside(eye,d); c+=bg*(1.-p.a)*mix(1.,.9/room,inside*smoothstep(-.02,.12,sunDir.z));
#ifndef PLAIN
 // material front: a thin bright seam while it spreads
 if((id==2||id==12)&&fl.x!=fl.y) c*=1.+.35*edge(P,flP); if(id==5&&sofa.x!=sofa.y) c*=1.+.3*edge(P,sofaP); if(id==4&&wall.x!=wall.y) c*=1.+.3*edge(P,wallP); if(id==6&&kit.x!=kit.y) c*=1.+.3*edge(P,kitP);
#endif
 c*=expo*vec3(.955,1.,1.075); vec2 vg=(uv-.5)*vec2(min(aspect,1.4),1.); c*=1.-.32*dot(vg,vg);
 c=agx(c); 
 c+=(hash(gl_FragCoord.xy+fract(time)*61.)-.5)*(1./255.+grain); o=vec4(c,1);}
`

/** the architect's sheet, laid over the room and washed away from the sea inwards: src + room * alpha */
export const PAPER = /* glsl */`
in vec2 uv; out vec4 o; uniform mat3 cam; uniform vec2 tanf; uniform vec3 eye; uniform usampler2D gbuf; uniform int gscale; uniform float draw,inkIn; uniform sampler2D lineT;
void main(){ vec3 d=normalize(cam*vec3((uv*2.-1.)*tanf,-1.)); vec2 u=vec2(atan(d.x,d.y)/(2.*PI)+.5,.5-asin(clamp(d.z,-1.,1.))/PI);
 vec3 s=(mix(vec3(-4.7,-4.4,0.),vec3(4.7,5.2,3.3),step(0.,d))-eye)/d; vec3 B=eye+d*min(s.x,min(s.y,s.z)); float r0=length(B.xy-vec2(0.,4.2));
 vec2 jit=(vec2(vn(u*vec2(330,165)),vn(u*vec2(330,165)+40.))-.5)*.0008; vec4 ln=textureLod(lineT,u+jit,0.);
 float pg=vn(gl_FragCoord.xy*.55)*.5+vn(gl_FragCoord.xy*.21)*.5; vec3 paper=vec3(.955,.940,.905)*(.965+.05*pg);
 float rv=smoothstep(0.,1.,inkIn*1.9-.10*r0-.25*vn(u*vec2(26,13))); float ink=clamp(ln.r*1.15,0.,1.)*(.62+.5*pg)*rv;
 vec2 hp=gl_FragCoord.xy; float hs=smoothstep(.55,.95,sin((hp.x+hp.y*.85)*.62+2.*vn(hp*.05))*.5+.5+.25*(pg-.5)); float shade=ln.g*hs*.34*rv*smoothstep(.45,1.,inkIn);
 vec3 sheet=mix(paper,vec3(.17,.20,.24),clamp(ink+shade,0.,.92)); if(draw<=0.){o=vec4(sheet,0.);return;}
 uint g=texelFetch(gbuf,min(ivec2(gl_FragCoord.xy)*gscale,textureSize(gbuf,0)-1),0).r; float dist=float(g>>8)/20000.; float reach=dist>0.?length((eye+d*dist).xy-vec2(0.,4.2)):0.;
 float n=fbm(u*vec2(46,23)+fbm(u*vec2(90,45))*1.6), e=draw*15.6-1.9-reach-3.2*(n-.2);
 float k=(1.-.12*exp(-e*e*3.))*mix(1.,.55,ink); float a=smoothstep(-.6,.5,e),b=smoothstep(.5,2.6,e);
 o=vec4(mix(mix(sheet,paper*.25*k,a),vec3(0),b),mix(a*.78*k,1.,b)); }`
