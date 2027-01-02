from hw import *
import bmesh
[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in(SUN,CAM)]
RS=random.Random
def npr(name,a,b,scale=6,rough=.8,bump=.4,dist=.02,detail=6,mixlo=.35,mixhi=.65,wave=None,coat=0,spec=.3):   # noisy, bumpy material
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=rough; p.inputs['Coat Weight'].default_value=coat; p.inputs['Specular IOR Level'].default_value=spec
    tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale if isinstance(scale,tuple) else (scale,)*3; t.links.new(tc.outputs['Object'],mp.inputs[0])
    n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=.65; t.links.new(mp.outputs[0],n.inputs['Vector']); r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=mixlo; r.color_ramp.elements[1].position=mixhi; r.color_ramp.elements[0].color=hexc(a); r.color_ramp.elements[1].color=hexc(b); f=n.outputs[0]; t.links.new(f,r.inputs[0]); t.links.new(r.outputs[0],p.inputs['Base Color'])
    bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=dist; h=f
    if wave:
        w=t.nodes.new('ShaderNodeTexWave'); (setattr(w,'wave_type','RINGS'),setattr(w,'rings_direction','Z')) if wave[0]=='RINGS' else setattr(w,'bands_direction',wave[0]); w.inputs['Scale'].default_value=wave[1]; w.inputs['Distortion'].default_value=wave[2]; w.inputs['Detail'].default_value=3; t.links.new(tc.outputs['Object'],w.inputs['Vector']); ad=t.nodes.new('ShaderNodeMath'); ad.operation='ADD'; t.links.new(f,ad.inputs[0]); t.links.new(w.outputs[1],ad.inputs[1]); h=ad.outputs[0]
    t.links.new(h,bp.inputs['Height']); t.links.new(bp.outputs[0],p.inputs['Normal']); return m
def strands(par,L,r,m,res=3):       # many thin curves in one object
    cu=bpy.data.curves.new('st','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=1; cu.resolution_u=res
    for P in L:
        sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(P)-1); n=len(P)
        for i,(b,p) in enumerate(zip(sp.bezier_points,P)): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'; b.radius=1-.75*(i/(n-1))**2
    return obj('st',cu,m,par)
def tomesh(objs,mats):    # join objects into one mesh, each with its own material slot
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); b=bmesh.new()
    for o,k in objs:
        ev=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(ev); me.transform(o.matrix_world); c=len(b.faces); b.from_mesh(me); b.faces.ensure_lookup_table()
        for f in b.faces[c:]: f.material_index=k; f.smooth=True
    me=bpy.data.meshes.new('j'); b.to_mesh(me); b.free(); [me.materials.append(x) for x in mats]
    for o,_ in objs:
        for q in list(o.children_recursive)+[o]: bpy.data.objects.remove(q)
    return me
