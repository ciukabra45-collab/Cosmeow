from base import *
import json,os
TL=json.load(open('s/tl.json')); L=TL['L']; D=TL['D']; T=[o['t'] for o in L]; E_=[o['t']+o['d'] for o in L]; FPS=30
R=random.Random(8); WX0,WX1,WZ0,WZ1=-.95,.95,.52,2.05      # window hole; the glass is at y=0
wal=nmat('w2',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',M('ADD',x,y),17)),.2),'3E4A7A','364070'),.85,0); trim=mat('E9D8B8',.5,0); ROOM=empty(); RW=[]
def rb(*a,**k): o=box(ROOM,*a,**k); return o
RW.append(rb((WX1+1.2,0,1.6),(2.4,.12,3.4),wal,0)); rb((WX0-1.2,0,1.6),(2.4,.12,3.4),wal,0); TB=[rb((0,0,WZ0/2-.05),(WX1-WX0,.12,WZ0+.1),wal,0),rb((0,0,(WZ1+3.3)/2),(WX1-WX0,.12,3.3-WZ1),wal,0)]
def boards(M,mx,x,y,z): return mx(M('GREATER_THAN',M('MODULO',M('ADD',M('MULTIPLY',x,3.2),50),1),.045),'2A1420',mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',M('FLOOR',M('MULTIPLY',x,3.2)),2.3)),0),'8A5440','7A4838'))
FLO=rb((0,-2.6,-.05),(6.6,5.3,.1),nmat('f2',boards,.45,0),0); rb((-3.2,-2.6,1.6),(.1,5.3,3.4),wal,0); SID=rb((3.2,-2.6,1.6),(.1,5.3,3.4),wal,0); BACK=rb((0,-5.2,1.6),(6.6,.1,3.4),wal,0); rb((0,-2.6,3.3),(6.6,5.3,.1),mat('20264E',.9,0),0)
FRM=[]
for x in(WX0,WX1): FRM.append(rb((x,-.02,(WZ0+WZ1)/2),(.10,.2,WZ1-WZ0+.1),trim,.02))
rb((0,-.02,WZ1),(WX1-WX0+.2,.2,.10),trim,.02); SILL=rb((0,-.08,WZ0),(WX1-WX0+.34,.34,.08),trim,.025); BAR=[rb((0,0,(WZ0+WZ1)/2+.36),(WX1-WX0,.05,.05),trim,.012)]
CUR=mat('7A2440',.85,0); CU_=[tube(ROOM,[(s*(1.08+.12*j),-.16-.03*(j%2),2.25),(s*(1.06+.13*j),-.17-.04*(j%2),1.3),(s*(1.12+.14*j),-.16-.03*(j%2),.25)],.085,CUR) for s in(-1,1) for j in range(4)]; tube(ROOM,[(-1.75,-.17,2.30),(.8,-.17,2.30)],.028,mat('C9A050',.3,0,0,.4))
rug=cyl(ROOM,(0,-1.3,.012),.95,.025,mat('B0506A',.9,0),bev=.01); cyl(ROOM,(0,-1.3,.02),.68,.025,mat('E8B878',.9,0),bev=.01)
# night stand and lamp (right side), bed (left, behind), teddy
NS=empty(ROOM,(1.35,-.62,0)); box(NS,(0,0,.33),(.55,.45,.66),mat('8A5440',.5,0),.03); box(NS,(0,-.235,.42),(.42,.03,.2),mat('A0664C',.5,0),.015); sph(NS,(0,-.265,.42),.024,mat('E8C060',.3,0))
def lamp(par,loc,ref=False):
    e=empty(par,loc); lathe(e,(0,0,0),[(.11,0),(.12,.02),(.05,.05),(.07,.13),(.06,.2),(.02,.24)],mat('3E8A8A',.3,.4)); m=bpy.data.materials.new('sh'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=hexc('F4D8A0'); p.inputs['Emission Color'].default_value=hexc('FFC070'); s=lathe(e,(0,0,.22),[(.17,0),(.165,.02),(.10,.24),(.09,.245)],m); return e,p
LA,LP_=lamp(ROOM,(1.35,-.62,.67)); CORD=tube(ROOM,[(1.27,-.70,.93),(1.27,-.70,.84),(1.27,-.70,.77)],.006,mat('E8C060',.3,0)); BEAD=sph(ROOM,(1.27,-.70,.76),.018,mat('E8C060',.3,.3))
BED=empty(ROOM,(-1.9,-2.9,0)); box(BED,(0,0,.3),(1.4,2.4,.35),mat('6A3A2E',.5,0),.05); box(BED,(0,0,.52),(1.3,2.3,.22),mat('E9E2D0',.8,0),.09); box(BED,(0,-.35,.62),(1.42,1.6,.16),mat('3E8A8A',.85,0),.08); box(BED,(0,.85,.70),(.9,.45,.16),mat('F2EEE4',.8,0),.08); box(BED,(0,1.22,.7),(1.45,.09,1.1),mat('6A3A2E',.5,0),.05)
td=empty(ROOM,(-1.28,-.55,0)); tm=mat('B07A4A',.9,0); sph(td,(0,0,.17),(.15,.13,.17),tm); sph(td,(0,-.02,.40),.13,tm); [sph(td,(m*.10,0,.51),.05,tm) for m in(-1,1)]; [sph(td,(m*.15,-.08,.2),(.05,.09,.05),tm) for m in(-1,1)]; [sph(td,(m*.09,-.15,.05),(.06,.09,.06),tm) for m in(-1,1)]; sph(td,(0,-.13,.37),(.05,.04,.04),mat('E0B888',.9,0)); [sph(td,(m*.045,-.135,.43),.014,mat('0A0808',.1,.5)) for m in(-1,1)]
box(ROOM,(2.0,-.08,1.9),(.6,.03,.8),mat('E2B050',.6,0),.01); sph(ROOM,(2.0,-.10,1.95),(.2,.01,.2),mat('24306A',.7,0)); sph(ROOM,(2.08,-.112,2.0),(.15,.01,.15),mat('E2B050',.6,0))
# outside: garden, fog, bare trees, moon
OUT=empty(); box(OUT,(0,6,-.06),(24,12,.1),mat('1A3A3A',.95,0),0); sky=bpy.data.materials.new('sky'); sky.use_nodes=True; pp=sky.node_tree.nodes['Principled BSDF']; pp.inputs['Base Color'].default_value=(0,0,0,1); tc=sky.node_tree.nodes.new('ShaderNodeTexCoord'); sx=sky.node_tree.nodes.new('ShaderNodeSeparateXYZ'); rp=sky.node_tree.nodes.new('ShaderNodeValToRGB'); mp=sky.node_tree.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-3; mp.inputs[2].default_value=4
ln=sky.node_tree.links; ln.new(tc.outputs['Object'],sx.inputs[0]); ln.new(sx.outputs[2],mp.inputs[0]); ln.new(mp.outputs[0],rp.inputs[0]); ln.new(rp.outputs[0],pp.inputs['Emission Color']); rp.color_ramp.elements[0].color=hexc('4A8A9A'); rp.color_ramp.elements[1].color=hexc('0A1034'); pp.inputs['Emission Strength'].default_value=.55
bk=obj('sky',bm_me(lambda b:(bmesh.ops.create_cube(b,size=1),bmesh.ops.scale(b,vec=(26,.1,10),verts=b.verts))),sky,OUT,(0,11,3)); sph(OUT,(-1.6,10.6,4.2),(.8,.1,.8),mat('E8F0D8',.9,0,2.2)); [sph(OUT,(R.uniform(-9,9),10.7,R.uniform(3,7.5)),.022,mat('FFFFFF',.9,0,3),seg=8) for _ in range(40)]
def tree(x,y,h,s): 
    m=mat('0C1420',.95,0); tube(OUT,[(x,y,0),(x+.1*s,y,h*.5),(x-.1*s,y,h)],.12,m)
    for i in range(7): a=R.uniform(.5,1.1)*(1 if i%2 else -1); z=h*(.4+.08*i); l=h*R.uniform(.22,.4); tube(OUT,[(x,y,z),(x+l*.6*a,y,z+l*.35),(x+l*1.1*a,y,z+l*.95)],.04,m); tube(OUT,[(x+l*.6*a,y,z+l*.35),(x+l*1.2*a,y,z+l*.35)],.022,m)
[tree(*q) for q in((-2.6,6.5,4.4,1),(2.3,7.5,5.0,-1),(-4.6,8.5,5,1),(4.6,8.8,4.6,1),(.6,9.4,4.0,1))]
for i in range(11): box(OUT,(-5+i*1.0,5.2,.45),(.16,.05,.95),mat('16283A',.9,0),.02)
box(OUT,(0,5.24,.62),(11,.04,.09),mat('16283A',.9,0),.01)
# glass
def gmat(h,a,e=0,r=.1): m=mat(h,r,0,e,0,a); return m
GL=bpy.data.materials.new('glass'); GL.use_nodes=True; GP=GL.node_tree.nodes['Principled BSDF']; GP.inputs['Base Color'].default_value=hexc('88A8C8'); GP.inputs['Roughness'].default_value=.08; PANE=box(ROOM,(0,.0,(WZ0+WZ1)/2),(WX1-WX0,.006,WZ1-WZ0),GL,0)
FG=bpy.data.materials.new('fog'); FG.use_nodes=True; fp=FG.node_tree.nodes['Principled BSDF']; fp.inputs['Base Color'].default_value=hexc('C8DCE8'); fp.inputs['Roughness'].default_value=.9; fp.inputs['Emission Color'].default_value=hexc('A8C8D8'); fp.inputs['Emission Strength'].default_value=.22
nt=FG.node_tree; t1=nt.nodes.new('ShaderNodeTexCoord'); ln_=nt.nodes.new('ShaderNodeVectorMath'); ln_.operation='LENGTH'; nt.links.new(t1.outputs['Object'],ln_.inputs[0]); FM=nt.nodes.new('ShaderNodeMapRange'); FM.interpolation_type='SMOOTHSTEP'; FM.inputs[1].default_value=.45; FM.inputs[2].default_value=1.0; FM.inputs[3].default_value=.8; FM.inputs[4].default_value=0; nt.links.new(ln_.outputs['Value'],FM.inputs[0]); nt.links.new(FM.outputs[0],fp.inputs['Alpha'])
def disc(b): v=[b.verts.new((cos(a)*1.0,0,sin(a)*1.0)) for a in [i*2*pi/48 for i in range(48)]]; b.faces.new(v)
FOG=obj('fog',bm_me(disc),FG,None,(0,-.012,1.2),(0,0,0),(.5,1,.3)); fnt=bpy.data.fonts.load('/home/claude/cosmeow/l.ttf'); LET=[]
for w,x0,z in(("MY",-.135,1.25),("TURN",-.245,1.05)):
    x=x0
    for ch in w:
        cu=bpy.data.curves.new('x','FONT'); cu.body=ch; cu.font=fnt; cu.size=.188; cu.extrude=.001; cu.materials.append(mat('0C1A2E',.7,0)); o=obj('L',cu,None,None,(x,-.018,z),(pi/2,0,(-.0))); LET.append(o); bpy.context.view_layer.update(); x+=o.dimensions.x+.012
HB=make_boy(); HO=make_boy()      # HB: in the room, HO: outside
bkm=nmat('blk',lambda M,mx,x,y,z:mx(0.0,'050307','050307'),.06,1); EY=HO.face.eyes[0].data.materials[0]
class Grin:
    def __init__(s,H): s.H=H; s.a=obj('g',bpy.data.meshes.new('g'),mat('1A0408',.5,0),H.head); s.b=obj('g',bpy.data.meshes.new('g'),mat('F4F0DC',.3,.3),H.head); s.c=obj('g',bpy.data.meshes.new('g'),mat('3A2A28',.6,0),H.head)
    def set(s,g):
        for o in(s.a,s.b,s.c): o.hide_render=g<.02
        s.H.mouth.e.scale=(1,1,1) if g<.02 else (.001,)*3
        if g<.02: return
        w=.10+.17*g; hh=.012+.050*g; cv=.10*g; n=28
        def P(u,v,off): x=u*w; z=-.165+cv*u*u*1.25+v*hh*(1-u*u)**.55; q=1-(x/.43)**2-((z-.08)/.385)**2; return (x,-.40*math.sqrt(max(.02,q))-off,z)
        def grid(o,vs,off,us=None):
            b=bmesh.new(); us=us or [(-1+2*i/n) for i in range(n+1)]; Rr=[[b.verts.new(P(u*.995,v,off)) for u in us] for v in vs]
            for p,q in zip(Rr,Rr[1:]): [b.faces.new((p[i],p[i+1],q[i+1],q[i])) for i in range(len(us)-1)]
            b.to_mesh(o.data); b.free(); smooth(o.data)
        grid(s.a,[-1.25,-.6,0,.6,1.25],.006); grid(s.b,[-.92,-.4,0,.4,.92],.011)
        b=bmesh.new()
        for i in range(-6,7):
            u=i/7; d=.006/w*.5; r=[[b.verts.new(P(u+k*d,v,.014)) for k in(-1,1)] for v in(-.95,-.4,0,.4,.95)]; [b.faces.new((p[0],p[1],q[1],q[0])) for p,q in zip(r,r[1:])]
        r=[[b.verts.new(P(-.97+1.94*i/n,v,.0145)) for i in range(n+1)] for v in(-.05,.05)]; [b.faces.new((r[0][i],r[0][i+1],r[1][i+1],r[1][i])) for i in range(n)]
        b.to_mesh(s.c.data); b.free()
GR={HB:Grin(HB),HO:Grin(HO)}
def eyes(H,black): 
    for e in H.face.eyes: e.data.materials[0]=bkm if black else EY
    H.nogl=black
L_lamp=light('POINT',(1.28,-.75,1.05),0,'FFB060',.16); L_warm=light('AREA',(.9,-2.6,2.6),0,'FFB878',1.6,to=(-.2,-.4,1.0)); L_moon=light('AREA',(-2.4,4.6,4.6),0,'8AC0E8',2.0,to=(0,.4,1.0)); L_rim=light('AREA',(2.2,2.6,2.2),0,'5AE0D0',1.0,to=(0,.6,1.0)); L_face=light('AREA',(-.2,-.5,1.7),0,'BFE0FF',.7,to=(-.1,1.2,1.0)); L_in=light('AREA',(-.2,.8,2.0),0,'7AB0E8',1.2,to=(-.1,-1.2,.9)); L_low=light('AREA',(0,.12,.35),0,'BFE8FF',.5,to=(0,.7,1.1))
BGN.inputs[0].default_value=hexc('1E2A5A')
SC.view_settings.exposure=.6
HIDE=[TB[1],*BAR,RW[0],SID,FRM[1]]+CU_[4:]+[NS,BEAD,CORD]+list(NS.children_recursive)+[LA]+list(LA.children_recursive)
def smo(t,a,b): u=max(0,min(1,(t-a)/(b-a))); return u*u*u*(u*(6*u-15)+10)
def lerp(a,b,u): return Vector(a)*(1-u)+Vector(b)*u
def lights(on,face=0,dark=1.0):
    LP_.inputs['Emission Strength'].default_value=2.6*on; L_lamp.data.energy=30*on; L_warm.data.energy=62*on; L_moon.data.energy=150*dark; L_rim.data.energy=26*dark; L_face.data.energy=face; L_in.data.energy=16*(1-on)+5; L_low.data.energy=0; BGN.inputs[1].default_value=.30*on+.22*(1-on); GP.inputs['Alpha'].default_value=.04+.06*on
def pose(H,x,y,rz,look=(0,0),op=1,brow=0,up=0,smile=0,m=0,grin=0,tilt=0,yaw=0,pit=0,br=0,z=0):
    H.root.location=(x,y,z); H.root.rotation_euler=(0,0,rz); H.head.rotation_euler=(pit,tilt,yaw); H.head.location=(0,0,1.02+.004*sin(br)); H.body.scale=(1+.006*sin(br),1+.008*sin(br),1); H.face.set(look,op,brow,up)
    if getattr(H,'nogl',False): [setattr(g,'hide_render',True) for g in H.face.gl]
    H.mouth.set(m,smile); GR[H].set(grin); H.arm(0); H.arm(1)
def wave(H,i,t,a,b):       # one slow, smooth wave between a and b
    u=smo(t,a,a+.55)*(1-smo(t,b-.5,b)); m=(-1,1)[i]; s=sin((t-a)*5.2)*u; H.arm(i,lerp((m*.33,-.10,.50),(m*(.44+.05*s),-.24,1.02),u),(0,0,0),lerp((m*.33,.02,.62),(m*.42,-.02,.74),u))
def blink(t,c): u=abs(t-c)/.17; return 1 if u>=1 else u*u*(3-2*u)
def hands_on(H,u,y_):      # both palms on the glass
    for i,m in((0,-1),(1,1)): H.arm(i,lerp((m*.33,-.10,.50),(m*.33,-(y_-.055),1.05),u),(-1.2*u,0,0),lerp((m*.33,.02,.62),(m*.40,-.05,.76),u))
