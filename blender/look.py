"""look.py blend out hour x y z yaw pitch fov [w h spp exposure]   quick stills, everything on"""
import sys; sys.path[:0]=['H:/Work/Personal/night-three','H:/Work/Personal/night-three/bahr/blender']
from lib import *; from rig import setup,render; from light import *
A=sys.argv[1:]; bpy.ops.wm.open_mainfile(filepath=f'H:/Work/Personal/night-three/bahr/raw/{A[0]}.blend'); s=bpy.context.scene
shots=[a.split(':') for a in A[1:]]
for out,h,x,y,z,yaw,pit,fov,w,hh,spp,ex in shots:
    h,x,y,z,yaw,pit,fov,ex=map(float,(h,x,y,z,yaw,pit,fov,ex)); setup(s,int(w),int(hh),int(spp)); v,el=sundir(h); c=D.cameras.new('c'); o=link(D.objects.new('c',c)); s.camera=o; o.location=(x,y,z); o.rotation_euler=(pi/2+math.radians(pit),0,-math.radians(yaw)); c.angle=math.radians(fov); c.clip_start=.02
    s.cycles.max_bounces=10; s.cycles.transparent_max_bounces=24
    night=el<0; world('sky',1. if not night else .02); warm=max(0,min(1,el/25)); 
    sun(None if night else v,14*min(1,max(0,el)/12+.15))
    if not night: [l for l in D.lights if l.name.startswith('SUN') and l.users][-1].color=(1,.62+.33*warm,.32+.55*warm)
    for l in [l for l in D.lights if l.name.startswith('SUN') and l.users==0]: D.lights.remove(l)
    lamps(el<6); s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=ex
    render(s,f'H:/Work/Personal/night-three/bahr/raw/{out}.png')