SK=npr('skin','4A5560','C2CED6',(7,7,4),.62,.95,.035,8,.30,.62,('Z',3.0,7),.10,.4); SKH=npr('skinh','4C555E','CDD7DB',(13,13,7),.58,1.0,.020,8,.28,.60,('Z',6.0,6),.12,.45)
PANT=npr('pant','1C2638','4A5A74',(9,9,5),.95,.6,.02,7,.3,.7,('Z',9,3)); BUR=npr('burlap','2E241A','75603F',(16,16,16),.98,.7,.02,5,.3,.7,('DIAGONAL',16,1)); STRW=npr('straw','4A4230','A39A78',(8,8,30),.95,.7,.015,6,.3,.7,('RINGS',14,1)); HAIR=mat('0B0B10',.45,.2); BONE=npr('bone','7C8088','DDE3E6',(6,6,6),.6,.35,.012,6,.30,.60); DARK=mat('05060A',1,0); EYEG=mat('F4FAFF',.9,0,14)
# ---------- the Whistler, old and dried out
class Silbon:
    def __init__(s):
        s.root=empty(); s.hip=b=empty(s.root,(0,0,2.05)); R=RS(5)
        P=[sph(None,(0,.03,.62),(.235,.165,.33),None,seg=32),sph(None,(0,.02,.22),(.125,.095,.26),None,seg=24),sph(None,(0,.0,-.02),(.185,.13,.14),None,seg=24),sph(None,(0,.06,.90),(.25,.11,.10),None,seg=24),sph(None,(0,.0,1.02),(.065,.065,.15),None,seg=18)]
        for m in(-1,1): P+=[sph(None,(m*.245,.03,.87),(.075,.07,.08),None,seg=18),sph(None,(m*.12,-.095,.885),(.14,.022,.022),None,(0,m*.12,0),16),sph(None,(m*.13,-.02,-.02),(.07,.10,.09),None,seg=16)]
        for i in range(7):        # ribs
            z=.80-.068*i; w=.205-.008*abs(i-2)-.006*i
            for m in(-1,1):
                for k in range(9): a=.12+1.35*k/8; P.append(sph(None,(m*w*1.02*sin(a),.03-.168*cos(a),z-.045*sin(a)*1.3),(.030,.017,.0155),None,(0,0,0),10))
        P+=[sph(None,(0,-.135,.68),(.022,.02,.17),None,seg=12)]; blend(P,.0105,SK,b)
        s.head=h=empty(b,(0,-.05,1.17)); Q=[sph(None,(0,.03,.235),(.158,.178,.175),None,seg=32),sph(None,(0,-.045,.10),(.105,.115,.16),None,seg=24),sph(None,(0,-.085,-.045),(.062,.060,.075),None,seg=18),sph(None,(0,-.135,.245),(.115,.045,.030),None,seg=18),sph(None,(0,-.160,.155),(.021,.030,.085),None,(.22,0,0),16),sph(None,(0,-.192,.088),(.030,.030,.026),None,seg=14),sph(None,(0,-.135,.005),(.045,.042,.040),None,seg=16)]
        for m in(-1,1): Q+=[sph(None,(m*.088,-.098,.105),(.043,.045,.027),None,(0,m*-.35,0),16),sph(None,(m*.155,.035,.16),(.016,.035,.06),None,(0,0,m*.3),14),sph(None,(m*.062,-.145,.262),(.055,.030,.020),None,(0,m*.30,0),14),sph(None,(m*.020,-.185,.092),(.018,.018,.016),None,seg=10)]
        for k in range(14): a=2*pi*k/14; Q.append(sph(None,(.043*cos(a),-.150,.005+.043*sin(a)),(.0085,.020,.0085),None,seg=8))     # a mouth wrinkled from whistling
        blend(Q,.0068,SKH,h)
        for m in(-1,1): sph(h,(m*.062,-.128,.190),(.044,.034,.040),DARK,seg=20)
        s.pup=[sph(h,(m*.062,-.158,.190),(.0125,.008,.0125),EYEG,seg=14) for m in(-1,1)]; s.mo=sph(h,(0,-.168,.005),(.022,.016,.026),DARK,seg=16)
        H=[]
        for i in range(150):      # long wet hair
            a=R.uniform(-.25,1.25)*pi if i%3 else R.uniform(-.30,-.12)*pi+(pi*.42 if R.random()<.5 else 0)*0; a=R.uniform(.02*pi,.98*pi) if i%4 else (R.choice([-.16,1.16])*pi+R.uniform(-.13,.13)); r=.168; x,y=r*cos(a),.03+r*1.05*sin(a); l=R.uniform(.45,1.05); H.append([(x*.93,y*.93,.29),(x*1.10,y*1.08,.14),(x*1.16+R.uniform(-.03,.03),y*1.15+R.uniform(-.03,.03),.14-l*.5),(x*1.12+R.uniform(-.06,.06),y*1.15+R.uniform(-.07,.07),.14-l)])
        for i in range(16): m=(-1)**i; x=m*R.uniform(.085,.14); H.append([(x*.8,-.10,.31),(x,-.165,.20),(x*1.05+R.uniform(-.012,.012),-.165,.02),(x+R.uniform(-.03,.03),-.15,-.30-R.uniform(0,.3))])
        strands(h,H,.0072,HAIR)
        s.hat=t=empty(h,(0,.03,.335),(.06,0,0)); lathe(t,(0,0,0),[(.50,-.055),(.49,-.035),(.33,.005),(.185,.02),(.178,.05),(.165,.20),(.14,.235),(.04,.24)],STRW); cyl(t,(0,0,.052),.184,.055,mat('15131A',.9,0)); G=[]
        for i in range(260): a=R.uniform(0,2*pi); r0=R.uniform(.26,.47); r1=R.uniform(.52,.74); dz=-R.uniform(.02,.14); a1=a+R.uniform(-.14,.14); G.append([(r0*cos(a),r0*sin(a),.012-.10*max(0,r0-.33)),((r0+r1)/2*cos(a),(r0+r1)/2*sin(a),-.025+R.uniform(-.01,.02)),(r1*cos(a1),r1*sin(a1),dz)])
        for i in range(40): a=R.uniform(0,2*pi); G.append([(.17*cos(a),.17*sin(a),R.uniform(.08,.2)),(.19*cos(a),.19*sin(a),R.uniform(.1,.24)),(.22*cos(a+.2),.22*sin(a+.2),R.uniform(.1,.26))])
        strands(t,G,.0062,STRW,2)
        C=[]                        # rags of a shirt
        for m in(-1,1):
            for i in range(46): a=R.uniform(0,2*pi); C.append([(m*.25+.07*cos(a),.03+.075*sin(a),.90),(m*.27+.088*cos(a),.03+.09*sin(a),.80),(m*.28+.10*cos(a)+R.uniform(-.02,.02),.03+.10*sin(a),.72-R.uniform(.0,.26))])
        for i in range(70): a=R.uniform(0,2*pi); C.append([(.17*cos(a),.0+.125*sin(a),.03),(.19*cos(a),.0+.14*sin(a),-.08),(.20*cos(a)+R.uniform(-.02,.02),.0+.15*sin(a),-.14-R.uniform(.0,.16))])
        strands(b,C,.011,npr('rag','2C3038','7E868C',(20,20,8),.95,.5,.01),2); tube(b,[(-.17,-.07,.03),(0,-.135,.0),(.17,-.07,.03)],.017,BUR); strands(b,[[(.03+.02*i,-.135,.0),(.04+.03*i,-.16,-.10),(.02+.05*i,-.15,-.24)] for i in(0,1)],.012,BUR)
        s.arms=[tube(b,[(m*.25,.03,.86),(m*.34,0,.35),(m*.33,-.05,-.2)],.046,SK) for m in(-1,1)]; s.elb=[sph(b,(0,0,0),(.053,.053,.058),SK,seg=16) for _ in(0,1)]; s.hands=[]
        for m in(-1,1):
            e=empty(b); blend([sph(None,(0,0,-.055),(.046,.026,.085),None,seg=18)]+[sph(None,((i-1.5)*.025,-.008,-.125),(.0155,.017,.02),None,seg=10) for i in range(4)],.007,SKH,e)
            for i in range(4): x=(i-1.5)*.026; tube(e,[(x,0,-.12),(x*1.35,-.022,-.215),(x*1.45,-.050,-.30+abs(i-1.5)*.03)],.0118,SKH); tube(e,[(x*1.45,-.050,-.295+abs(i-1.5)*.03),(x*1.48,-.064,-.345+abs(i-1.5)*.03)],.0075,mat('2A2420',.5,.2)); sph(e,(x*1.3,-.018,-.205),.0155,SKH,seg=10)
            tube(e,[(-m*.035,0,-.04),(-m*.085,-.02,-.11),(-m*.095,-.045,-.185)],.0125,SKH); e.rotation_mode='QUATERNION'; s.hands.append(e)
        s.legs=[tube(s.root,[(m*.10,0,2.02),(m*.12,0,1.05),(m*.12,0,.3)],.088,PANT) for m in(-1,1)]; s.shin=[tube(s.root,[(m*.12,0,.5),(m*.12,0,.3),(m*.12,0,.08)],.036,SK) for m in(-1,1)]; s.hem=[]
        for m in(-1,1): e=empty(s.root); strands(e,[[(.078*cos(a),.078*sin(a),.10),(.085*cos(a),.085*sin(a),0),(.09*cos(a),.09*sin(a),-.05-R.uniform(0,.14))] for a in [R.uniform(0,2*pi) for _ in range(34)]],.014,PANT,2); s.hem.append(e)
        s.feet=[]
        for m in(-1,1): e=empty(s.root,(m*.12,0,0)); blend([sph(None,(0,-.06,.05),(.05,.13,.042),None,seg=18),sph(None,(0,.03,.07),(.045,.055,.06),None,seg=14)]+[sph(None,((i-2)*.021,-.20+.008*abs(i-1),.028),(.014,.045,.018),None,seg=10) for i in range(5)],.009,SK,e); s.feet.append(e)
        s.sack=k=empty(None,(0,-80,0)); blend([sph(None,(0,0,-.55),(.34,.30,.40),None,seg=24),sph(None,(.03,0,-.16),(.20,.18,.30),None,seg=20),sph(None,(-.16,-.12,-.58),(.18,.18,.17),None,seg=16),sph(None,(.20,-.10,-.42),(.15,.17,.19),None,seg=16),sph(None,(.02,0,.14),(.13,.12,.07),None,seg=16)]+[sph(None,(.34*cos(a)*.8,-.26*abs(sin(a)),-.35-.1*a),(.05,.05,.09),None,seg=10) for a in(0,1,2,3)],.016,BUR,k); cyl(k,(.02,0,.04),.095,.05,mat('3A3020',.9,0))
        for a,c in(((-.02,-.04,.05),(-.17,-.06,.40)),((.05,0,.05),(.20,-.02,.34)),((.03,.03,.05),(.06,.05,.46)),((-.25,-.2,-.5),(-.50,-.3,-.34))): q=obj('b',ME['femur'],None,k); d=Vector(c)-Vector(a); q.location=(Vector(a)+Vector(c))/2; q.rotation_mode='QUATERNION'; q.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized()); q.scale=(.8,)*3
        s.stand(); s.arm(0); s.arm(1); s.face()
    def arm(s,i,h=None,elb=None,rot=(0,0,0)):
        m=(-1,1)[i]; h=Vector(h or (m*.36,-.06,-.62)); a=Vector((m*.25,.03,.86)); e=Vector(elb) if elb else (a+h)/2+Vector((m*.05,.07,0)); settube(s.arms[i],[a,e,h],[1.1,.82,.72]); s.elb[i].location=e; d=(h-e).normalized(); s.hands[i].location=h; s.hands[i].rotation_quaternion=Vector((0,0,-1)).rotation_difference(d)@Euler(rot).to_quaternion()
    def leg(s,i,f,kn=None):
        m=(-1,1)[i]; f=Vector(f); hp=Vector((m*.10,s.hip.location.y,s.hip.location.z-.02)); dd=(hp-f).length; bd=math.sqrt(max(0,1.045**2-(dd/2)**2)); k=Vector(kn) if kn else (hp+f)/2+Vector((m*.38,-.92,.12)).normalized()*bd; c=k.lerp(f+Vector((0,0,.1)),.62); settube(s.legs[i],[hp,k,c],[1.05,.95,.98]); settube(s.shin[i],[k.lerp(c,.7),c,f+Vector((0,.01,.07))]); s.hem[i].location=c; s.hem[i].rotation_mode='QUATERNION'; s.hem[i].rotation_quaternion=Vector((0,0,1)).rotation_difference((k-c).normalized()); s.feet[i].location=f
    def stand(s,ph=None,amp=.42):
        s.hip.location=(0,0,2.05)
        for i,m in enumerate((-1,1)):
            y=z=0
            if ph is not None: a=2*pi*(ph+i*.5); y=amp*cos(a); z=max(0,sin(a))*.20
            s.leg(i,(m*.12,y,z))
    def face(s,look=(0,0),pit=0,yaw=0,tilt=0,eyes=1,o=.4):
        s.head.rotation_euler=(pit,tilt,yaw)
        for m,p in zip((-1,1),s.pup): p.hide_render=eyes<.05; q=.0125*max(eyes,.05); p.scale=(q,.008,q); p.location=(m*.062+.014*look[0],-.158,.190+.012*look[1])
        s.mo.scale=(.014+.014*o,.016,.014+.020*o)
