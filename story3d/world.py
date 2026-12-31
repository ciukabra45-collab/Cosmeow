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
# ---------- kitchen
K_=empty(); wall=nmat('wall',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('ADD',M('COSINE',M('MULTIPLY',M('ADD',x,y),15)),M('COSINE',M('MULTIPLY',z,15))),1.80),'1F4E78','F2B63C'),.8,0)
wood=nmat('fl',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('ADD',M('MODULO',M('ADD',M('FLOOR',M('MULTIPLY',x,2.2)),100),2),M('MULTIPLY',M('MODULO',M('ADD',M('FLOOR',M('MULTIPLY',y,2.2)),100),2),-1)),-.5),'E9D9C0','8A4E8E'),.35,.3)
def tile(M,mx,x,y,z): a=M('MODULO',M('ADD',M('FLOOR',M('MULTIPLY',x,2)),M('FLOOR',M('MULTIPLY',y,2))),2); return mx(M('GREATER_THAN',M('ABSOLUTE',a),.5),'6A3E8A','E6C6B8')
wood=nmat('fl',tile,.3,.4)
o=box(K_,(0,-2,-.05),(9,7,.1),wood,0); box(K_,(0,1.05,2),(9,.1,4.2),wall,0); box(K_,(0,-5.0,2),(9,.1,4.2),wall,0); box(K_,(-3.4,-2,2),(.1,7,4.2),wall,0); box(K_,(3.4,-2,2),(.1,7,4.2),wall,0); box(K_,(0,-2,4.1),(9,7,.1),mat('16264E',.9,0),0)
cab=mat('2F8F8A',.4,.3); top=mat('F4D9B0',.3,.4); kn=mat('FFC61A',.25,.5,0,.3)
for sx,n in((-1,2),(1,2)):
    for i in range(n):
        x=sx*(1.32+i*1.1); box(K_,(x,.55,.5),(1.04,.85,.98),cab,.04); box(K_,(x,.11,.55),(.86,.05,.72),mat('3FA8A0',.4,.3),.03); sph(K_,(x-sx*.3,.07,.72),.04,kn); box(K_,(x,.65,2.75),(1.04,.6,1.0),cab,.04); box(K_,(x,.33,2.75),(.86,.05,.82),mat('3FA8A0',.4,.3),.03); sph(K_,(x-sx*.3,.29,2.5),.04,kn)
    box(K_,(sx*1.88,.5,1.04),(2.3,1.0,.08),top,.03)
