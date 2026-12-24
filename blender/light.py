"""Sky, sun and exposure. Sea direction (+Y) is azimuth 300 deg."""
from lib import *
def sundir(h,dec=-3.,lat=31.):
    """h = solar hour. returns unit vector to the sun, elevation deg"""
    H=math.radians((h-12)*15); d=math.radians(dec); l=math.radians(lat)
    e=math.sin(l)*math.sin(d)+math.cos(l)*math.cos(d)*math.cos(H); n=math.cos(l)*math.sin(d)-math.sin(l)*math.cos(d)*math.cos(H); w=math.cos(d)*math.sin(H)
    az=math.atan2(-w,n); q=az-math.radians(300); c=math.hypot(n,w); return Vector((math.sin(q)*c,math.cos(q)*c,e)),math.degrees(math.asin(e))
def world(kind,strength=1.):
    w=D.worlds.new('w'); bpy.context.scene.world=w; t=w.node_tree or None
    if t is None: w.use_nodes=True; t=w.node_tree
    class W: pass
    f=W(); f.node_tree=t; n=NT(f); d=n('NewGeometry').outputs['Incoming']; d=n('VectorMath',operation='SCALE',i_0=d,i_Scale=-1.).outputs[0]; s=n('SeparateXYZ',i_Vector=d); z=s.outputs[2]
    if kind=='none': c=(0,0,0,1)
    elif kind=='sky': # clear-day dome, white-balanced so that tinting per hour happens in the browser
        c=n.ramp(z,[(0.,(.10,.16,.20)),(.012,(1.30,1.38,1.42)),(.10,(1.0,1.16,1.34)),(.35,(.62,.86,1.22)),(1.,(.34,.58,1.02))])
    elif kind=='glow': # band of light where the sun sets
        a=Vector((math.sin(math.radians(-32)),math.cos(math.radians(-32)),.03)).normalized(); k=n('VectorMath',operation='DOT_PRODUCT',i_0=d,i_1=a).outputs['Value']
        lobe=n.ramp(k,[(0.,(0,0,0)),(.45,(.06,)*3),(.80,(.30,)*3),(.95,(1.,)*3),(1.,(2.6,)*3)]); band=n.ramp(z,[(0.,(.1,)*3),(.012,(1.,)*3),(.10,(.72,)*3),(.30,(.22,)*3),(.75,(.03,)*3)])
        c=n.mix(1.,lobe,band,'MULTIPLY')
    b=n('Background',i_0=c,i_1=strength); o=t.nodes.new('ShaderNodeOutputWorld'); t.links.new(b.outputs[0],o.inputs[0]); w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=1024
def lamps(on): 
    for m in D.materials:
        if 'lamp' in m:
            for q in m.node_tree.nodes:
                if q.type=='EMISSION': q.inputs[1].default_value=m['lamp'] if on else 0.
    for l in D.lights:
        if l.get('lamp'): l.energy=l['lamp'] if on else 0
def sun(vec,strength=1.,indirect=False,angle=.53):
    for o in [o for o in D.objects if o.name.startswith('SUN')]: D.objects.remove(o)
    if vec is None: return
    l=D.lights.new('SUN','SUN'); l.energy=strength; l.angle=math.radians(angle); o=link(D.objects.new('SUN',l)); o.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
    if indirect:
        l.use_nodes=True; t=l.node_tree; em=[q for q in t.nodes if q.type=='EMISSION'][0]; lp=t.nodes.new('ShaderNodeLightPath'); g=t.nodes.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=1.5
        t.links.new(lp.outputs['Ray Depth'],g.inputs[0]); t.links.new(g.outputs[0],em.inputs['Strength'])
    return o