# ---------- bones and skulls, many copies of a few shapes
ME={}
o=blend([sph(None,(0,0,0),(.034,.034,.20),None,seg=14)]+[sph(None,(sx*.036,0,z),(.042,.040,.040),None,seg=12) for z in(-.20,.20) for sx in(-1,1)]+[sph(None,(0,0,0),(.026,.026,.23),None,seg=12)],.012,BONE,None); ME['femur']=o.data; bpy.data.objects.remove(o)
o=tube(None,[(-.16,0,0),(-.10,0,.12),(.06,0,.15),(.17,0,.03)],.017,BONE); ME['rib']=tomesh([(o,0)],[BONE]); o=tube(None,[(0,0,-.16),(.01,0,0),(0,0,.16)],.020,BONE); ME['small']=tomesh([(o,0)],[BONE])
o=blend([sph(None,(0,0,0),(.06,.05,.045),None,seg=14)]+[sph(None,(.09*cos(a),.09*sin(a),0),(.05,.02,.02),None,(0,0,a),10) for a in(0,2.1,4.2)],.012,BONE,None); ME['vert']=o.data; bpy.data.objects.remove(o)
K=blend([sph(None,(0,.03,.14),(.155,.185,.150),None,seg=28),sph(None,(0,-.10,.02),(.095,.085,.095),None,seg=20),sph(None,(0,-.115,-.075),(.072,.066,.035),None,seg=16),sph(None,(0,-.145,.115),(.115,.045,.026),None,seg=16)]+[sph(None,(m*.095,-.085,.03),(.045,.055,.025),None,(0,m*-.3,0),12) for m in(-1,1)],.011,BONE,None)
D_=[sph(None,(m*.056,-.158,.062),(.040,.030,.036),None,seg=16) for m in(-1,1)]+[sph(None,(0,-.178,.008),(.017,.02,.026),None,seg=10)]; TE=[box(None,(-.045+.018*i,-.176+.006*abs(i-2.5),-.055),(.015,.02,.030),None,0) for i in range(6)]; ME['skull']=tomesh([(K,0)]+[(d,1) for d in D_]+[(t_,0) for t_ in TE],[BONE,DARK])
gz=lambda x,y:0.0
# ---------- the hero: a blocky kid in a yellow raincoat with a head lamp
YEL=npr('coat','D99A12','F7C22E',(3,3,3),.42,.12,.01,4,.3,.7,None,.35,.5); FSK=mat('E9B48C',.55,.1); TEAL=npr('knit','0F5F66','1F8F92',(18,18,6),.95,.5,.01,4,.3,.7,('Z',26,0)); NAVY=npr('jean','18203A','2C3A5E',(10,10,10),.9,.3,.01); GRN=mat('3F8F4A',.35,.4); HR=mat('5A2E1A',.6,.2)
class Kid:
    def __init__(s):
        s.root=empty(); s.body=b=empty(s.root,(0,0,.56)); box(b,(0,0,.25),(.56,.34,.60),YEL,.07); box(b,(0,0,-.07),(.62,.40,.14),YEL,.05); box(b,(0,-.172,.24),(.035,.02,.56),mat('B87E0C',.5,.2),.008); [cyl(b,(.055,-.185,.06+.15*i),.022,.014,mat('3A2A18',.4,.4),(pi/2,0,0),.004) for i in range(4)]; [box(b,(m*.16,-.175,.06),(.17,.03,.14),mat('E8AE1C',.45,.3),.02) for m in(-1,1)]; box(b,(0,.02,.555),(.40,.36,.09),mat('E8AE1C',.45,.3),.035)
        s.head=h=empty(b,(0,0,.585)); box(h,(0,0,.27),(.60,.54,.54),FSK,.13,seg=6)
        for m in(-1,1): box(h,(m*.305,.0,.24),(.05,.12,.13),FSK,.02); [sph(h,(m*(.19+.035*i),-.272+.004*i,.145-.022*(i%2)),(.011,.006,.011),mat('B9764E',.7,0),seg=8) for i in range(3)]; sph(h,(m*.215,-.262,.13),(.05,.012,.03),mat('E8806A',.8,0,0,0,.35),seg=14)
        s.eye=[]; s.iris=[]; s.brow=[]
        for m in(-1,1):
            e=empty(h,(m*.125,-.268,.275)); sph(e,(0,.0,0),(.083,.016,.098),mat('15101A',.5,.1),seg=28); sph(e,(0,-.006,0),(.074,.016,.089),mat('FFFFFF',.35,.3),seg=28); ir=empty(e); sph(ir,(0,-.014,0),(.045,.012,.052),mat('3F8F5A',.3,.5),seg=22); sph(ir,(0,-.021,0),(.026,.010,.031),mat('06060A',.2,.6),seg=18); sph(ir,(-.016,-.030,.022),(.013,.005,.015),mat('FFFFFF',.1,0,2),seg=12); s.eye.append(e); s.iris.append(ir)
            q=empty(h,(m*.13,-.285,.405)); box(q,(0,0,0),(.13,.03,.032),HR,.012); s.brow.append(q)
        s.mouth=Mouth(h,(0,-.272,.085),.085); sph(h,(0,-.285,.185),(.028,.022,.022),mat('DDA07A',.5,.2),seg=14)
        s.cap=c=empty(h); box(c,(0,.0,.50),(.655,.60,.15),TEAL,.05); lathe(c,(0,0,.545),[(.315,0),(.30,.10),(.22,.20),(.10,.255),(.02,.265)],TEAL,sc=(1,.93,1)); sph(c,(0,0,.84),.085,mat('F2E6C8',.95,0),seg=18); [box(h,(x,-.283,.425-.02*(i%2)),(.085,.03,.10),HR,.02,(0,.2*(-1)**i,0)) for i,x in enumerate((-.25,-.19,.19,.25))]; [box(h,(m*.305,-.10,.38),(.03,.16,.16),HR,.015) for m in(-1,1)]; [box(h,(m*.300,.12,.36),(.05,.32,.26),HR,.02) for m in(-1,1)]; [box(h,(-.24+.12*i,.262,.33-.025*(i%2)),(.135,.06,.30),HR,.025) for i in range(5)]
        cyl(c,(0,-.335,.515),.072,.09,mat('22252E',.35,.5),(pi/2,0,0),.012); s.lamp=cyl(c,(0,-.383,.515),.056,.01,mat('FFF0C0',.3,0,9),(pi/2,0,0),0); s.LP=empty(h,(0,-.45,.515)); RH=RS(9); s.top=[]; HB=lambda *a:s.top.append(box(*a)); HB(h,(0,.03,.53),(.60,.52,.12),HR,.05); [HB(h,(-.24+.12*(i%5)+RH.uniform(-.02,.02),-.20+.15*(i//5),.60+RH.uniform(-.01,.03)),(.15,.19,.13),HR,.04,(RH.uniform(-.35,.1),RH.uniform(-.25,.25),RH.uniform(-.3,.3))) for i in range(20)]; [HB(h,(-.22+.11*i,-.285,.475+.02*(i%2)),(.12,.05,.12),HR,.025,(0,RH.uniform(-.25,.25),0)) for i in range(5)]
        s.ar=[]
        for m in(-1,1):
            sh=empty(b,(m*.345,0,.47)); box(sh,(m*.02,0,-.13),(.19,.22,.34),YEL,.055); el=empty(sh,(m*.02,0,-.28)); box(el,(0,0,-.10),(.18,.205,.28),YEL,.05); box(el,(0,0,-.225),(.195,.22,.05),mat('E8AE1C',.45,.3),.02); box(el,(0,-.005,-.31),(.15,.16,.15),FSK,.045); [box(el,((i-1.5)*.036,-.035,-.395),(.033,.085,.10),FSK,.014) for i in range(4)]; box(el,(-m*.088,-.03,-.32),(.045,.07,.11),FSK,.016); s.ar.append((sh,el))
        s.lg=[]
        for m in(-1,1): l=empty(s.root,(m*.145,0,.54)); box(l,(0,0,-.17),(.235,.27,.40),NAVY,.045); box(l,(0,-.02,-.42),(.265,.34,.26),GRN,.06); box(l,(0,-.03,-.525),(.28,.37,.05),mat('22252E',.6,.1),.015); s.lg.append(l)
        s.bag=k=empty(None,(0,-80,0)); blend([sph(None,(0,0,-.30),(.19,.16,.20),None,seg=20),sph(None,(0,0,-.10),(.12,.11,.14),None,seg=16),sph(None,(.10,-.05,-.33),(.11,.12,.11),None,seg=14),sph(None,(0,0,.03),(.10,.09,.05),None,seg=14)],.013,BUR,k); cyl(k,(0,0,-.01),.07,.03,mat('3A3020',.9,0)); s.set(); s.pose()
    def set(s,look=(0,0),op=1,brow=0,up=0,mouth=0,smile=0,wide=1):
        for e,i in zip(s.eye,s.iris): e.scale=(1,1,max(.07,op)); i.location=(.026*look[0],0,.030*look[1])
        for m,q in zip((-1,1),s.brow): q.rotation_euler=(0,brow*.38*m,0); q.location.z=.405+.035*up
        s.mouth.set(mouth,smile,wide)
    def arm(s,i,x=0,y=0,elb=0,z=0): m=(-1,1)[i]; s.ar[i][0].rotation_euler=(x,-m*y,z); s.ar[i][1].rotation_euler=(elb,0,0)
    def pose(s,ph=None,amp=.5,crouch=0):
        b=0 if ph is None else abs(sin(2*pi*ph))*.035; s.body.location=(0,0,.56-crouch*.16+b)
        for i,l in enumerate(s.lg): l.rotation_euler=((0 if ph is None else amp*sin(2*pi*(ph+i*.5)))-crouch*.0,0,0); l.location.z=.54-crouch*.16; l.scale=(1,1,1-.28*crouch)
PICK=[obj('pk',ME[k],None,None,(0,-80,0)) for k in('femur','rib','femur','skull')]
# ---------- night light
sun.color=hexc('A9C4FF')[:3]; sun.angle=.03
for e_,c_ in zip(cr.elements,('1A2636','101A2A','070B14')): e_.color=hexc(c_)
L_key=light('AREA',(0,-4,4),0,'9DB6E0',2.5); L_head=light('SPOT',(0,0,0),0,'FFD79A',.03); L_head.data.spot_size=1.15; L_head.data.spot_blend=.7; L_kid=light('AREA',(0,0,0),0,'FFD9A8',.7); L_rim=light('AREA',(0,0,0),0,'8FB6FF',1.2)

# ---------- the house: hall with a front door, kitchen
WD=npr('floorw','4A2E1C','8A5A34',(1.2,9,1.2),.45,.15,.006,5,.3,.7,None,.25,.4); WPM=nmat('wpg',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',y,14)),.0),'4F7A74','5C8A82'),.85,0); TRM=mat('E9DEC6',.55,.1); RUG=nmat('rug',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('ABSOLUTE',x),.42),mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',y,9)),.2),'A8342E','C24A3A'),'E0A83A'),.98,0); CEIL=mat('CFC6B4',.9,0)
H_=empty(); HY=9.0; CH=2.75
FLOOR=box(H_,(0,2,-.05),(3.2,15,.1),WD,0); LW=box(H_,(-1.55,2,CH/2),(.1,15,CH),WPM,0); RW_=box(H_,(1.55,2,CH/2),(.1,15,CH),WPM,0); CEI=box(H_,(0,2,CH+.05),(3.2,15,.1),CEIL,0); box(H_,(0,3.2,.012),(1.5,10.5,.024),RUG,.01)
[box(H_,(m*1.47,2,.11),(.06,15,.22),TRM,.015) for m in(1,)]; LB=box(H_,(-1.47,2,.11),(.06,15,.22),TRM,.015)
[box(H_,(m*1.10,HY,CH/2),(.95,.14,CH),WPM,0) for m in(-1,1)]; box(H_,(0,HY,2.46),(1.3,.14,.62),WPM,0); [box(H_,(m*.64,HY-.06,1.08),(.13,.26,2.18),TRM,.02) for m in(-1,1)]; box(H_,(0,HY-.06,2.18),(1.42,.26,.13),TRM,.02)
DOOR=empty(H_,(-.58,HY-.04,1.06)); dm=npr('door','6A2420','A03A30',(2,2,9),.5,.2,.006,4,.3,.7,None,.2); box(DOOR,(.58,0,0),(1.16,.08,2.1),dm,.03); [box(DOOR,(.58+x,-.045,z),(.38,.03,.72),mat('B04A3C',.45,.2),.02) for x in(-.24,.24) for z in(-.48,.46)]; sph(DOOR,(1.05,-.09,-.05),.045,mat('E8B84A',.3,.4,0,.5))
OUT=box(H_,(0,HY+6,3),(14,.1,10),mat('0E1A2E',1,0,.35),0); [sph(H_,(-3+1.1*i%6,HY+5.8,2.2+(i*1.7)%3.5),.03,mat('DCE8FF',.9,0,3),seg=8) for i in range(14)]; cyl(H_,(.5,HY+5.7,3.0),.85,.05,mat('FFF1C4',.9,0,1.3),(pi/2,0,0),0); box(H_,(0,HY+3,-.1),(14,6,.1),mat('1C3028',1,0),0)
FRM=[]
for m,y,z,w,h,q in((1,6.6,1.65,.62,.8,'C98A3A'),(1,4.4,1.6,.8,.6,'4F7AC8'),(1,1.6,1.7,.55,.7,'C85A7A'),(1,-.6,1.6,.7,.55,'6FB05A'),(-1,5.5,1.6,.8,.6,'C8A83A'),(-1,2.4,1.65,.6,.8,'5A9AC8')):
    a=box(H_,(m*1.475,y,z),(.05,w,h),mat('8A5A30',.5,.2),.015); b_=box(H_,(m*1.45,y,z),(.03,w*.84,h*.82),mat(q,.8,0),0); c_=sph(H_,(m*1.43,y,z-.05),(.012,w*.18,h*.24),mat('F2E2C0',.8,0),seg=16); FRM+=[a,b_,c_] if m<0 else []