# things on the counter
cyl(K_,(1.35,.45,1.22),.16,.3,mat('E8465A',.3,.5)); sph(K_,(1.35,.45,1.40),(.15,.15,.05),mat('E8465A',.3,.5)); [cyl(K_,(1.8+i*.13,.55,1.3+.05*i),.05,.4+.1*i,mat(q,.5,.1),bev=.01) for i,q in enumerate(('F2B63C','6FC8E0','FF8FB0'))]
sph(K_,(-1.4,.5,1.26),(.2,.2,.17),mat('F2EFE6',.3,.5)); tube(K_,[(-1.6,.45,1.24),(-1.72,.42,1.32),(-1.76,.41,1.40)],.035,mat('F2EFE6',.3,.5))
# far wall behind the boy: window with moon, table, plant
wn=empty(K_,(-.75,-4.9,2.25)); box(wn,(0,0,0),(2.0,.06,1.7),mat('0F1E5A',.9,0,.55),0); sph(wn,(.45,.05,.35),(.26,.03,.26),mat('FFF3C4',.9,0,5)); R=random.Random(3); [sph(wn,(R.uniform(-.9,.9),.05,R.uniform(-.3,.8)),(.013,.01,.013),mat('FFFFFF',.9,0,6),seg=10) for _ in range(26)]
for i in range(9): h=.25+R.random()*.45; box(wn,(-.88+i*.22,.05,-.85+h/2),(.2,.02,h),mat('0A1238',.9,0),0); [box(wn,(-.92+i*.22+.08*j,.065,-.8+.1*q),(.03,.01,.045),mat('FFC85A',.9,0,3),0) for j in(0,1) for q in range(int(h/.12)) if R.random()<.5]
for x in(-1,0,1): box(wn,(x,.1,0),(.09,.1,1.8),mat('F4D9B0',.5,.1),.02)
for z in(-.87,.0,.87): box(wn,(0,.1,z),(2.1,.1,.09),mat('F4D9B0',.5,.1),.02)
[tube(wn,[(s*1.1+.05*j*s,.2,1.0),(s*1.0+.09*j*s,.24,0),(s*1.12+.1*j*s,.2,-1.0)],.09,mat('E8465A',.8,0)) for s in(-1,1) for j in(0,1.6)]
tb=empty(K_,(2.5,-4.0,0)); cyl(tb,(0,0,.86),.75,.07,mat('C9774A',.35,.4)); cyl(tb,(0,0,.43),.07,.8,mat('8A4A34',.5,.2)); cyl(tb,(0,0,.03),.35,.05,mat('8A4A34',.5,.2)); cyl(tb,(.1,.1,1.0),.11,.2,mat('6FC8E0',.3,.5)); [tube(tb,[(.1,.1,1.05),(.1+.12*cos(a),.1+.12*sin(a),1.35),(.1+.3*cos(a),.1+.3*sin(a),1.42)],.035,mat('3FA85A',.6,0)) for a in(0,1.2,2.4,3.6,4.8)]
box(K_,(1.6,-4.9,2.5),(.8,.06,1.0),mat('F2B63C',.5,.1),.03); box(K_,(1.6,-4.86,2.5),(.66,.06,.86),mat('F6EBD6',.7,0),.01); [sph(K_,(1.6+x,-4.82,2.5+z),(r,.02,r),mat(q,.6,0)) for x,z,r,q in((-.1,-.05,.2,'E8465A'),(.12,.0,.18,'E8465A'),(0,.2,.05,'3FA85A'))]
# ---------- fridge
FR=empty(); red=mat('E2503F',.22,.8); wh=mat('EAF3FA',.35,.3); z0=.12
FW,FD=1.50,.85; H1=1.72; H2=.82
box(FR,(0,FD-.02,z0+(H1+H2)/2+.05),(FW,.1,H1+H2+.2),red,.05)
for m in(-1,1): box(FR,(m*(FW/2-.05),FD/2,z0+(H1+H2)/2+.05),(.10,FD,H1+H2+.2),red,.045); box(FR,(m*(FW/2-.115),FD/2,z0+H1/2),(.04,FD-.06,H1),wh,.01)
box(FR,(0,FD/2,z0-.02),(FW,FD,.12),red,.05); box(FR,(0,FD/2,z0+H1+.03),(FW-.02,FD-.01,.10),red,.03); box(FR,(0,FD/2,z0+H1-.03),(FW-.2,FD-.08,.03),wh,.01); box(FR,(0,FD/2,z0+H1+H2+.12),(FW,FD,.14),red,.06); box(FR,(0,FD-.1,z0+H1/2),(FW-.2,.04,H1),wh,.01); box(FR,(0,FD/2,z0+.055),(FW-.2,FD-.08,.03),wh,.01)
[cyl(FR,(m*.6,.12,.05),.06,.1,mat('2A2438')) for m in(-1,1)]
SH=[z0+.55,z0+1.42]; gl=mat('BFE6F4',.08,.5,0,0,.45)
box(FR,(0,FD/2+.03,SH[0]),(FW-.22,FD-.16,.025),gl,.008); box(FR,(0,.09,SH[0]),(FW-.22,.03,.045),mat('FFFFFF',.3,.5),.01)
strip=box(FR,(0,.30,z0+H1-.055),(.7,.16,.03),None,.01); LM=bpy.data.materials.new('lamp'); LM.use_nodes=True; LP=LM.node_tree.nodes['Principled BSDF']; LP.inputs['Emission Color'].default_value=hexc('FFF2D0'); strip.data.materials.append(LM)
frz=empty(FR,(0,0,z0+H1+.08)); box(frz,(0,-.06,H2/2-.02),(FW-.02,.14,H2-.03),red,.06); tube(frz,[(.52,-.13,.12),(.52,-.22,.16),(.52,-.22,.42),(.52,-.13,.46)],.028,mat('D8DCE8',.15,.5,0,.8)); 
[box(frz,(x,-.14,z),(w,.02,h),mat(q,.6,0),.008,(0,r,0)) for x,z,w,h,q,r in((-.35,.45,.2,.24,'FFF2B0',.1),(-.08,.32,.17,.17,'BFE6F4',-.12))]; [sph(frz,(x,-.155,z),(.022,.014,.022),mat(q,.3,.5)) for x,z,q in((-.34,.55,'3FA8F0'),(-.09,.39,'FFC61A'))]
DO=empty(FR,(-FW/2+.02,-.0,0)); dz=z0+H1/2+.02; box(DO,(FW/2-.02,-.06,dz),(FW-.02,.14,H1-.0),red,.06); box(DO,(FW/2-.02,.02,dz),(FW-.22,.05,H1-.18),wh,.02); tube(DO,[(FW-.22,-.13,1.05),(FW-.22,-.22,1.10),(FW-.22,-.22,1.52),(FW-.22,-.13,1.57)],.03,mat('D8DCE8',.15,.5,0,.8))
for z in(.42,.98): box(DO,(FW/2-.02,.13,z),(FW-.30,.18,.05),wh,.015); box(DO,(FW/2-.02,.215,z+.07),(FW-.30,.02,.13),gl,.008)
def bottle(par,x,y,z,h,r,q,cap): lathe(par,(x,y,z),[(r,0),(r,h*.55),(r*.9,h*.66),(r*.38,h*.8),(r*.36,h*.95)],mat(q,.2,.6)); cyl(par,(x,y,z+h),r*.46,h*.12,mat(cap,.3,.4),bev=.01)
bottle(DO,.3,.13,.445,.42,.065,'D9342E','FFFFFF'); bottle(DO,.5,.13,.445,.40,.065,'FFC61A','E8622A'); bottle(DO,.78,.13,.445,.46,.07,'3E8A4E','FFC61A'); bottle(DO,.4,.13,1.005,.36,.06,'8A4AC8','FFFFFF'); [sph(DO,(.66+.12*i,.13,1.07),(.045,.045,.06),mat('F8E4CC',.5,.1)) for i in range(4)]
# food
def milk(x,y,z): box(FR,(x,y,z+.17),(.2,.2,.34),mat('FFFFFF',.35,.3),.015,(0,0,.15)); box(FR,(x,y-.0,z+.12),(.206,.206,.12),mat('3FA8F0',.35,.3),.012,(0,0,.15)); box(FR,(x,y,z+.40),(.2,.06,.13),mat('FFFFFF',.35,.3),.012,(0,0,.15)); cyl(FR,(x,y,z+.36),.13,.06,mat('FFFFFF',.35,.3),(0,0,pi/4),.01,.05,4)
s0=SH[0]+.013; fl=z0+.07
milk(-.50,.42,s0); lathe(FR,(-.47,.62,s0),[(.09,0),(.10,.05),(.10,.2),(.08,.25)],mat('7FB84A',.15,.7)); 
ch=bm_me(lambda b:[b.faces.new([v[i] for i in f]) for v in [[b.verts.new(p) for p in((-.16,-.1,0),(.16,-.1,0),(.16,.1,0),(-.16,.02,0),(-.16,-.1,.17),(.16,-.1,.17),(.16,.1,.17),(-.16,.02,.17))]] for f in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]); ch.polygons.foreach_set('use_smooth',[False]*6); obj('ch',ch,mat('FFC83A',.4,.2),FR,(.40,.66,s0)); [sph(FR,(.34+.1*i,.56,s0+.05+.05*(i%2)),(.028,.012,.028),mat('D99A1E',.5,0)) for i in range(3)]
wm_=nmat('wm',lambda M,mx,x,y,z:mx(M('GREATER_THAN',z,-.02),mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',x,16)),0),'2F8F4A','8FD06A'),'F0465A'),.3,.4)
def hs(b): bmesh.ops.create_uvsphere(b,u_segments=40,v_segments=24,radius=1); [setattr(v.co,'z',min(v.co.z,0)) for v in b.verts]
obj('wm',bm_me(hs),wm_,FR,(-.32,.42,fl+.24),(.5,0,0),(.27,.24,.24)); [sph(FR,(-.32+.09*cos(a)*q,.42+.10*sin(a)*q-.02,fl+.255+.05*sin(a)*q),(.011,.016,.008),mat('1A1014',.3,.4),seg=10) for q in(.8,1.7) for a in [k*pi/4+q for k in range(8)]]
[sph(FR,(x,y,fl+.085),(.088,.088,.082),mat(q,.3,.5)) for x,y,q in((.12,.35,'E8302E'),(.30,.32,'7FC83A'),(.22,.5,'E8302E'),(.45,.40,'FF9A2A'))]; cyl(FR,(.42,.60,fl+.12),.13,.24,mat('6FC8E0',.3,.5))
lathe(FR,(.0,.62,fl),[(.16,0),(.17,.02),(.17,.14),(.15,.16)],mat('F6D9E4',.5,.1)); [sph(FR,(.12*cos(a),.62+.12*sin(a),fl+.18),.035,mat('FFFFFF',.5,.1)) for a in range(6)]; sph(FR,(0,.62,fl+.19),.035,mat('E8302E',.2,.6))
LV=empty(FR,(.36,.22,SH[0]+.05)); box(FR,(.36,.22,SH[0]+.035),(.17,.13,.06),mat('3A4068',.35,.4),.015); [sph(FR,(.36+a,.22-.066,SH[0]+.035),.011,mat('FFC61A',.3,0),seg=10) for a in(-.06,.06)]; tube(LV,[(0,0,0),(0,0,.17),(0,0,.33)],.019,mat('D8DCE8',.15,.3,0,.7)); sph(LV,(0,0,.36),.056,mat('FF1E30',.15,.8))
def lever(u): LV.rotation_euler=(0,-.55+1.1*u,0)     # 1 = right (light on)
# ---------- lights
def light(kind,loc,e,col,size=1,rot=None,to=None,spread=None):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=hexc(col)[:3]; o=obj('L',l,None,None,loc)
    if kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    if to: o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
L_moon=light('AREA',(-.8,-4.5,2.9),70,'6A8CFF',1.6,to=(.2,.4,1.0)); L_fill=light('AREA',(2.6,-1.8,3.6),42,'8A5AFF',2.2,to=(0,-.3,1)); L_rim=light('AREA',(-2.8,-2.4,2.6),60,'FF7AB0',1.2,to=(0,-1.4,1.0)); L_fr=light('AREA',(0,.26,z0+H1-.09),26,'FFF0CC',.7,to=(0,.30,0)); L_out=light('AREA',(0,.18,1.1),38,'FFE9C0',.8,to=(0,-3,1.0)); L_key=light('AREA',(.7,-1.6,2.2),0,'FFE6C8',.7,to=(0,.3,.9)); L_kit=light('AREA',(0,-2,3.9),0,'FFD9A0',2.4,to=(0,-2,0))
wd=bpy.data.worlds.new('w'); SC.world=wd; wd.use_nodes=True; BGN=wd.node_tree.nodes['Background']; BGN.inputs[0].default_value=hexc('2A2F7A'); BGN.inputs[1].default_value=.35
def fridge_light(u): LP.inputs['Emission Strength'].default_value=.05+3*u; L_fr.data.energy=5*u+.01; L_out.data.energy=13*u*max(0,min(1,-DO.rotation_euler[2]/1.2))+.01
def door(a): DO.rotation_euler=(0,0,-a)
cam=bpy.data.cameras.new('c'); CAM=obj('C',cam); SC.camera=CAM; cam.dof.use_dof=True; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; TGT=empty(); 
def shot(p,t,fov=38,f=None,ap=5.6,roll=0):
    p,t=Vector(p),Vector(t); CAM.location=p; q=(t-p).to_track_quat('-Z','Y'); CAM.rotation_mode='QUATERNION'; CAM.rotation_quaternion=q@Euler((0,0,roll)).to_quaternion(); cam.lens=18/math.tan(math.radians(fov)/2); cam.dof.focus_distance=f or (t-p).length; cam.dof.aperture_fstop=ap
def setup(engine='CYCLES',w=540,h=960,spp=16):
    r=SC.render; r.engine=engine; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.image_settings.file_format='PNG'; r.image_settings.compression=15; SC.view_settings.view_transform='AgX'; SC.view_settings.look='AgX - Medium High Contrast'; SC.view_settings.exposure=.35; r.use_persistent_data=True
    if engine=='CYCLES':
        c=SC.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.06; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=1; c.transmission_bounces=1; c.transparent_max_bounces=4; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4; c.device='CPU'
def render(p): SC.render.filepath=p; bpy.ops.render.render(write_still=True)
