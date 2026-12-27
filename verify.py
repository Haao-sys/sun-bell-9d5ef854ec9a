"""Run offline on an unmodified copy of SunBell. Requires bpy 4.5.18."""
import bpy,math,sys,hashlib
import numpy as np
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent
source=root/'01_project'/'SunBell.blend'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
before=sha(source)
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
s=bpy.context.scene
D=bpy.data
assert __debug__ and bpy.app.version[:2]==(4,5)
assert not D.libraries and not [x for x in D.images if x.source=='FILE' and not x.packed_file]
assert not list(bpy.utils.blend_paths(absolute=False,packed=False))
assert not [x for x in D.fonts if x.filepath not in ('<builtin>','') and not x.packed_file]
assert not any(t.use_module for t in D.texts)
assert not [o for o in s.objects if o.rigid_body or o.type in ('MESH','FONT','CURVE') and not o.material_slots]
assert not any(m.type in ('FLUID','CLOTH','DYNAMIC_PAINT','PARTICLE_SYSTEM','MESH_CACHE','MESH_SEQUENCE_CACHE')for o in s.objects for m in o.modifiers)
assert len(D.armatures)==1 and len(D.cameras)==6 and len(D.scenes)==1
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1.
assert (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,288,24,1.)
assert s.render.engine=='CYCLES' and s.cycles.samples==5
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1280,720,100)
assert (s.render.image_settings.file_format,s.render.image_settings.color_depth,s.render.image_settings.color_mode)==('PNG','16','RGB')
assert s.render.filepath.startswith('//') and s.view_settings.view_transform=='Standard'
cuts=sorted(s.timeline_markers,key=lambda m:m.frame)
assert [c.frame for c in cuts]==[1,47,112,155,190,241]
for i,c in enumerate(cuts,1):
    assert c.camera and c.camera.name==c.name and c.name.startswith('SH%03d'% (i*10))
    assert c.camera.animation_data.action and c.camera.data.animation_data.action
print("Bpy",bpy.app.version_string,"SHA256",before,flush=True)
players=['Noon']
for n in players:
    rig=s.objects[n+' | FK']
    assert len(rig.data.bones)==31 and rig.animation_data.action
    assert len(rig.animation_data.action.fcurves)>=128
    assert len([o for o in s.objects if o.parent==rig and o.parent_type=='BONE'])==31
def pos(n):return s.objects[n].matrix_world.translation.copy()
def pt(n,x):return pos(n+' / '+x)
print('Objects',len(s.objects),'materials',len(D.materials),'actions',len(D.actions),'rigs 1 bones 31')
def w(n,k,v):return s.objects[n+' / '+k].matrix_world@Vector(v)
def local(n,v):return s.objects[n].matrix_world@Vector(v)
dg=bpy.context.evaluated_depsgraph_get()
def verts(o):
    q=o.evaluated_get(dg);me=q.to_mesh()
    try:
        ar=np.empty(len(me.vertices)*3,dtype=np.float32);me.vertices.foreach_get('co',ar)
        m=np.asarray(q.matrix_world,dtype=float)
        return ar.reshape(-1,3).astype(float)@m[:3,:3].T+m[:3,3]
    finally:q.to_mesh_clear()
s.frame_set(1);bpy.context.view_layer.update()
from mathutils.bvhtree import BVHTree
def tree(o):
    q=o.evaluated_get(dg)
    mesh=q.to_mesh()
    try:
        t=[q.matrix_world@v.co for v in mesh.vertices]
        return BVHTree.FromPolygons(t,[list(p.vertices)for p in mesh.polygons],epsilon=.00001)
    finally:q.to_mesh_clear()
o=s.objects
flame=o['Sun | live core'];carrier=o['Sun | cast'];point=o['Attach | R palm'];gong=o['Boss | contact']
aura=o['Impact | 42 rays']
assert point.parent==o['Noon / Palm.R'] and point.parent.parent==rig and point.parent.parent_bone=='Palm.R'
lock=carrier.constraints['Follow socket to release']
assert lock.type=='COPY_LOCATION'and lock.target==point
assert flame.parent==carrier and gong.parent==o['Bell | pendulum']
g0=aura.modifiers[0].node_group
assert {'GeometryNodeMeshIcoSphere','GeometryNodeMeshCone','GeometryNodeInstanceOnPoints','GeometryNodeRealizeInstances','GeometryNodeSetMaterial','FunctionNodeAlignRotationToVector'}<={n.bl_idname for n in g0.nodes}
assert sum(n.bl_idname=='CompositorNodeGlare' and n.glare_type=='FOG_GLOW' and n.outputs[0].is_linked for n in s.node_tree.nodes)==1
flm=D.materials['Daybreak | 4D flame'].node_tree
assert any(n.type=='TEX_NOISE' and n.noise_dimensions=='4D' for n in flm.nodes)
assert flm.animation_data.action and len(g0.links)>=10
trails=[x for x in s.objects if x.name.startswith('Contrail |')]
rings=[x for x in s.objects if x.name.startswith('Shock |')]
sparks=[x for x in s.objects if x.name.startswith('Scattered ember')]
assert (len(trails),len(rings),len(sparks))==(3,4,55)
assert not any(n.bl_idname.startswith('GeometryNodeSimulation') for g in D.node_groups for n in g.nodes)
print('Effects',len(g0.nodes),'geometry nodes',len(g0.links),'links',len(flm.nodes),'shader nodes',len(s.node_tree.nodes),'compositor nodes',len(sparks),'embers')
s.frame_set(1);bpy.context.view_layer.update()
clothes={};blends={};peak={}
for ob in [o['Noon | '+n]for n in ('sleeve skin.L','sleeve skin.R','coat skin')]:
    mod=ob.modifiers[0]
    assert mod.type=='ARMATURE'and mod.object==rig and mod.use_deform_preserve_volume and mod.show_render
    assert len(ob.vertex_groups)==2 and all(g.name in rig.data.bones for g in ob.vertex_groups)
    for v in ob.data.vertices:assert abs(sum(g.weight for g in v.groups)-1.)<.000001
    blends[ob.name]=sum(len(v.groups)==2 for v in ob.data.vertices)
    assert blends[ob.name]>84
    clothes[ob.name]=verts(ob)
    peak[ob.name]=0.
