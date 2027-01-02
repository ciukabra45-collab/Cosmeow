# Mateo, Rosa, El Silbon
from human import *
import random,bmesh
from PIL import Image
import PIL.ImageFilter as IF
W_='/tmp/s6/tex/'; os.makedirs(W_,exist_ok=True); col=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
def _tex():
    if os.path.exists(W_+'ragged.png'): return
    s=np.asarray(Image.open(A+'textures/outfit_male_casualsuit03.jpg').convert('RGB')).astype(float); H,W=s.shape[:2]; y,x=np.mgrid[0:H,0:W]; rg=np.random.default_rng(1)
    blur=lambda a,r:np.asarray(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(IF.GaussianBlur(r))).astype(float)
    jeans=((s[...,2]>s[...,0]+6)|(s.sum(2)>420)).astype(float)*255; jeans[int(.60*H):]=0; jeans[:,int(.825*W):]=0; jm=(blur(jeans,7)>110)[...,None]
    P=92; u=(x%P)/P; v=(y%P)/P; b=np.tile(col('A3201E'),(H,W,1)); dk=((u<.36).astype(float)+(v<.36))/2; b=b*(1-dk[...,None]*.80)+col('120C14')*dk[...,None]*.80
    for q in(u,v): b=np.where((abs(q-.68)<.022)[...,None],b*.35+col('E8C890')*.65,b)
    tw=.93+.07*np.sign(np.sin((x+y)*1.3)); nz=blur(rg.integers(0,255,(H//8,W//8)).astype(float).repeat(8,0).repeat(8,1),22); b=b*tw[...,None]*(.80+.4*(nz/255))[...,None]
    dirt=np.clip((y/H-.33)*3,0,1); j=s*(1-.25*dirt[...,None])+col('5A4632')*.25*dirt[...,None]; Image.fromarray(np.clip(np.where(jm,j*.82,b),0,255).astype(np.uint8)).save(W_+'mateo.png')
    s=np.asarray(Image.open(A+'textures/outfit_female_elegantsuit01.jpg').convert('RGB')).astype(float); gq=np.abs(s-np.median(s[:400,:1500].reshape(-1,3),0)).max(2)<26; sk=blur(gq.astype(float)*255,5)>90; fl=np.tile(col('CDBFA4'),(H,W,1)); d=((x%64-32)**2+(y%64-32)**2<20)|(((x+32)%64-32)**2+((y+32)%64-32)**2<20); fl[d]=col('8A4B3A'); sh=(.85+.3*(nz/255))[...,None]; g=col('4A2E22')*(.9+.1*np.sign(np.sin(x*.9)))[...,None]; Image.fromarray(np.clip(np.where(sk[...,None],g,fl)*sh,0,255).astype(np.uint8)).save(W_+'rosa.png')
    n2=blur(rg.integers(0,255,(H//4,W//4)).astype(float).repeat(4,0).repeat(4,1),9); n2=(n2-n2.min())/(n2.max()-n2.min()); n3=(nz-nz.min())/(nz.max()-nz.min()); li=(.88+.12*np.sin(x*1.5))*(.88+.12*np.sin(y*1.5)); b=col('B9AC8E')*li[...,None]; st=np.clip((n3-.45)*2.2,0,1)[...,None]; b=b*(1-.6*st)+col('4A3A28')*.6*st; b=b*(.7+.5*n2[...,None]); Image.fromarray(np.clip(b,0,255).astype(np.uint8)).save(W_+'ragged.png')
_tex()
_img=img
import human
human.img=lambda f,data=False: _img(f,data) if not f.startswith('@') else bpy.data.images.load(W_+f[1:],check_existing=True)
def proc(name,a,b,scale=30,rough=.8,bump=.4,dist=.003,weave=None,lo=.35,hi=.65,coat=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; N=t.nodes.new; L=t.links.new; p=t.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=rough; p.inputs['Coat Weight'].default_value=coat; tc=N('ShaderNodeTexCoord'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=6; L(tc.outputs['Object'],n.inputs['Vector']); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=lo; r.color_ramp.elements[1].position=hi; r.color_ramp.elements[0].color=hexl(a); r.color_ramp.elements[1].color=hexl(b); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Base Color']); h=n.outputs[0]
    if weave:
        for d in('X','Z'): w=N('ShaderNodeTexWave'); w.bands_direction=d; w.inputs['Scale'].default_value=weave; w.inputs['Distortion'].default_value=.6; L(tc.outputs['Object'],w.inputs['Vector']); ad=N('ShaderNodeMath'); ad.operation='ADD'; L(h,ad.inputs[0]); L(w.outputs[1],ad.inputs[1]); h=ad.outputs[0]
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=dist; L(h,bp.inputs['Height']); L(bp.outputs[0],p.inputs['Normal']); return m
def hairm(f,**k): c=next(x for x in CAT['hair'] if x['file']=='proxies/hair_'+f+'.pack')['material']; return texmat(f,c['diffuse'],c.get('normal'),.42,True,**k)
eye=lambda c,n:texmat('eye'+n,f'eyes_{c}.png',None,.06,True,coat=.8)
def basics(n,eyec,brow,**k): return [('eyes_high-poly',eye(eyec,n),0),('eyebrows_'+brow,texmat('br'+n,f'eyebrows_{brow}.png',None,.8,True,**k),0),('eyelashes_eyelashes01',texmat('la'+n,'eyelashes_eyelashes01.png',None,.8,True),0),('teeth_teeth_base',texmat('te'+n,'teeth_teeth_base.png',None,.3,True),0),('tongue_tongue01',texmat('to'+n,'tongue_tongue01.jpg',None,.4),0)]
def strand_mesh(name,L,r,m,taper=.7,res=2,sides=1):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=sides; cu.resolution_u=res
    for P in L:
        sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(P)-1); n=len(P)
        for i,(b,p) in enumerate(zip(sp.bezier_points,P)): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'; b.radius=1-taper*(i/(n-1))**2
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def rigid(h,o,bone):            # glue an object (rest pose, world coords) to one bone
    g=o.vertex_groups.new(name=bone); g.add(range(len(o.data.vertices)),1,'REPLACE'); m=o.modifiers.new('a','ARMATURE'); m.object=h.rig; o.parent=h.rig; h.objs.append(o); return o
def wcopy(src,dst,h):            # weights from the nearest vertex of another mesh
    from mathutils.kdtree import KDTree
    k=KDTree(len(src.data.vertices)); [k.insert(v.co,i) for i,v in enumerate(src.data.vertices)]; k.balance(); N=[g.name for g in src.vertex_groups]; G={}
    for v in dst.data.vertices:
        for g in src.data.vertices[k.find(v.co)[1]].groups:
            n=N[g.group]
            if n not in G: G[n]=dst.vertex_groups.new(name=n)
            G[n].add([v.index],g.weight,'REPLACE')
    m=dst.modifiers.new('a','ARMATURE'); m.object=h.rig; dst.parent=h.rig; h.objs.append(dst); return dst
def shell(src,name,keep,grow,mat,thick=.004,sm=6):    # a second layer over some clothes: part of the surface, pushed outwards
    b=bmesh.new(); b.from_mesh(src.data); b.normal_update(); bmesh.ops.delete(b,geom=[f for f in b.faces if not all(keep(v.co) for v in f.verts)],context='FACES'); bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0005); b.normal_update()
    for v in b.verts: v.co+=v.normal*grow
    for _ in range(sm): bmesh.ops.smooth_vert(b,verts=[v for v in b.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    [b.verts.layers.deform.remove(l) for l in list(b.verts.layers.deform.values())]; me=bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.clear(); me.materials.append(mat); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def solid(o,t): s=o.modifiers.new('so','SOLIDIFY'); s.thickness=t; s.offset=1; subdiv(o)
def facepts(o,n,R):      # random points on a mesh with normals
    me=o.data; A_=np.array([p.area for p in me.polygons]); ix=R.choices(range(len(A_)),A_,k=n); out=[]
    for i in ix:
        p=me.polygons[i]; v=[me.vertices[j].co for j in p.vertices]; a,b=R.random(),R.random(); q=(v[0]*(1-a)+v[1]*a)*(1-b)+((v[3] if len(v)>3 else v[2])*(1-a)+v[2]*a)*b; out.append((q,p.normal.copy()))
    return out
# ------------------------------------------------ MATEO, 22
def make_mateo():
    v=macro('male','young',dict(caucasian=.45,asian=.30,african=.25),muscle=dict(averagemuscle=.9,maxmuscle=.1),weight=dict(averageweight=.65,minweight=.35),extra={'macro':{'height:maxheight':.25},'chin/chin-prominent-incr':.25,'nose/nose-hump-incr':.25,'nose/nose-scale-vert-incr':.15,'head/head-rectangular':.25,'head/head-fat-decr':.35,'eyes/l-eye-scale-incr':.35,'eyes/r-eye-scale-incr':.35,'mouth/mouth-scale-horiz-incr':.25,'mouth/mouth-lowerlip-volume-incr':.2})
    c='outfit_male_casualsuit03'; n='mateo'; hk=dict(hsv=(.5,.5,.22))
    h=Human(n,v,dict(body=texmat('skin'+n,'skin_young_caucasian_male.jpg',None,.46,sss=.10,tint='E3BFA2',bump=.3)),basics(n,'darkbrown','eyebrow009',**hk)+[('hair_short04',hairm('short04',hsv=(.5,.4,.10)),0),(c,texmat(c+n,'@mateo.png','outfit_male_casualsuit03_normal.jpg',.85,nstr=1.3),1),('shoes_shoes03',proc('rubber','1C241C','2E3A2A',18,.28,.15,.002,coat=.5),1)])
    R=random.Random(4); cap=h.part['hair_short04']; top=max(q.co.z for q in cap.data.vertices); L=[]; hc=Vector(h.J['head____head']); hc.z=top-.10
    zs=sorted(q.co.z for q in cap.data.vertices); lowz=zs[0]
    ey=h.J['eye.L____head'][2]; fy=min(q.co.y for q in cap.data.vertices)
    for q,nn in facepts(cap,2300,R):
        if q.y<fy+.05 and q.z<ey+.055: continue
        o=(q-hc); o.normalize(); low=(q.z-lowz)/(top-lowz); ln=R.uniform(.026,.056)*(0.30+.80*low); d=(o*.75+Vector((R.uniform(-.5,.5),R.uniform(-.5,.5),R.uniform(-.25,.5)))).normalized(); s1=d.orthogonal().normalized(); s2=d.cross(s1); r=R.uniform(.0045,.0085); tn=R.uniform(1.3,2.4); ph=R.uniform(0,6.3); P=[]
        for i in range(9): u=i/8; a=ph+tn*2*math.pi*u; P.append(q-o*.004+d*ln*u+Vector((0,0,-.022*u*u))+(s1*math.cos(a)+s2*math.sin(a))*r*min(1,u*4))
        L.append(P)
    rigid(h,strand_mesh('curls',L,.0015,proc('curlhair','0A0706','1E1410',60,.38,.1),.45,2),'head')
    sh=h.part[c]; bt=shell(sh,'boots',lambda p:p.z<.37,.011,bpy.data.materials['rubber'],sm=3); lo=min(q.co.z for q in bt.data.vertices)
    for q in bt.data.vertices: q.co.z-=.055*max(0,1-(q.co.z-lo)/.10)
    wcopy(sh,bt,h); solid(bt,.006); h.boot=bt
    return h
def hair_braid(h):        # a silver braid over her left shoulder, with a red ribbon
    hd=Vector(h.J['neck01____head']); top=Vector(h.J['head____head']); p=[top+Vector((.015,.118,.045)),top+Vector((.055,.095,-.005)),hd+Vector((.085,.045,.055)),hd+Vector((.108,-.035,.015)),hd+Vector((.108,-.110,-.07)),hd+Vector((.104,-.155,-.18)),hd+Vector((.100,-.172,-.30))]
    def C(u): x=u*(len(p)-1); i=min(int(x),len(p)-2); f=x-i; a,b,c,d=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]; return .5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
    R=random.Random(9); L=[]; n=90
    for k in range(3):
        for j in range(16):
            ra=R.uniform(0,6.28); rr=.0085*math.sqrt(R.random()); P=[]
            for i in range(n+1):
                u=i/n; c=C(u); d=(C(min(1,u+.01))-C(max(0,u-.01))).normalized(); s1=d.cross(Vector((0,1,0) if abs(d.y)<.8 else (1,0,0))).normalized(); s2=d.cross(s1); a=2*math.pi*(u*8.5+k/3); w=1-.35*u; P.append(c+s1*(.0155*math.sin(a)*w)+s2*(.0085*math.sin(2*a)*w)+(s1*math.cos(ra)+s2*math.sin(ra))*rr*w)
            L.append(P)
    e=C(1); L+=[[e,e+Vector((R.uniform(-.008,.008),-.004,-.03)),e+Vector((R.uniform(-.018,.018),R.uniform(-.012,.006),-R.uniform(.05,.08)))] for _ in range(60)]
    o=strand_mesh('braid',L,.0021,proc('silver','8C8C90','D6D6D8',80,.35,.2),.1,1); wcopy(h.part['outfit_female_elegantsuit01'],o,h)
    rb=strand_mesh('ribbon',[[e+Vector((.014*math.cos(a),.012*math.sin(a),.004*i-.004)) for a in [x*.7 for x in range(10)]] for i in range(4)],.003,proc('rib','8E1F1C','B4302A',40),0,2); wcopy(h.part['outfit_female_elegantsuit01'],rb,h)
# ------------------------------------------------ ROSA, about 70
def make_rosa():
    v=macro('female',dict(old=1.0),dict(caucasian=.35,asian=.40,african=.25),weight=dict(averageweight=.8,maxweight=.2),extra={'macro':{'height:minheight':.25},'head/head-age-incr':.85,'mouth/mouth-laugh-lines-in':.7,'eyes/l-eye-bag-incr':.7,'eyes/r-eye-bag-incr':.7,'eyes/l-eye-eyefold-angle-down':.5,'eyes/r-eye-eyefold-angle-down':.5,'nose/nose-hump-incr':.35,'nose/nose-scale-vert-incr':.25,'mouth/mouth-angles-down':.35,'mouth/mouth-upperlip-volume-decr':.5,'cheek/l-cheek-volume-decr':.5,'cheek/r-cheek-volume-decr':.5})
    c='outfit_female_elegantsuit01'; n='rosa'; hk=dict(hsv=(.5,.12,2.2))
    h=Human(n,v,dict(body=texmat('skin'+n,'skin_old_caucasian_female.jpg',None,.50,sss=.08,tint='DDB698',bump=.9)),basics(n,'darkbrown','eyebrow005',hsv=(.5,.2,1.3))+[('hair_rehmanpolanski_hair_bun_brown',hairm('rehmanpolanski_hair_bun_brown',hsv=(.5,.06,2.1)),0),(c,texmat(c+n,'@rosa.png','outfit_female_elegantsuit01_normal.jpg',.9,nstr=1.2),1),('shoes_shoes03',proc('leather','1E130C','3A2416',20,.5,.2),1)])
    o=h.part[c]; co=np.array([q.co[:] for q in o.data.vertices]); wz=h.J['upperleg01.L____head'][2]; gi={g.index:g.name for g in o.vertex_groups}   # longer skirt
    for q in o.data.vertices:
        if q.co.z<wz-.02 and abs(q.co.x)<.34 and not any(gi[g.group].startswith(('lowerarm','wrist','upperarm','finger')) for g in q.groups): d=wz-.02-q.co.z; q.co.z-=d*.72; q.co.x*=1+.20*d; q.co.y*=1+.25*d
    hem=min(q.co.z for q in o.data.vertices); b=bmesh.new(); b.from_mesh(h.body.data); bmesh.ops.delete(b,geom=[q for q in b.verts if hem+.07<q.co.z<wz-.03 and abs(q.co.x)<.27],context='VERTS'); b.to_mesh(h.body.data); b.free()
    hair_braid(h)
    sz=h.J['clavicle.L____tail'][2]; G=proc('shawl','16492E','2F7F4E',45,.95,.9,.004,weave=38)
    nk=h.J['neck01____head']
    ax=abs(h.J['lowerarm01.L____head'][0])
    def keep(p): dx=abs(p.x); f=p.y<nk[1]+.02; return p.z>sz-(.36 if f else .42)+.55*max(0,dx-.10) and p.z<nk[2]+.035 and (not f or dx>.010+.10*max(0,(nk[2]+.02-p.z))) and dx<ax-.02
    w=shell(o,'shawl',keep,.022,G,sm=10); wcopy(o,w,h); h.shawl=w
    b=bmesh.new(); b.from_mesh(w.data); R=random.Random(2); L=[]
    for e in b.edges:
        if e.is_boundary:
            for k in range(4):
                p=e.verts[0].co.lerp(e.verts[1].co,R.random())
                if p.z<nk[2]-.05: l=R.uniform(.045,.075); L.append([p,p+Vector((R.uniform(-.006,.006),R.uniform(-.006,.006),-l*.5)),p+Vector((R.uniform(-.012,.012),R.uniform(-.012,.012),-l))])
    b.free(); fr=strand_mesh('fringe',L,.0022,G,.2,2); wcopy(w,fr,h); solid(w,.006)
    return h
# ------------------------------------------------ EL SILBON
def stretch(v,fac):
    hd={b['name']:v[BM['joints'][b['head']]].mean(0) for b in BM['bones']}; tl={b['name']:v[BM['joints'][b['tail']]].mean(0) for b in BM['bones']}; M={}; T={}; par={b['name']:b.get('parent') for b in BM['bones']}
    def get(n):
        if n in T: return T[n]
        f,g=next((x for k,x in fac.items() if n.startswith(k)),(1,1)); d=tl[n]-hd[n]; L=np.linalg.norm(d); d=d/L if L>1e-6 else np.array([0,1,0]); S=np.eye(3)*g+np.outer(d,d)*(f-g); p=par[n]; nh=get(p)[0]@(hd[n]-get(p)[1])+get(p)[2] if p else hd[n]; T[n]=(S,hd[n],nh); return T[n]
    X=[get(b['name']) for b in BM['bones']]; out=np.zeros_like(v)
    for i in range(NV):
        for b,w in BW[i].items(): S,a,nh=X[b]; out[i]+=w*(S@(v[i]-a)+nh)
    return out
def attach(h,o,bone): return rigid(h,o,bone)
def newobj(name,me,m): me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def blob(name,balls,m,res=.012,smooth=3):        # melted-together ellipsoids (voxel remesh): (centre, radii) 
    b=bmesh.new()
    for c,r,*q in balls: bmesh.ops.create_uvsphere(b,u_segments=20,v_segments=12,radius=1,matrix=Matrix.Translation(c)@(q[0].to_matrix().to_4x4() if q else Matrix.Identity(4))@Matrix.Diagonal((*(r if hasattr(r,'__len__') else (r,)*3),1)))
    me=bpy.data.meshes.new(name); b.to_mesh(me); b.free(); o=newobj(name,me,m); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=res; x=o.modifiers.new('sm','SMOOTH'); x.factor=.6; x.iterations=smooth; bpy.context.view_layer.update(); e=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return newobj(name,e,m)
def capsule(a,b,r1,r2=None,n=7): r2=r2 or r1; a,b=Vector(a),Vector(b); return [(a.lerp(b,i/(n-1)),r1+(r2-r1)*i/(n-1)) for i in range(n)]
def bone_obj(a,b,r,m,name='bone'):
    a,b=Vector(a),Vector(b); d=(b-a).normalized(); s=d.orthogonal().normalized(); n=max(6,int((b-a).length/(r*.9))); return blob(name,[(a.lerp(b,i/n),r*(.78+.35*abs(2*i/n-1)**2)) for i in range(n+1)]+[(q+s*k*r*.85+d*e*r*.3,r*1.25) for q,e in((a,-1),(b,1)) for k in(-1,1)],m,r*.30,3)
def straw_mat():
    m=proc('straw','5E4A26','B99A5A',(22),.8,.5,.004); t=m.node_tree; N=t.nodes.new; L=t.links.new; tc=N('ShaderNodeTexCoord'); w=N('ShaderNodeTexWave'); w.wave_type='RINGS'; w.rings_direction='Z'; w.inputs['Scale'].default_value=36; w.inputs['Distortion'].default_value=.5; L(tc.outputs['Object'],w.inputs['Vector']); b=next(x for x in t.nodes if x.type=='BUMP'); a=N('ShaderNodeMath'); a.operation='ADD'; L(w.outputs[1],a.inputs[0]); L(next(x for x in t.nodes if x.type=='TEX_NOISE').outputs[0],a.inputs[1]); L(a.outputs[0],b.inputs['Height']); b.inputs['Strength'].default_value=.9; b.inputs['Distance'].default_value=.008
    p=t.nodes['Principled BSDF']; mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.6; L(p.inputs['Base Color'].links[0].from_socket,mx.inputs[6]); L(w.outputs[0],mx.inputs[7]); L(mx.outputs[2],p.inputs['Base Color']); return m
def silbon_extras(h,sk):
    R=random.Random(7); body=h.body; co=np.array([q.co[:] for q in body.data.vertices]); eL,eR=Vector(h.J['eye.L____head']),Vector(h.J['eye.R____head']); top=co[:,2].max(); hz=co[co[:,2]>eL.z+.05]; cx,cy=hz[:,0].mean(),(hz[:,1].max()+hz[:,1].min())/2; fy=co[co[:,2]>eL.z-.2][:,1].min()
    at=body.data.attributes.new('dark','FLOAT','POINT')
    for i,c in enumerate(co):
        d=min((Vector(c)-Vector((e.x*1.02,e.y-.02,e.z-.004))).length for e in(eL,eR)); k=math.exp(-(d/.036)**4)*.97; k=max(k,.55*math.exp(-((c[2]-(eL.z-.095))/.045)**2-((abs(c[0])-.068)/.022)**2) if c[1]<cy and c[2]>eL.z-.2 else 0); at.data[i].value=k
    t=sk.node_tree; p=t.nodes['Principled BSDF']; N=t.nodes.new; L=t.links.new; a=N('ShaderNodeAttribute'); a.attribute_name='dark'; x=N('ShaderNodeMix'); x.data_type='RGBA'; L(a.outputs['Fac'],x.inputs[0]); L(p.inputs['Base Color'].links[0].from_socket,x.inputs[6]); x.inputs[7].default_value=hexl('0B0A0C'); L(x.outputs[2],p.inputs['Base Color'])
    # hat
    S=straw_mat(); n=72; prof=[(.02,.235),(.07,.240),(.125,.225),(.150,.17),(.158,.07),(.165,.015),(.20,.0),(.30,-.012),(.42,-.040),(.54,-.085),(.64,-.14)]; b=bmesh.new(); rings=[]; base=Vector((cx,cy,top-.085))
    for r,z in prof: rings.append([b.verts.new((r*1.12*math.cos(2*math.pi*i/n),r*1.18*math.sin(2*math.pi*i/n),z+(.016*math.sin(2*math.pi*i/n*3+r*9)+.012*math.sin(2*math.pi*i/n*5))*(r>.2)*(r/.5))) for i in range(n)])
    for q,w in zip(rings,rings[1:]): [b.faces.new((q[i],q[(i+1)%n],w[(i+1)%n],w[i])) for i in range(n)]
    b.faces.new(rings[0]); me=bpy.data.meshes.new('hat'); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); hat=newobj('hat',me,S); G=[]
    for i in range(700):
        a0=R.uniform(0,6.283); r0=R.uniform(.46,.63); r1=R.uniform(.655,.80); a1=a0+R.uniform(-.09,.09); z=lambda r:-.14*(r/.64)**2.6; G.append([(r0*1.12*math.cos(a0),r0*1.18*math.sin(a0),z(r0)+.008),((r0+r1)/2*1.12*math.cos(a0),(r0+r1)/2*1.18*math.sin(a0),z((r0+r1)/2)+R.uniform(-.006,.014)),(r1*1.12*math.cos(a1),r1*1.18*math.sin(a1),z(r1)-R.uniform(.0,.07))])
    fr=strand_mesh('hatfr',G,.0030,S,.6,2); bd=strand_mesh('band',[[(.166*1.13*math.cos(x*.35),.166*1.19*math.sin(x*.35),.028+.013*j) for x in range(19)] for j in range(4)],.0085,proc('band','1A1210','2C201A',40),0,2)
    for o in(hat,fr,bd): o.data.transform(Matrix.Translation(base)@Euler((.10,0,0)).to_matrix().to_4x4()); solid(o,.008) if o is hat else None; rigid(h,o,'head')
    # thin wet hair
    L_=[]
    for i in range(210):
        a=R.uniform(-.42,math.pi+.42); r=.125; x,y=math.cos(a)*r*.86,math.sin(a)*r*1.08; l=R.uniform(.25,.62); o=Vector((cx,cy,top-.09)); L_.append([o+Vector((x*.9,y*.9,.0)),o+Vector((x*1.10,y*1.10,-.11)),o+Vector((x*1.16+R.uniform(-.02,.02),y*1.16+R.uniform(-.02,.02),-.11-l*.5)),o+Vector((x*1.12+R.uniform(-.05,.05),y*1.15+R.uniform(-.05,.05),-.11-l))])
    rigid(h,strand_mesh('wethair',L_,.0030,proc('wet','0C0B0B','22201E',50,.3,.2),.7,2),'head')
    # the sack of bones
    BU=proc('burlap','3E2F1C','86704A',26,.97,1.0,.006,weave=30); BO=proc('bonem','9A9078','DED6BE',24,.6,.5,.003); z0=h.J['spine01____tail'][2]; y0=co[(co[:,2]<z0)&(co[:,2]>z0-.3)][:,1].max(); c=Vector((.10,y0+.24,z0-.42)); V=lambda *a:c+Vector(a)
    sack=blob('sack',[(V(0,0,-.20),(.29,.25,.33)),(V(.10,.04,-.34),(.22,.19,.20)),(V(-.14,.05,-.30),(.19,.18,.20)),(V(.02,-.02,.10),(.20,.17,.22)),(V(.18,.06,-.12),(.13,.14,.16)),(V(-.17,.07,-.06),(.13,.13,.15)),(V(0,-.06,.30),(.095,.085,.13)),(V(.06,.12,-.18),(.17,.17,.14)),(V(0,-.07,.44),(.15,.12,.05))],BU,.016,4); bs=[bone_obj(V(.03,-.07,.34),V(.20,-.02,.78),.022,BO),bone_obj(V(-.03,-.07,.34),V(-.17,.0,.70),.020,BO),bone_obj(V(0,-.05,.34),V(.02,.06,.84),.024,BO),bone_obj(V(.05,-.04,.36),V(.27,.05,.58),.016,BO)]; rope=strand_mesh('rope',[[V(.10*math.cos(x*.5),-.06+.09*math.sin(x*.5),.34+.008*j) for x in range(14)] for j in range(3)],.010,BU,0,2)
    for o in [sack,rope]+bs: rigid(h,o,'spine01'); 
    h.sack=sack
def make_silbon():
    v=macro('male','old',dict(caucasian=.6,african=.4),muscle='minmuscle',weight='minweight',extra={'macro':{'height:maxheight':.6},'head/head-age-incr':1,'head/head-fat-decr':1,'head/head-scale-vert-incr':.9,'head/head-scale-horiz-decr':.8,'cheek/l-cheek-volume-decr':1,'cheek/r-cheek-volume-decr':1,'cheek/l-cheek-inner-decr':1,'cheek/r-cheek-inner-decr':1,'cheek/l-cheek-bones-incr':1,'cheek/r-cheek-bones-incr':1,'eyes/l-eye-bag-incr':1,'eyes/r-eye-bag-incr':1,'eyes/l-eye-push2-in':1,'eyes/r-eye-push2-in':1,'eyes/l-eye-push1-in':.8,'eyes/r-eye-push1-in':.8,'forehead/forehead-temple-decr':1,'nose/nose-scale-horiz-decr':.5,'nose/nose-hump-incr':.5,'mouth/mouth-scale-horiz-decr':.7,'chin/chin-height-incr':.4,'stomach/stomach-tone-incr':.6})
    v=stretch(v,{'upperarm':(1.55,.72),'lowerarm':(1.75,.70),'wrist':(1.35,.85),'metacarpal':(1.25,.85),'finger':(1.95,.80),'upperleg':(1.50,.66),'lowerleg':(1.55,.68),'foot':(1.15,.8),'spine':(1.12,.80),'neck':(1.45,.72),'clavicle':(1.0,.9)})
    c='outfit_male_casualsuit03'; n='silbon'; lin=texmat(c+n,'@ragged.png','outfit_male_casualsuit03_normal.jpg',.95,nstr=1.4)
    t=lin.node_tree; N=t.nodes.new; Lk=t.links.new; tc=N('ShaderNodeTexCoord'); no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=9; no.inputs['Detail'].default_value=5; Lk(tc.outputs['Object'],no.inputs['Vector']); at=N('ShaderNodeAttribute'); at.attribute_name='hem'; ad=N('ShaderNodeMath'); ad.operation='ADD'; Lk(no.outputs[0],ad.inputs[0]); Lk(at.outputs['Fac'],ad.inputs[1]); gt=N('ShaderNodeMath'); gt.operation='LESS_THAN'; gt.inputs[1].default_value=.66; Lk(ad.outputs[0],gt.inputs[0]); Lk(gt.outputs[0],t.nodes['Principled BSDF'].inputs['Alpha'])
    sk=texmat('skin'+n,'skin_old_caucasian_male.jpg',None,.58,tint='A9B3AE',hsv=(.5,.25,.80),bump=1.8); t=sk.node_tree
    h=Human(n,v,dict(body=sk),[('eyes_high-poly',texmat('eye'+n,'eyes_ice.png',None,.05,True,coat=1,hsv=(.5,.1,1.5)),0)]+basics(n,'ice','eyebrow001')[2:]+[(c,lin,0)],ms=1.30)
    silbon_extras(h,sk)
    o=h.part[c]; gi={g.index:g.name for g in o.vertex_groups}; a=o.data.attributes.new('hem','FLOAT','POINT'); J=h.J
    for i,q in enumerate(o.data.vertices):
        nm=max(q.groups,key=lambda g:g.weight).group; nm=gi[nm]; u=-.12; z=q.co.z
        if nm.startswith('lowerarm'): A0=Vector(J['lowerarm01.L____head']); u=-.12+.50*min(1,(abs(q.co.x)-A0.x)/(J['wrist.L____head'][0]-A0.x)/.75)
        elif nm.startswith('lowerleg'): k0=J['lowerleg01.L____head'][2]; u=-.12+.52*min(1,(k0-z)/(k0*.72))
        a.data[i].value=u
    return h
