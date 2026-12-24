"""passes.py blend view layer[,layer] [scale]   layers: sky glow lamps sun0..sun9 skyF1 skyF2 skyS1.. ; resumable"""
import sys,os; sys.path[:0]=['H:/Work/Personal/night-three','H:/Work/Personal/night-three/bahr/blender']
from lib import *; from rig import setup,render; from light import *; from views import *; from shell import *
B='H:/Work/Personal/night-three/bahr/'
blend,view,layers=sys.argv[1:4]; K=float(sys.argv[4]) if len(sys.argv)>4 else 1.
bpy.ops.wm.open_mainfile(filepath=B+f'raw/{blend}.blend'); s=bpy.context.scene; vl=s.view_layers[0]
c=D.cameras.new('p'); o=link(D.objects.new('p',c)); s.camera=o; c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; c.clip_start=.02; o.location=VIEWS[view]; o.rotation_euler=(pi/2,0,0)
def swap(ids,mat):
    for ob in s.objects:
        for sl in ob.material_slots:
            if sl.material and sl.material.get('mid') in ids: sl.material=mat
def recolor(mid,f):
    for m in D.materials:
        if m.get('mid')==mid: f(m)
import json
for L in layers.split(','):
    out=B+f'raw/{view}/{L}{"" if K==1 else "_t"}.exr'; os.makedirs(os.path.dirname(out),exist_ok=True)
    if os.path.exists(out) and K==1: continue
    big=L=='sky'; ratio=L[:4] in('skyS','skyW','skyK'); w=int((6144 if big else 1536 if L.startswith('sun') else 1024 if ratio else 2048)*K); spp={'sky':72,'glow':90,'lamps':200}.get(L,64)
    s.render.image_settings.media_type='IMAGE'; setup(s,w,w//2,spp,exr=True); s.cycles.max_bounces=10; s.cycles.transparent_max_bounces=24; s.cycles.sample_clamp_indirect=6; s.cycles.blur_glossy=.4; s.cycles.adaptive_threshold=.012
    s.render.image_settings.media_type='MULTI_LAYER_IMAGE'; s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; s.render.image_settings.exr_codec='NONE'; s.render.image_settings.color_depth='16'
    s.render.film_transparent=True; vl.use_pass_diffuse_color=True; vl.use_pass_normal=big; vl.use_pass_z=big
    s.view_settings.view_transform='Standard'
    lamps(L=='lamps'); world({'glow':'glow'}.get(L,'sky' if L.startswith('sky') else 'none')); sun(None)
    if L.startswith('sun'): v,el=sundir(HOURS[int(L[3:])]); sun(v,pi,indirect=True)
    if L in('skyF1','skyF2'): swap((2,12),floor_mat('fv',{'1':'oak','2':'cement'}[L[-1]],2))
    if L[:4] in('skyS','skyW','skyK'):
        from variants import apply_variant; apply_variant(L,swap)
    render(s,out)
    if L.startswith('skyF') or L[:4] in('skyS','skyW','skyK'): bpy.ops.wm.open_mainfile(filepath=B+f'raw/{blend}.blend'); s=bpy.context.scene; vl=s.view_layers[0]; c=D.cameras.new('p'); o=link(D.objects.new('p',c)); s.camera=o; c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; c.clip_start=.02; o.location=VIEWS[view]; o.rotation_euler=(pi/2,0,0)