tb=empty(H_,(1.18,5.4,0)); box(tb,(0,0,.78),(.50,1.1,.06),mat('7A4A28',.45,.25),.015); [box(tb,(x,y,.38),(.05,.05,.76),mat('7A4A28',.5,.2),.01) for x in(-.18,.18) for y in(-.48,.48)]; lathe(tb,(0,.28,.81),[(.07,0),(.13,.12),(.10,.25),(.05,.31),(.07,.35)],mat('3F6FC0',.2,.8)); [sph(tb,(.05*cos(a),.28+.05*sin(a),1.25+.05*(i%2)),.055,mat(q,.7,0),seg=12) for i,(a,q) in enumerate(((0,'FF7FB0'),(2.1,'FFD23F'),(4.2,'FF6B5E')))]
LAMP=empty(H_,(0,2.2,CH)); tube(LAMP,[(0,0,0),(0,0,-.16),(0,0,-.30)],.012,mat('22222A',.5,.1)); lathe(LAMP,(0,0,-.58),[(.30,0),(.27,.05),(.14,.24),(.05,.29)],mat('C8503A',.35,.5),sub=0); sph(LAMP,(0,0,-.53),.085,mat('FFE2A8',.5,0,7),seg=18)
SKB=empty(None,(0,-80,0)); box(SKB,(0,0,.115),(.24,.80,.028),mat('E2503F',.5,.3),.012); [box(SKB,(0,m*.43,.145),(.235,.15,.026),mat('E2503F',.5,.3),.012,(m*.42,0,0)) for m in(-1,1)]; [cyl(SKB,(x,y,.045),.045,.05,mat('F2D23F',.4,.3),(0,pi/2,0),.01) for x in(-.10,.10) for y in(-.27,.27)]; [box(SKB,(0,y,.08),(.2,.06,.04),mat('9AA0AE',.3,.4,0,.6),.01) for y in(-.27,.27)]
# kitchen, 40 metres away
KX=40.0; Q_=empty(None,(KX,0,0)); box(Q_,(0,0,-.05),(8,8,.1),nmat('ktl',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('MULTIPLY',M('SINE',M('MULTIPLY',x,5.2)),M('SINE',M('MULTIPLY',y,5.2))),0),'D8D2C2','3E4650'),.3,.35),0); box(Q_,(0,2.2,2.5),(8,.1,5.2),mat('E2B75A',.85,0),0); [box(Q_,(m*2.6,0,2.5),(.1,6,5.2),mat('D8A84E',.85,0),0) for m in(-1,1)]
box(Q_,(0,1.85,.45),(5.2,.65,.9),mat('3F7F86',.45,.25),.03); box(Q_,(0,1.82,.93),(5.3,.74,.07),mat('E8E0D0',.3,.4),.02); [box(Q_,(-2.05+.82*i,1.51,.46),(.70,.03,.70),mat('4C9298',.45,.25),.02) for i in range(6)]; [sph(Q_,(-1.80+.82*i,1.475,.70),.025,mat('E8B84A',.3,.4,0,.5),seg=10) for i in range(6)]
box(Q_,(-1.5,2.0,2.05),(1.5,.36,.75),mat('3F7F86',.45,.25),.03); box(Q_,(1.55,2.0,1.95),(1.5,.34,.05),mat('7A4A28',.5,.2),.01); [lathe(Q_,(1.05+.33*i,1.98,1.98),[(.09,0),(.12,.05),(.12,.17),(.10,.19)],mat(q,.35,.4)) for i,q in enumerate(('C8503A','E8E0D0','4F9AE8','E8B84A'))]; box(Q_,(0,2.13,2.05),(.95,.06,1.0),TRM,.02); box(Q_,(0,2.10,2.05),(.80,.05,.85),mat('1A2C48',.3,.3,.5),0)
STL=mat('B8BECC',.22,.5,0,.85); BLK=mat('20222A',.4,.3)
def pot(r=.17,h=.20,m=None): 
    e=empty(None,(0,-80,0)); lathe(e,(0,0,0),[(r*.94,0),(r,.02),(r,h),(r*1.06,h+.012),(r*1.06,h+.02)],m or STL,sub=0); [tube(e,[(s_*r,-.04,h*.75),(s_*(r+.07),0,h*.78),(s_*r,.04,h*.75)],.014,BLK) for s_ in(-1,1)]; return e
