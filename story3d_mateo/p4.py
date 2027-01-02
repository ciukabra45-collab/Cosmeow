import bpy,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
from pose import *
W=sys.argv[1]; Q=int(sys.argv[2]); SC=bpy.context.scene
w=bpy.data.worlds.new('w'); SC.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=hexl('1B2C4E'); bg.inputs[1].default_value=.35
def area(p,q,e,c,s=1.2,sp=None): l=bpy.data.objects.new('a',bpy.data.lights.new('a','AREA')); l.data.energy=e; l.data.color=c; l.data.size=s; l.location=p; l.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); SC.collection.objects.link(l)
def box(c,s,m): b=bmesh.new(); bmesh.ops.create_cube(b,size=1,matrix=Matrix.Translation(c)@Matrix.Diagonal((*s,1))); bmesh.ops.bevel(b,geom=b.edges[:],offset=.006,segments=2,affect='EDGES'); me=bpy.data.meshes.new('b'); b.to_mesh(me); b.free(); return newobj('b',me,m)
WD=[proc('wood%d'%i,a,b,(9),.75,.8,.006) for i,(a,b) in enumerate((('2E1C10','6B4527'),('3A2414','7A5230'),('281810','5C3A22')))]
for m in WD: n=next(x for x in m.node_tree.nodes if x.type=='TEX_NOISE'); mp=m.node_tree.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.09); tc=next(x for x in m.node_tree.nodes if x.type=='TEX_COORD'); m.node_tree.links.new(tc.outputs['Object'],mp.inputs[0]); m.node_tree.links.new(mp.outputs[0],n.inputs['Vector'])
R=random.Random(1)
def wall(y): 
    for i in range(24): box((-2.3+i*.2,y+R.uniform(-.008,.008),1.5),(.192,.04,3.4),WD[i%3])
def floor():
    for i in range(24): o=box((0,0,0),(.19,.04,4),WD[(i*2)%3]); o.rotation_euler=(math.pi/2,0,0); o.location=(-2.3+i*.2,0,-.022)
AMB=(1,.62,.30); MOON=(.45,.62,1)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); SC.collection.objects.link(cam); SC.camera=cam; SC.render.engine='CYCLES'; SC.cycles.samples=Q; SC.cycles.use_denoising=True; SC.view_settings.view_transform='AgX'; SC.render.resolution_x=720; SC.render.resolution_y=1280; SC.render.resolution_percentage=100 if Q>30 else 50
def shot(p,q,f,n,ap=0): 
    cam.location=p; cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=f
    if ap: cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(Vector(q)-Vector(p)).length; cam.data.dof.aperture_fstop=ap
    SC.render.filepath=f'/tmp/s6/c_{n}.png'; bpy.ops.render.render(write_still=True)
if W=='m':
    h=make_mateo(); torch(h,'R'); arm_down(h,'L',44); elbow(h,'L',22); curl(h,'L',22); arm_down(h,'R',40); arm_fwd(h,'R',10); elbow(h,'R',52); curl(h,'R',58,40)
    spine(h,4,-8); head(h,-2,14); eyes(h,12,0); thigh(h,'R',8); knee(h,'R',10)
    h.face(eyebrows_left_inner_up=.9,eyebrows_right_inner_up=.9,eyebrows_left_up=.5,eyebrows_right_up=.5,eye_left_opened_up=.6,eye_right_opened_up=.6,mouth_open=.18,mouth_part_later=.3)
    wall(1.1); floor(); torch_on(h,45,(-.9,-3,.9)); area((1.5,-1.5,2.2),(0,0,1.4),48,AMB,.5); area((-1.9,.6,2.3),(0,0,1.4),50,MOON,.9); area((-.5,-2.6,1.3),(0,0,1.2),14,(.8,.85,1),1.5); shot((.12,-2.3,1.50),(-.02,0,1.30),46,'mateo',3.5)
