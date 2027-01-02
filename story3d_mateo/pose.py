from dog import *
def arm_down(h,s,deg=42): h.turn('upperarm01.'+s,(0,1,0),(1 if s=='L' else -1)*deg)
def arm_fwd(h,s,deg): h.turn('upperarm01.'+s,(1,0,0),deg*-1)
def _d(h,s,a='lowerarm01.',b='wrist.'): return (Vector(h.J[b+s+'____head'])-Vector(h.J[a+s+'____head'])).normalized()
def elbow(h,s,deg): d=_d(h,s); h.turn('lowerarm01.'+s,d.cross(Vector((0,-1,0))).normalized(),deg)
def twist(h,s,deg): d=_d(h,s); h.turn('lowerarm02.'+s,d,deg*.5); h.turn('wrist.'+s,d,deg*.5)
def curl(h,s,deg,thumb=None,only='2345',spread=0):
    m=1 if s=='L' else -1
    for f in only:
        for k,w in((1,1),(2,1.1),(3,.7)): h.turn(f'finger{f}-{k}.{s}',(0,1,0),m*deg*w)
    t=deg*.5 if thumb is None else thumb
    for k in(2,3): h.turn(f'finger1-{k}.{s}',(0,1,0),m*t)
def knee(h,s,deg): h.turn('lowerleg01.'+s,(1,0,0),deg)
def thigh(h,s,deg): h.turn('upperleg01.'+s,(1,0,0),-deg)
def spine(h,pit=0,yaw=0,roll=0,names=('spine03','spine02','spine01')):
    for n in names: h.turn(n,(1,0,0),pit/len(names)); h.turn(n,(0,0,1),yaw/len(names)); h.turn(n,(0,1,0),roll/len(names))
def head(h,pit=0,yaw=0,roll=0): 
    for n,w in(('neck01',.3),('neck02',.2),('head',.5)): h.turn(n,(1,0,0),pit*w); h.turn(n,(0,0,1),yaw*w); h.turn(n,(0,1,0),roll*w)
def eyes(h,x=0,z=0):
    for s in 'LR': h.turn('eye.'+s,(0,0,1),x); h.turn('eye.'+s,(1,0,0),-z)
def torch(h,s='R'):          # a metal flashlight in the fist
    J=h.J; w=Vector(J['wrist.'+s+'____head']); k=Vector(J[f'finger3-1.{s}____head']); d=(k-w).normalized(); m=1 if s=='L' else -1; n=Vector((0,m,0)).cross(d).normalized(); c=w.lerp(k,.92)+n*.030; ax=(d*.9+Vector((0,-.45,0))).normalized(); mt=proc('tmetal','23262A','3A3E44',90,.35,.15); mt.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.7; q=Vector((0,0,1)).rotation_difference(ax).to_matrix().to_4x4(); out=[]
    b=bmesh.new(); n_=32; pr=[(.0,-.085),(.0155,-.085),(.017,-.08),(.017,.055),(.019,.06),(.026,.085),(.0275,.09),(.0275,.110),(.0245,.110),(.022,.098),(.0,.098)]; R_=[[b.verts.new((r*math.cos(2*math.pi*i/n_),r*math.sin(2*math.pi*i/n_),z)) for i in range(n_)] for r,z in pr]
    for a,e in zip(R_,R_[1:]): [b.faces.new((a[i],a[(i+1)%n_],e[(i+1)%n_],e[i])) for i in range(n_)]
    bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); me=bpy.data.meshes.new('torch'); b.to_mesh(me); b.free(); o=newobj('torch',me,mt); o.data.transform(Matrix.Translation(c)@q); rigid(h,o,'wrist.'+s)
    gl=bpy.data.materials.new('tglass'); gl.use_nodes=True; p=gl.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=(1,.9,.7,1); p.inputs['Emission Strength'].default_value=25; b=bmesh.new(); bmesh.ops.create_circle(b,cap_ends=True,radius=.023,segments=24); me=bpy.data.meshes.new('tg'); b.to_mesh(me); b.free(); g=newobj('tglass',me,gl); g.data.transform(Matrix.Translation(c+ax*.0995)@q); rigid(h,g,'wrist.'+s)
    l=bpy.data.objects.new('tlight',bpy.data.lights.new('tl','SPOT')); bpy.context.scene.collection.objects.link(l); l.data.spot_size=.75; l.data.spot_blend=.6; l.data.color=(1,.88,.68); l.data.shadow_soft_size=.02; l.data.energy=0; h.tl=l; h.trest=(c+ax*.115,ax); h.ts=s; return o
def torch_on(h,e,at=None):
    bpy.context.view_layer.update(); b=h.b('wrist.'+h.ts); M=h.rig.matrix_world@b.matrix@b.bone.matrix_local.inverted(); p=M@h.trest[0]; d=(M.to_3x3()@h.trest[1]) if at is None else Vector(at)-p; h.tl.location=p; h.tl.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); h.tl.data.energy=e