def pan():
    e=empty(None,(0,-80,0)); lathe(e,(0,0,0),[(.15,0),(.19,.045),(.195,.05)],BLK,sub=0); tube(e,[(.18,0,.04),(.34,0,.06),(.48,0,.06)],.018,BLK); return e
POTS=[pot(),pot(.13,.13,mat('E2503F',.3,.5)),pan(),pot(.20,.15,mat('F2D23F',.3,.5)),pan()]; PHAT=pot(.235,.26); CHR=empty(None,(0,-80,0)); cw=mat('A8683A',.5,.2); box(CHR,(0,0,.45),(.44,.42,.05),cw,.015); box(CHR,(0,.20,.80),(.42,.04,.62),cw,.02); [box(CHR,(x,y,.22),(.045,.045,.45),cw,.01) for x in(-.18,.18) for y in(-.17,.17)]
FB=[obj('fb',ME[k_],None,None,(0,-80,0)) for k_ in('femur','rib','femur','skull','small','femur','vert','rib')]
DUST=[sph(None,(0,-80,0),.3,mat('D8CDB8',.95,0,.12,0,.30),seg=16) for _ in range(9)]
L_hl2=light('AREA',(0,6.6,CH-.12),0,'FFC98A',1.8); L_hall=light('AREA',(0,1.5,CH-.12),0,'FFC98A',2.2); L_pen=light('POINT',(0,2.2,2.05),0,'FFC070',.10); L_door=light('AREA',(.2,HY+1.8,2.6),0,'8FB4FF',1.4); L_kit=light('AREA',(KX,-.5,2.9),0,'FFD09A',2.0)
