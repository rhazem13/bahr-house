"""geometry for the browser: world-space triangles with a material id, for shadows, position and walking"""
import sys; sys.path[:0]=['H:/Work/Personal/night-three/bahr/blender']
from lib import *; import json,os
bpy.ops.wm.open_mainfile(filepath='H:/Work/Personal/night-three/bahr/raw/all.blend'); dg=bpy.context.evaluated_depsgraph_get(); OUT='H:/Work/Personal/night-three/bahr/raw/geo/'; os.makedirs(OUT,exist_ok=True)
chunks={}
for o in bpy.context.scene.objects:
    if o.type!='MESH' or o.name.split('.')[0] in('sea','ground'): continue
    e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); n=len(me.vertices); t=len(me.loop_triangles)
    if not t: continue
    v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(o.matrix_world); v=v@M[:3,:3].T+M[:3,3]
    f=np.empty(t*3,np.int32); me.loop_triangles.foreach_get('vertices',f); mi=np.empty(t,np.int32); me.loop_triangles.foreach_get('material_index',mi)
    mat=o.material_slots[0].material if o.material_slots else None; mid=mat.get('mid',0) if mat else 0; nm=o.name.split('.')[0]
    # classes: 0 solid, 1 sheer/translucent, 2 moving foliage near the windows
    far=nm in('sand',) or v[:,1].min()>13.5 or v[:,0].min()<-12
    k='far' if far else ('sheer' if mid==9 and nm!='shade' and nm!='ucan' else ('leaf' if nm in('garden_leaves','indoor_leaves','terr_leaves') else 'near'))
    simp=1 if (not far and mid not in(1,4,2) and t>1500 and nm not in('garden_leaves',)) else 0
    if nm in('basket','bulb','sbulb','flame','db','pb') and nm!='basket': continue
    chunks.setdefault(k,[]).append((nm,v,f,mid,simp)); e.to_mesh_clear()
man=[]
for k,L in chunks.items():
    for i,(nm,v,f,mid,simp) in enumerate(L):
        man.append(dict(chunk=k,name=nm,nv=len(v),nf=len(f),mid=int(mid),simp=simp))
    np.concatenate([v for _,v,_,_,_ in L]).astype(np.float32).tofile(OUT+k+'.v'); np.concatenate([f for _,_,f,_,_ in L]).astype(np.uint32).tofile(OUT+k+'.f'); print(k,sum(len(f) for _,_,f,_,_ in L)//3)
json.dump(man,open(OUT+'man.json','w'))
big=sorted(man,key=lambda m:-m['nf'])[:25]; print([(m['name'],m['nf']//3) for m in big])