print('Skin vertices',[len(t)for t in clothes.values()],'blended',list(blends.values()))
visible=[];outside=[];occluded=[];hit=[];metrics=[];armErrors=[];pose={};slow=[];mixcheck=[];centre=[]
rprev=None;miles=[];lastcam='';last=None;change=(0,0,'')
for f in range(1,289):
    s.frame_set(f);bpy.context.view_layer.update()
    assert s.camera==next(x for x in reversed(cuts)if x.frame<=f).camera
    eye=s.camera.matrix_world.translation.copy()
    if lastcam!=s.camera.name:miles.append(0.)
    else:miles[-1]+=(eye-last).length
    lastcam=s.camera.name;last=eye
    for tag in ('R','L'):
        for top,bot,ref in [('Sleeve','Cuff',.349),('Cuff','Palm',.393),('Trouser','Shin',.398),('Shin','Boot',.42)]:
            armErrors.append(abs((pt('Noon',top+'.'+tag)-pt('Noon',bot+'.'+tag)).length-ref))
    for p in rig.pose.bones:
        q=p.matrix.to_quaternion()
        if p.name in pose:
            diff=q.rotation_difference(pose[p.name]).angle
            change=max(change,(round(math.degrees(min(diff,2*math.pi-diff)),5),f,p.name))
        pose[p.name]=q
    for name,ref in clothes.items():
        value=verts(o[name])
        assert np.all(np.isfinite(value))
        peak[name]=max(peak[name],float(np.linalg.norm(value-ref,axis=1).max()))
    point0=carrier.matrix_world.translation.copy()
    assert bool(lock.influence==1.)==(f<=143) and lock.influence in (0.,1.)
    if 30<=f<=143:mixcheck.append((point0-point.matrix_world.translation).length)
    assert flame.hide_render==(f<30 or f>201)
    if 30<=f<=190:
        x,y,z=world_to_camera_view(s,s.camera,point0)
        if min(x,1-x,y,1-y,z)<0:outside.append(f)
        res=s.ray_cast(dg,eye,(point0-eye).normalized(),distance=(point0-eye).length+.002)
        if res[0] and (res[4]==flame or res[4].parent==carrier or res[4].name.startswith(('Contrail','Kindling','Flying cinder','Strike | white','Impact |','Scattered ember','Shock |'))):visible.append(f)
        else:occluded.append((f,res[4].name if res[0]else '-'))
    if 143<=f<=190:centre.append(list(point0))
    if 143<=f<=190 and tree(flame).overlap(tree(gong)):hit.append(f)
    if f in [143,189,190,191,194,200]:
        gap=verts(gong)[:,0].min()-verts(flame)[:,0].max()
        metrics.append((f,round(float(gap),4),round(float(aura.evaluated_get(dg).dimensions.length),3),round(float(gong.parent.rotation_euler.y),4)))
    assert aura.hide_render==(f<190 or f>223)
    assert aura.hide_viewport==aura.hide_render and flame.hide_viewport==flame.hide_render
    assert all(x.hide_viewport==x.hide_render for x in trails+rings+sparks)
    if f==194:
        mesh=verts(aura)
        assert len(mesh)==504 and mesh[:,2].ptp()>3.
    if f in [1,30,77,118,143,190,194,204]:slow.append((f,round(float(carrier.scale.x),5)))
    if 142<=f<=201:
        for t in trails:
            pts=[Vector(p.co[:3])for p in t.data.splines[0].points]
            assert all((p-q).length<.16 for p,q in zip(pts,pts[1:]))
            assert (pts[0]-point0).length<.066
print('Skin peak displacement m',[round(x,4)for x in peak.values()],'bone length max error mm',round(1000*max(armErrors),6),'peak turn deg',change)
print('Camera travel m',[round(v,4)for v in miles],'center offscreen',outside[:15], 'visible',len(visible),'obscured',occluded[:13],len(occluded))
print('Charge',slow,'socket frames',len(mixcheck),'max error mm',round(max(mixcheck)*1000.,6))
travel=np.asarray(centre)
print('Flight x delta',round(float(travel[-1,0]-travel[0,0]),4),'minimum dx',round(float(np.diff(travel[:,0]).min()),5),'first contact',hit)
print('Gap / burst diagonal / bell rad',metrics)
print('Rays 42, shock rings 4, trails 3, mesh tests',flush=True)
assert min(peak.values())>.1 and max(armErrors)<.00001 and change[0]<32.
assert len(miles)==6 and min(miles)>.15 and not outside and not occluded
assert len(mixcheck)==114 and max(mixcheck)<.00001 and float(np.diff(travel[:,0]).min())>0.
assert hit==[190] and metrics[1][1]>.05 and -.04<metrics[2][1]<0.
assert metrics[2][3]==0. and metrics[4][3]<-.15
assert sha(source)==before
print('288 frames / 12 seconds / 24 fps / RGB 16 / 1280x720 / PASS')
