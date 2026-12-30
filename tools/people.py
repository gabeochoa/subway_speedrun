# Blender: turn Rocketbox people into baked walk/idle vertex animations for the engine.  blender -b --python people.py -- NAME...
import bpy,sys,os,struct,time
import numpy as np
from mathutils import Vector
OUT='data/people'; os.makedirs(OUT,exist_ok=True)
M_WALK=['m_walk_neutral_01','m_walk_fast_01','m_walk_neutral_02','m_walk_neutral']; F_WALK=['f_walk_neutral_01','f_walk_fast_01','f_walk_neutral_02','f_walk_neutral']
M_IDLE=['m_cell_phone_textmessage','m_idle_neutral_03','m_idle_waiting_01','m_idle_neutral_05']; F_IDLE=['f_cell_phone_textmessage','f_idle_neutral_03','f_idle_waiting_01','f_idle_neutral_05']
NW,NI=24,24
def imp(p):
    n=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); return [o for o in bpy.data.objects if o not in n]
def ao_bake(ev,W):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=96; sc.cycles.device='CPU'
    if not sc.world: sc.world=bpy.data.worlds.new('w')
    sc.world.light_settings.distance=.6
    m=bpy.data.meshes.new_from_object(ev); m.materials.clear(); m.materials.append(bpy.data.materials.new('x')); o=bpy.data.objects.new('ao',m); o.matrix_world=ev.matrix_world.copy(); sc.collection.objects.link(o)
    for q in bpy.data.objects: q.hide_render=q is not o
    ca=m.color_attributes.new(name='AO',type='FLOAT_COLOR',domain='POINT'); m.color_attributes.active_color=ca
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.bake(type='AO',target='VERTEX_COLORS'); a=np.empty(len(m.vertices)*4,'f4'); m.color_attributes['AO'].data.foreach_get('color',a); a=a.reshape(-1,4)[:,0].copy(); bpy.data.objects.remove(o,do_unlink=True); return a
def convert(name,i):
    t=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30
    new=imp(f'dl/av/{name}/{name}.fbx'); arm=[o for o in new if o.type=='ARMATURE'][0]; me=max((o for o in new if o.type=='MESH'),key=lambda o:len(o.data.polygons))
    arm.animation_data_clear()
    fem='Female' in name; walk=(F_WALK if fem else M_WALK)[i%4]; idle=(F_IDLE if fem else M_IDLE)[(i//2)%4]; frames=[]; heads=[]; stride=0; dur=[0,0]
    m=me.data; uv=m.uv_layers[0].data; mats=[x.name for x in m.materials]; col=[0 if 'body' in x or len(mats)==1 else 1 if 'head' in x else 2 for x in mats]  # one photo for the whole of somebody counts as their body
    key={}; vid=[]; uvs=[]; idx=[]
    m.calc_loop_triangles()
    for tr in m.loop_triangles:
        for l in tr.loops:
            v=m.loops[l].vertex_index; u=uv[l].uv; c=col[tr.material_index]; k=(v,round(u[0],5),round(u[1],5),c)
            if k not in key: key[k]=len(vid); vid.append(v); uvs.append(((min(max(u[0]%1.0 if not 0<=u[0]<=1 else u[0],.002),.998)+c)/3,1-(u[1]%1.0 if not 0<=u[1]<=1 else u[1])))
            idx.append(key[k])
    vid=np.array(vid)
    for ci,(clip,n) in enumerate(((walk,NW),(idle,NI))):
        an=imp(f'dl/anim/{clip}.max.fbx'); src=[o for o in an if o.type=='ARMATURE'][0]; act=src.animation_data.action; f0,f1=act.frame_range
        for pb in arm.pose.bones:
            for c in list(pb.constraints): pb.constraints.remove(c)
            if pb.name in src.pose.bones:
                c=pb.constraints.new('COPY_ROTATION'); c.target=src; c.subtarget=pb.name
                if pb.name=='Bip01 Pelvis': c=pb.constraints.new('COPY_LOCATION'); c.target=src; c.subtarget=pb.name
        arm.location=(0,0,0); arm.rotation_euler=(0,0,0)
        def at(f): sc.frame_set(int(f),subframe=f-int(f)); bpy.context.view_layer.update()
        at(f0); a0=src.matrix_world@src.pose.bones['Bip01 Pelvis'].head; at(f1); a1=src.matrix_world@src.pose.bones['Bip01 Pelvis'].head
        dur[ci]=(f1-f0)/30; mv=(a1-a0) if ci==0 else Vector((0,0,0)); 
        if ci==0: stride=-mv.y
        for k in range(n):
            at(f0+(f1-f0)*k/n); dg=bpy.context.evaluated_depsgraph_get(); ev=me.evaluated_get(dg); em=ev.to_mesh(); W=np.array(ev.matrix_world)
            P=np.empty(len(em.vertices)*3,'f4'); em.vertices.foreach_get('co',P); P=P.reshape(-1,3)@W[:3,:3].T.astype('f4')+W[:3,3].astype('f4'); N=np.empty(len(em.vertices)*3,'f4'); em.vertices.foreach_get('normal',N); N=N.reshape(-1,3)@W[:3,:3].T.astype('f4'); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
            off=np.array(a0+mv*(k/n)); off[2]=0; P=P-off.astype('f4'); h=arm.matrix_world@arm.pose.bones['Bip01 Head'].tail; h=np.array(arm.matrix_world@arm.pose.bones['Bip01 Head'].head)-off
            frames.append((P[vid],N[vid])); heads.append(h); ev.to_mesh_clear()
            if ci==0 and k==0: ao=ao_bake(ev,W)[vid]
        for o in an: bpy.data.objects.remove(o,do_unlink=True)
    P=np.stack([f[0] for f in frames]); N=np.stack([f[1] for f in frames])
    # Blender (x right, -y forward, z up) -> engine (x right, y up, +z forward)
    def cv(a): return np.stack([a[...,0],a[...,2],-a[...,1]],-1)
    P=cv(P).astype('f4'); N=cv(N).astype('f4'); H=cv(np.stack(heads)).astype('f4'); idx=np.array(idx,'u4'); uvs=np.array(uvs,'f4')
    with open(f'{OUT}/{name}.bin','wb') as f:
        f.write(struct.pack('<6I4f',0x50454f50,len(vid),len(idx),NW,NI,0,dur[0],dur[1],stride,0)); f.write(uvs.tobytes()); f.write(idx.tobytes()); f.write(H.tobytes()); f.write(P.tobytes()); f.write(N.tobytes()); f.write(ao.astype('f4').tobytes())
    print('PEOPLE',name,'ao %.2f..%.2f'%(ao.min(),ao.mean()),walk,idle,'verts',len(vid),'tris',len(idx)//3,'stride %.2f dur %.2f %.2f'%(stride,*dur),'height %.2f'%P[0,:,1].max(),'foot %.3f'%P[:NW,:,1].min(),'z %.2f..%.2f'%(P[:NW,:,2].min(),P[:NW,:,2].max()),'%.0fs'%(time.time()-t),flush=True)
failed=[]
for i,n in enumerate(sys.argv[sys.argv.index('--')+1:]):
    try: convert(n.split(':')[0],int(n.split(':')[1]) if ':' in n else i)  # NAME:WHERE bakes one person again with the walk their place in get_people.py gives them
    except Exception as e: import traceback; failed.append(n); print('PEOPLE FAIL',n,traceback.format_exc()[-500:],flush=True)
if failed: sys.exit('PEOPLE %d of these did not bake: %s'%(len(failed),' '.join(failed)))
