import bpy,math,random,sys
from mathutils import Vector,Matrix,Euler
sin,cos,pi=math.sin,math.cos,math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
SC=bpy.context.scene; COL=SC.collection
def hexc(h,a=1): f=lambda v:(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4); return (*[f(int(h[i:i+2],16)/255) for i in(0,2,4)],a)
MATS={}
def mat(h,rough=.42,coat=.0,emit=0,metal=0,alpha=1,trans=0,key=None):
    k=(h,rough,coat,emit,metal,alpha,trans)
    if k in MATS: return MATS[k]
    m=bpy.data.materials.new(h); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; I=p.inputs
    I['Base Color'].default_value=hexc(h); I['Roughness'].default_value=rough; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.25; I['Metallic'].default_value=metal; I['Alpha'].default_value=alpha; I['Transmission Weight'].default_value=trans
    if emit: I['Emission Color'].default_value=hexc(h); I['Emission Strength'].default_value=emit
    MATS[k]=m; return m
def nmat(name,build,rough=.45,coat=.2):      # material with a colour built from object coordinates
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=rough; p.inputs['Coat Weight'].default_value=coat
    tc=t.nodes.new('ShaderNodeTexCoord'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Object'],sx.inputs[0])
    def M(op,a,b=0,c=None):
        n=t.nodes.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,b) if c is None else (a,b,c)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: t.links.new(v,n.inputs[i])
        return n.outputs[0]
    def mixc(f,a,b):
        n=t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; 
        if isinstance(f,(int,float)): n.inputs[0].default_value=f
        else: t.links.new(f,n.inputs[0])
        for i,v in((6,a),(7,b)):
            if isinstance(v,str): n.inputs[i].default_value=hexc(v)
            else: t.links.new(v,n.inputs[i])
        return n.outputs[2]
    t.links.new(build(M,mixc,sx.outputs[0],sx.outputs[1],sx.outputs[2]),p.inputs['Base Color']); return m
def obj(name,me,m=None,par=None,loc=(0,0,0),rot=(0,0,0),sc=(1,1,1)):
    o=bpy.data.objects.new(name,me); COL.objects.link(o)
    if m and me: me.materials.append(m)
    o.parent=par; o.location=loc; o.rotation_euler=rot; o.scale=sc; return o
