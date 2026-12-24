import sys; sys.path[:0]=['H:/Work/Personal/night-three','H:/Work/Personal/night-three/bahr/blender']
import time; t0=time.time()
from lib import *
import importlib
random.seed(1); s=reset(); parts=sys.argv[1].split(','); out=sys.argv[2]
from shell import *; build_shell(); print('shell',time.time()-t0,flush=True)
for p in parts:
    if p=='shell': continue
    m=importlib.import_module(p); getattr(m,'build_'+p)(); print(p,round(time.time()-t0),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=f'H:/Work/Personal/night-three/bahr/raw/{out}.blend'); print('saved',time.time()-t0)