if W=='r':
    h=make_rosa(); 
    for s in 'LR': arm_down(h,s,36); arm_fwd(h,s,4); elbow(h,s,34); curl(h,s,28)
    h.turn('lowerarm01.L',(0,1,0),18); h.turn('lowerarm01.R',(0,1,0),-18); head(h,4,-6); eyes(h,-3,2); h.face(eyebrows_left_down=.45,eyebrows_right_down=.45,mouth_compression=.35,eye_left_slit=.25,eye_right_slit=.25)
    wall(1.1); floor(); area((-1.3,-1.4,1.25),(0,0,1.25),42,AMB,.35); area((1.8,.6,2.2),(0,0,1.3),45,MOON,.9); area((.6,-2.6,1.3),(0,0,1.2),12,(.8,.85,1),1.5); shot((.05,-1.95,1.34),(.03,0,1.17),46,'rosa',3.5)
if W=='c':
    d=Dog(); d.turn('jaw',(1,0,0),10); d.turn('head',(0,1,0),8); d.turn('head',(0,0,1),-14); d.turn('neck',(0,0,1),-10); d.turn('tail1',(0,1,0),14)
    wall(1.1); floor(); area((1.2,-1.5,1.3),(0,0,.4),24,AMB,.4); area((-1.5,.9,1.5),(0,0,.4),40,MOON,.9); area((-.6,-2.2,.7),(0,0,.4),9,(.9,.9,1),1.2); shot((.62,-1.72,.60),(.03,-.20,.42),40,'canela',3.5)
if W in('s','sf'):
    h=make_silbon()
    for s in 'LR': arm_down(h,s,40)
    arm_fwd(h,'R',38); elbow(h,'R',30); curl(h,'R',16,10); elbow(h,'L',14); curl(h,'L',14); spine(h,16,4); head(h,12 if W=='s' else -24,0,8); h.turn('upperleg01.L',(1,0,0),-10); knee(h,'L',16); h.face(mouth_pursing=1.2,mouth_open=.25,mouth_protusion=.5)
    bg.inputs[1].default_value=.5
    g=proc('ground','16241C','22382A',6,1,.3); box((0,20,-.05),(80,60,.1),g); G=[]
    for i in range(16000): y=-2.2+R.random()**1.7*22; x=R.uniform(-1,1)*(1.5+(y+2.8)*.7); l=R.uniform(.35,.95); a=R.uniform(0,6.28); G.append([(x,y,0),(x+.05*math.cos(a),y+.05*math.sin(a),l*.6),(x+.2*math.cos(a)*l,y+.2*math.sin(a)*l,l)])
    gm=proc('grassm','2E5A3C','5C8A52',3,.8,.1); furmesh('grass',G,.007,gm)
    if W=='s':
        mn=bpy.data.materials.new('moon'); mn.use_nodes=True; p=mn.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=hexl('FFE9BE'); p.inputs['Emission Strength'].default_value=2.2; b=bmesh.new(); bmesh.ops.create_circle(b,cap_ends=True,radius=13,segments=96,matrix=Matrix.Translation((-4.5,70,25))@Euler((math.pi/2,0,0)).to_matrix().to_4x4()); me=bpy.data.meshes.new('mo'); b.to_mesh(me); b.free(); newobj('moon',me,mn)
        b=bmesh.new(); bmesh.ops.create_cube(b,size=1,matrix=Matrix.Translation((0,24,4))@Matrix.Diagonal((90,62,12,1))); me=bpy.data.meshes.new('fog'); b.to_mesh(me); b.free(); v=bpy.data.materials.new('fog'); v.use_nodes=True; nt=v.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); vs=nt.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Density'].default_value=.016; vs.inputs['Color'].default_value=(.6,.75,1,1); nt.links.new(vs.outputs[0],o.inputs['Volume']); f=newobj('fog',me,v); f.location=(0,0,0)
        area((-7,5,7),(0,0,2.4),1500,MOON,1.5); area((5,3,5),(0,0,2.4),500,MOON,1); area((2.6,-3.6,1.2),(0,0,2.3),230,AMB,.5); area((-2,-4,3),(0,0,2),60,(.6,.75,1),2); shot((.5,-4.9,.95),(.0,0,2.0),38,'silbon')
    else:
        bpy.context.view_layer.update(); hp=h.rig.matrix_world@h.b('head').head; area((hp.x+.25,hp.y-1.0,hp.z-.75),hp+Vector((0,0,.1)),11,(1,.9,.75),.15); area((-1.5,1,hp.z+.6),hp,60,MOON,.8); shot((hp.x+.04,hp.y-.92,hp.z-.10),hp+Vector((0,0,.10)),40,'face')