def empty(par=None,loc=(0,0,0),rot=(0,0,0)): return obj('e',None,None,par,loc,rot)
import bmesh
def smooth(me): me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return me
def bm_me(f): b=bmesh.new(); f(b); me=bpy.data.meshes.new('m'); b.to_mesh(me); b.free(); return smooth(me)
def sph(par,loc,r,m,rot=(0,0,0),seg=40): return obj('s',bm_me(lambda b:bmesh.ops.create_uvsphere(b,u_segments=seg,v_segments=seg//2+4,radius=1)),m,par,loc,rot,(r,r,r) if isinstance(r,(int,float)) else r)
def box(par,loc,size,m,bev=.03,rot=(0,0,0),seg=4):
    def f(b): bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=size,verts=b.verts)
    me=bm_me(f); o=obj('b',me,m,par,loc,rot)
    if bev: d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=seg; d.limit_method='NONE'; d.harden_normals=False; n=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def cyl(par,loc,r,h,m,rot=(0,0,0),bev=.02,r2=None,seg=40):
    me=bm_me(lambda b:bmesh.ops.create_cone(b,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)); o=obj('c',me,m,par,loc,rot)
    if bev: d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=3; d.limit_method='ANGLE'; o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def lathe(par,loc,prof,m,rot=(0,0,0),sc=(1,1,1),seg=48,sub=1):
    def f(b):
        R=[[b.verts.new((r*cos(2*pi*i/seg),r*sin(2*pi*i/seg),z)) for i in range(seg)] for r,z in prof]
        for a,c in zip(R,R[1:]): [b.faces.new((a[i],a[(i+1)%seg],c[(i+1)%seg],c[i])) for i in range(seg)]
        b.faces.new(R[0][::-1]); b.faces.new(R[-1])
    o=obj('l',bm_me(f),m,par,loc,rot,sc)
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    return o
def tube(par,pts,r,m,caps=True,n=None):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; cu.use_fill_caps=True; cu.resolution_u=10; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1); o=obj('t',cu,m,par); settube(o,pts); return o
def settube(o,pts,radii=None):
    bp=o.data.splines[0].bezier_points
    for i,(b,p) in enumerate(zip(bp,pts)): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'; b.radius=radii[i] if radii else 1
def blend(objs,vox,m,par):     # melt many shapes into one clay-like shape
    dg=bpy.context.evaluated_depsgraph_get(); b=bmesh.new()
    for o in objs:
        me=o.data.copy(); me.transform(o.matrix_basis); b.from_mesh(me)
    me=bpy.data.meshes.new('bl'); b.to_mesh(me); b.free(); [bpy.data.objects.remove(o) for o in objs]
    o=obj('bl',me,None,par); d=o.modifiers.new('r','REMESH'); d.mode='VOXEL'; d.voxel_size=vox; d.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=5
    bpy.context.view_layer.update(); me2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me2; smooth(me2); me2.materials.clear(); me2.materials.append(m); return o
# ---------- eyes
def eyemat(iris,white='FFFFFF'):
    def b(M,mx,x,y,z):
        d=M('SQRT',M('ADD',M('MULTIPLY',x,x),M('MULTIPLY',z,z))); fr=M('LESS_THAN',y,0)
        ir=mx(M('MULTIPLY_ADD',z,-.9,.45),iris,'1A0F14'); c=mx(M('MULTIPLY',M('LESS_THAN',d,.62),fr),white,'1B1020'); c=mx(M('MULTIPLY',M('LESS_THAN',d,.57),fr),c,ir); return mx(M('MULTIPLY',M('LESS_THAN',d,.36),fr),c,'08050A')
    return nmat('eye',b,.12,1)
class Face:   # two big eyes, lids, brows; front is -Y
    def __init__(s,par,ex,ey,ez,r,iris,skin,brow,bw=.17,bt=.035,yaw=.22):
        s.gl=[]; s.op=1; s.r=r; s.eyes=[];s.lids=[];s.brows=[]; wm=eyemat(iris); gl=mat('FFFFFF',.1,0,2.2)
        for m in(-1,1):
            e=empty(par,(m*ex,ey,ez),(0,0,m*yaw)); b=sph(e,(0,0,0),r,wm); s.eyes.append(b)
            s.gl.append(sph(e,(-.30*r,-.90*r,.36*r),(.17*r,.06*r,.20*r),gl)); s.gl.append(sph(e,(.26*r,-.95*r,-.22*r),(.08*r,.04*r,.09*r),gl))
            def half(b_): bmesh.ops.create_uvsphere(b_,u_segments=36,v_segments=24,radius=1.075*r); bmesh.ops.delete(b_,geom=[v for v in b_.verts if v.co.z<-.001],context='VERTS')
            up=obj('lid',bm_me(half),skin,e); lo=obj('lid',bm_me(half),skin,e); s.lids.append((up,lo))
            be=empty(par,(m*ex*1.02,ey-r*.86,ez+r*1.12),(0,0,m*yaw*.8)); w=bw; tube(be,[(-w*.55*m,.03,-.02),(0,-.02,.025),(w*.55*m,.04,-.015)],bt,brow); [sph(be,p,bt,brow,seg=16) for p in((-w*.55*m,.03,-.02),(w*.55*m,.04,-.015))]; s.brows.append(be)
        s.bz=ez+r*1.12; s.bx=ex*1.02
    def set(s,look=(0,0),op=1,brow=0,up=0,low=0):      # look x,z  op 0..1  brow <0 angry, >0 worried
        s.op=op
        for g in s.gl: g.hide_render=op<.45
        for e in s.eyes: e.rotation_euler=(-look[1]*.55,0,look[0]*.6)
        for u,l in s.lids:
            u.rotation_euler=(math.radians(35-110*op),0,0); l.rotation_euler=(pi+math.radians(75-40*max(low,1-op)),0,0)
        for m,b in zip((-1,1),s.brows): b.rotation_euler=(0,brow*.42*m,b.rotation_euler[2]); b.location.z=s.bz+up*s.r*.45-(max(0,-brow)*s.r*.22)
class Mouth:
    def __init__(s,par,loc,w,ang=0):
        s.e=empty(par,loc,(ang,0,0)); s.w=w; s.o=sph(s.e,(0,0,0),(w,.05,w),mat('4A0E1C',.35,.3)); s.t=sph(s.e,(0,-.012,-w*.5),(w*.62,.05,w*.36),mat('F0667E',.4,.3)); s.te=box(s.e,(0,-.03,w*.55),(w*1.1,.035,w*.34),mat('FFFFFF',.2,.6),.02); s.l=tube(s.e,[(-w*.8,-.03,0),(0,-.05,-w*.2),(w*.8,-.03,0)],.014,mat('5A1A22',.5,0))
    def set(s,o,smile=0,wide=1):
        w=s.w; op=o>.06; s.o.hide_render=s.t.hide_render=not op; s.te.hide_render=o<.3; s.l.hide_render=op
        s.o.scale=(w*wide*(1-.12*o),.05,max(.02,w*(.18+.82*o))); s.t.location=(0,-.014,-w*(.05+.52*o)); s.t.scale=(w*.6*wide,.05,w*(.06+.32*o)); s.te.location=(0,-.022,w*(.10+.62*o)); s.te.scale=(wide,1,.6+.4*o)
        settube(s.l,[(-w*.8,-.02,smile*w*.35),(0,-.05,-smile*w*.25),(w*.8,-.02,smile*w*.35)])
def hand(par,m,side,s=1):
    e=empty(par); sph(e,(0,0,0),(.062*s,.05*s,.07*s),m)
    for i in range(4): tube(e,[((i-1.5)*.03*s,-.005,-.03*s),((i-1.5)*.04*s,-.02*s,-.115*s+abs(i-1.5)*.012*s)],.021*s,m); 
    [sph(e,((i-1.5)*.04*s,-.02*s,-.118*s+abs(i-1.5)*.012*s),.0215*s,m) for i in range(4)]
    tube(e,[(side*-.045*s,-.01,0),(side*-.09*s,-.03*s,-.045*s)],.022*s,m); sph(e,(side*-.09*s,-.03*s,-.045*s),.0225*s,m); return e
class Human:
    def __init__(s,skin,hairm,cloth,iris,mum=False,k=1):
        s.root=empty(); s.k=k; s.root.scale=(k,k,k); sk=mat(skin,.45,.18); s.sk=sk; s.body=empty(s.root); s.head=empty(s.body,(0,0,1.02))
        lathe(s.body,(0,0,.62),[(.10,-.30),(.20,-.27),(.225,-.10),(.20,.10),(.13,.22),(.07,.27)] if not mum else [(.20,-.52),(.27,-.48),(.23,-.15),(.19,.08),(.13,.20),(.07,.26)],cloth,sc=(1,.86,1))
        s.h=sph(s.head,(0,0,.08),(.43,.40,.385),sk,seg=56); [sph(s.head,(m*.43,.03,.0),(.05,.075,.095),sk) for m in(-1,1)]
        sph(s.head,(0,-.415,.015),(.05,.055,.045),mat(skin,.35,.35)); bl=mat('F0705E',.6,0,0,0,.35); 
        s.face=Face(s.head,.168,-.285,.115,.148,iris,sk,mat(hairm,.55,.1),.20,.027); s.mouth=Mouth(s.head,(0,-.355,-.145),.082,-.28)
        s.arms=[tube(s.body,[(m*.17,0,.80),(m*.30,-.05,.66),(m*.33,-.10,.5)],.066,cloth) for m in(-1,1)]; s.hands=[hand(s.body,sk,m,1.15) for m in(-1,1)]; s.cuffs=[sph(s.body,(0,0,0),(.078,.078,.05),mat('FFF3DC',.6,0)) for m in(-1,1)]
        if not mum: s.legs=[tube(s.root,[(m*.10,0,.36),(m*.105,-.01,.2),(m*.11,0,.09)],.082,cloth) for m in(-1,1)]
        s.feet=[sph(s.root,(m*.115,-.06,.055),(.095,.16,.07),mat('FF8FB0' if mum else 'F5F0E6',.7,0)) for m in(-1,1)]
        s.arm(0); s.arm(1); s.face.set(); s.mouth.set(0)
    def arm(s,i,h=None,rot=(0,0,0),elb=None):
        m=(-1,1)[i]; h=Vector(h or (m*.31,-.08,.42)); a=Vector((m*.17,0,.80)); e=Vector(elb) if elb else (a+h)/2+Vector((m*.09,.05,-.07)); settube(s.arms[i],[a,e,h]); s.hands[i].location=h+(h-e).normalized()*.05; d=(h-e).normalized(); q=Vector((0,0,-1)).rotation_difference(d); s.hands[i].rotation_mode='QUATERNION'; s.hands[i].rotation_quaternion=q@Euler(rot).to_quaternion(); s.cuffs[i].location=h; s.cuffs[i].rotation_mode='QUATERNION'; s.cuffs[i].rotation_quaternion=q
def stripes(a,b_,f=26,ax='z'): return nmat('st',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',{'z':z,'x':x}[ax],f)),.15),a,b_),.65,0)
def ginger(H):
    R=random.Random(4); P=[]
    for i in range(46):      # swept, pointy clay tufts over the skull
        th=R.uniform(-.15,1.25); ph=R.uniform(0,2*pi); d=Vector((cos(ph)*sin(th*1.25+.1),sin(ph)*sin(th*1.25+.1),cos(th*1.25+.1)))
        if d.y<-.55 and d.z<.62: continue
        if d.z<-.05 and d.y<.2: continue
        o=sph(None,(d.x*.41,d.y*.385+.01,.10+d.z*.375),(.10,.10,.17),None,seg=16); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference((d+Vector((.35,-.10,.25))).normalized()); P.append(o)
    for x,z,l,a in((-.20,.44,.17,-.9),(-.06,.48,.21,-.4),(.09,.48,.19,.3),(.22,.43,.15,.8),(.02,.54,.23,.1)): o=sph(None,(x,-.25,z),(.075,.085,l),None,(-.75,a,0),16); P.append(o)
    P.append(sph(None,(0,.05,.14),(.425,.39,.36),None,seg=32)); 
    P[-1].location=(0,.075,.135)
    return blend(P,.017,mat('E8622A',.5,.2),H.head)
def make_boy():
    H=Human('F2B48C','8A3514',stripes('3FBF9A','F6F0DA',34),'3E9A5E'); ginger(H); fr=mat('C8743E',.6,0)
    [sph(H.head,(m*(.27+.035*i),-.325+.03*i,-.03-.028*(i%2)),(.011,.008,.011),fr,seg=12) for m in(-1,1) for i in range(3)]
    sph(H.body,(0,-.175,.74),.018,mat('FFFFFF')); sph(H.body,(0,-.198,.62),.018,mat('FFFFFF')); return H
def make_mum():
    H=Human('F2B48C','6A2A14',mat('A77BE0',.8,0),'3E8AC8',True,1.42); hm=mat('B8461E',.5,.2); P=[sph(None,(0,.085,.14),(.45,.40,.385),None,seg=32)]
    for x in(-.30,-.1,.1,.30): P.append(sph(None,(x,-.20,.42-abs(x)*.35),(.13,.12,.09),None,seg=16))
    P+= [sph(None,(m*.41,.08,-.10),(.10,.16,.20),None,seg=16) for m in(-1,1)]; blend(P,.018,hm,H.head); cu=mat('FF7FB6',.5,.2)
    for x,y,z,r in((-.17,-.20,.53,.0),(.17,-.20,.53,.0),(0,-.12,.60,0),(-.36,-.05,.42,.7),(.36,-.05,.42,-.7),(0,.16,.60,0)): 
        cyl(H.head,(x,y,z),.085,.20,cu,(0,pi/2+r,0),.02); [cyl(H.head,(x+m*.095*cos(r),y,z-m*.095*sin(r)*-1*-1),.06,.02,mat('D94F8E'),(0,pi/2+r,0),.005) for m in(-1,1)]
    tube(H.body,[(-.12,-.13,.86),(0,-.215,.66),(.02,-.225,.45)],.03,mat('F4E6FF',.8,0)); tube(H.body,[(.12,-.13,.86),(0,-.215,.66)],.03,mat('F4E6FF',.8,0)); return H
class Penguin:
    def __init__(s):
        s.root=empty(); s.body=empty(s.root)
        def bc(M,mx,x,y,z):
            f=M('LESS_THAN',y,-.05); face=0
            e1=[M('LESS_THAN',M('ADD',M('POWER',M('DIVIDE',M('SUBTRACT',x,m*.075),.105),2),M('POWER',M('DIVIDE',M('SUBTRACT',z,.565),.12),2)),1) for m in(-1,1)]; be=M('LESS_THAN',M('ADD',M('POWER',M('DIVIDE',x,.175),2),M('POWER',M('DIVIDE',M('SUBTRACT',z,.24),.26),2)),1)
            return mx(M('MULTIPLY',f,M('MAXIMUM',M('MAXIMUM',e1[0],e1[1]),be)),'27305E','FFF6E8')
        lathe(s.body,(0,0,0),[(.10,.02),(.20,.05),(.245,.18),(.235,.32),(.205,.43),(.205,.54),(.185,.65),(.12,.73),(.04,.76)],nmat('pg',bc,.5,.2),sc=(1,.92,1)); s.head=empty(s.body,(0,0,.56))
        s.face=Face(s.head,.085,-.135,.03,.082,'E0932A',mat('27305E',.5,.2),mat('E9E6F2',.7,0),.12,.022,.2)
        bk=mat('FF9A2A',.35,.4); s.b1=empty(s.head,(0,-.175,-.055)); s.b2=empty(s.head,(0,-.175,-.065))
        lathe(s.b1,(0,-.045,0),[(.062,-.045),(.056,-.01),(.03,.04),(.006,.07)],bk,(pi/2,0,0),(1,.55,1)); lathe(s.b2,(0,-.03,-.012),[(.05,-.03),(.042,0),(.02,.035),(.005,.05)],mat('E87A1A',.35,.4),(pi/2,0,0),(1,.4,1))
        for m in(-1,1): o=sph(s.head,(m*.058,-.205,-.115),(.062,.03,.028),mat('E9E6F2',.7,0),(0,m*.35,0))   # moustache
        hv=mat('FF7A1F',.6,0); 
        def vest(b):
            pr=[(.262,.13),(.268,.20),(.256,.30),(.232,.395)]; n=40; R=[[b.verts.new((r*cos(a),r*.93*sin(a),z)) for a in [(-pi/2+.36)+(2*pi-.72)*i/n for i in range(n+1)]] for r,z in pr]
            for p,q in zip(R,R[1:]): [b.faces.new((p[i],p[i+1],q[i+1],q[i])) for i in range(n)]
        ve=obj('v',bm_me(vest),nmat('hv',lambda M,mx,x,y,z:mx(M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',z,.225)),.026),'FF6A1A','F4FF7A'),.6,0),s.body); d=ve.modifiers.new('s','SOLIDIFY'); d.thickness=.022; d.offset=1; q=ve.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=1
        s.hat=empty(s.head,(0,.02,.150),(.12,0,0)); ym=mat('FFA800',.42,0)
        def dome(b): bmesh.ops.create_uvsphere(b,u_segments=40,v_segments=24,radius=.195); bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.z<-.001],context='VERTS')
        h=obj('hat',bm_me(dome),ym,s.hat,sc=(1,1,.86)); cyl(s.hat,(0,-.015,.0),.235,.022,ym,bev=.01); tube(s.hat,[(0,-.19,.02),(0,-.12,.15),(0,.0,.178),(0,.12,.14),(0,.19,.02)],.02,ym); cyl(s.hat,(0,-.205,.065),.04,.05,mat('8A8FA8',.3,.5),(pi/2-.2,0,0),.01); s.lamp=sph(s.hat,(0,-.232,.07),(.031,.014,.031),mat('FFF6C0',.2,0,4))
        s.fl=[]; 
        for m in(-1,1): e=empty(s.body,(m*.20,0,.43)); sph(e,(m*.02,0,-.15),(.036,.075,.17),mat('27305E',.5,.2)); s.fl.append(e)
        s.feet=[sph(s.root,(m*.10,-.10,.022),(.075,.115,.028),bk) for m in(-1,1)]; s.flip(0,.3); s.flip(1,.3); s.face.set(); s.beak(0)
    def flip(s,i,a,f=0,tw=0): m=(-1,1)[i]; s.fl[i].rotation_euler=(-f,-m*a,tw)
    def beak(s,o): s.b1.rotation_euler=(-.28*o,0,0); s.b2.rotation_euler=(.55*o,0,0)
# ---------- lights
def light(kind,loc,e,col,size=1,rot=None,to=None,spread=None):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=hexc(col)[:3]; o=obj('L',l,None,None,loc)
    if kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    if to: o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
wd=bpy.data.worlds.new('w'); SC.world=wd; wd.use_nodes=True; BGN=wd.node_tree.nodes['Background']; BGN.inputs[0].default_value=hexc('2A2F7A'); BGN.inputs[1].default_value=.35
cam=bpy.data.cameras.new('c'); CAM=obj('C',cam); SC.camera=CAM; cam.dof.use_dof=True; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; TGT=empty(); 
def shot(p,t,fov=38,f=None,ap=5.6,roll=0):
    p,t=Vector(p),Vector(t); CAM.location=p; q=(t-p).to_track_quat('-Z','Y'); CAM.rotation_mode='QUATERNION'; CAM.rotation_quaternion=q@Euler((0,0,roll)).to_quaternion(); cam.lens=18/math.tan(math.radians(fov)/2); cam.dof.focus_distance=f or (t-p).length; cam.dof.aperture_fstop=ap
def setup(engine='CYCLES',w=540,h=960,spp=16):
    r=SC.render; r.engine=engine; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.image_settings.file_format='PNG'; r.image_settings.compression=15; SC.view_settings.view_transform='AgX'; SC.view_settings.look='AgX - Medium High Contrast'; SC.view_settings.exposure=.9; r.use_persistent_data=True
    if engine=='CYCLES':
        c=SC.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.06; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=1; c.transmission_bounces=1; c.transparent_max_bounces=4; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4; c.device='CPU'
def render(p): SC.render.filepath=p; bpy.ops.render.render(write_still=True)
