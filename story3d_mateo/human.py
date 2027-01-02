# people for Blender from CC0 MakeHuman data: shape, skeleton, face shapes, hair, clothes
import bpy,math,numpy as np
from mathutils import Vector,Matrix,Euler,Quaternion
from mh import *
TG,TI,TDX=targets(); BM,BA=pack('base.pack'); BV=BA['positions'].reshape(-1,3).astype(float); BUV=BA['uvs'].reshape(-1,2); NV=len(BV)
def hexl(h): f=lambda v:(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4); return (*[f(int(h[i:i+2],16)/255) for i in(0,2,4)],1)
def tdelta(n):
    s,c,sc=TG[n][0],TG[n][1],TG[n][2]; d=np.zeros((NV,3)); d[TI[s:s+c]]=TDX[s:s+c]*sc; return d
def conv(v): return np.stack([v[:,0],-v[:,2],v[:,1]],1)*.1
def macro(gender,age,eth,muscle='averagemuscle',weight='averageweight',extra={}):
    """age: dict young/old weights; eth: dict; muscle/weight: names or dicts"""
    v=BV.copy(); D=lambda x:x if isinstance(x,dict) else {x:1}
    for a,wa in D(age).items():
        for e,we in D(eth).items(): v+=wa*we*tdelta(f'macrodetails/{e}-{gender}-{a}')
        for m,wm in D(muscle).items():
            for w,ww in D(weight).items():
                v+=wa*wm*ww*tdelta(f'macrodetails/universal-{gender}-{a}-{m}-{w}')
                for k,wk in extra.get('macro',{}).items(): v+=wa*wm*ww*wk*tdelta(f'macrodetails/{k.split(":")[0]}/{gender}-{a}-{m}-{w}-{k.split(":")[1]}')
    for k,w in extra.items():
        if k!='macro': v+=w*tdelta(k)
    return v
def img(f,data=False):
    i=bpy.data.images.load(A+'textures/'+f,check_existing=True)
    if data: i.colorspace_settings.name='Non-Color'
    return i
def texmat(name,f,normal=None,rough=.6,alpha=False,tint=None,sss=0,coat=0,spec=.5,hsv=None,gam=1,bump=0,nstr=1):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; I=p.inputs; n=t.nodes.new('ShaderNodeTexImage'); n.image=img(f); c=n.outputs[0]
    if hsv: h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value,h.inputs['Saturation'].default_value,h.inputs['Value'].default_value=hsv; t.links.new(c,h.inputs['Color']); c=h.outputs[0]
    if tint: x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=hexl(tint); t.links.new(c,x.inputs[6]); c=x.outputs[2]
    t.links.new(c,I['Base Color']); I['Roughness'].default_value=rough; I['Coat Weight'].default_value=coat; I['Specular IOR Level'].default_value=spec
    if alpha: t.links.new(n.outputs[1],I['Alpha'])
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(1,.35,.2); I['Subsurface Scale'].default_value=.012
    if normal: q=t.nodes.new('ShaderNodeTexImage'); q.image=img(normal,True); nm=t.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=nstr; t.links.new(q.outputs[0],nm.inputs[1]); t.links.new(nm.outputs[0],I['Normal'])
    elif bump: b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.004; t.links.new(n.outputs[0],b.inputs['Height']); t.links.new(b.outputs[0],I['Normal'])
    return m
BW=[dict() for _ in range(NV)]
for i in range(NV):
    for k in range(BA['wOff'][i],BA['wOff'][i+1]): BW[i][int(BA['wBone'][k])]=float(BA['wVal'][k])
for d in BW:
    q=sum(d.values()) or 1
    for k in d: d[k]/=q
UNITS=[k for k in TG if k.startswith('expression/units/caucasian/')]; UD={k.split('/')[-1]:tdelta(k) for k in UNITS}
def mesh(name,co,faces,uvf,uv,mat,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(c) for c in co],[],faces); l=me.uv_layers.new(name='uv'); l.data.foreach_set('uv',uv[np.array(uvf).ravel()].astype(np.float32).ravel()); me.materials.append(mat)
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def subdiv(o,l=1): m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=l
class Human:
    def __init__(s,name,v,mats,parts,ms=1.0,bonefix=None,units=True):
        """v: shaped vertices (MakeHuman space); mats: dict body/eyes; parts: list of (pack file, material, deletes skin?)"""
        s.name=name; s.v=v; lo=v[:13380,1].min(); off=np.array([0,-lo,0]); s.off=off; P=conv(v+off)*ms; s.ms=ms; s.objs=[]; s.keyed=[]
        ar=bpy.data.armatures.new(name); s.rig=r=bpy.data.objects.new(name+'_rig',ar); bpy.context.scene.collection.objects.link(r); bpy.context.view_layer.objects.active=r; bpy.ops.object.mode_set(mode='EDIT'); J={k:P[ix].mean(0) for k,ix in BM['joints'].items()}; s.J=J
        for b in BM['bones']:
            e=ar.edit_bones.new(b['name']); h,t=Vector(J[b['head']]),Vector(J[b['tail']]); 
            if (t-h).length<1e-4: t=h+Vector((0,0,.01))
            e.head=h; e.tail=t
        for b in BM['bones']:
            if b.get('parent'): ar.edit_bones[b['name']].parent=ar.edit_bones[b['parent']]
        # bend axis X of every limb bone = side axis, so that rotating around X bends the knee / elbow / finger
        for e in ar.edit_bones: e.align_roll(Vector((0,-1,0)) if abs((e.tail-e.head).normalized().y)<.9 else Vector((0,0,1)))
        bpy.ops.object.mode_set(mode='OBJECT')
        for b in r.pose.bones: b.rotation_mode='QUATERNION'
        dele=set(); s.P=P
        for f,m,d in parts:
            if d: dele|=set(pack('proxies/'+f+'.pack')[1]['deleteVerts'].tolist())
        F=BA['faceVerts'].reshape(-1,4); U=BA['faceUVs'].reshape(-1,4); keep=[i for i in range(len(F)) if not any(int(x) in dele for x in F[i])]
        uq=np.unique(F[keep]); mp={int(k):i for i,k in enumerate(uq)}; s.body=s._obj('body',P[uq],[[mp[int(x)] for x in F[i]] for i in keep],U[keep],BUV,mats['body'],[BW[i] for i in uq],{k:conv(d[uq])*ms for k,d in UD.items()} if units else None); subdiv(s.body)
        s.part={}
        for f,m,d in parts: s.part[f]=s.proxy(f,m)
    def _obj(s,n,co,fa,uf,uv,mat,W,keys=None):
        o=mesh(s.name+'_'+n,co,fa,uf,uv,mat); g={}
        for i,w in enumerate(W):
            for b,x in w.items():
                if b not in g: g[b]=o.vertex_groups.new(name=BM['bones'][b]['name'])
                g[b].add([i],x,'REPLACE')
        m=o.modifiers.new('a','ARMATURE'); m.object=s.rig; o.parent=s.rig; s.objs.append(o)
        if keys:
            o.shape_key_add(name='Basis'); c=np.asarray(co)
            for k,d in keys.items():
                if np.abs(d).max()<2e-5: continue
                sk=o.shape_key_add(name=k); sk.data.foreach_set('co',(c+d).astype(np.float32).ravel()); sk.slider_max=1.5; sk.slider_min=-1
            s.keyed.append(o)
        return o
    def proxy(s,f,mat,grow=0):
        m,a=pack('proxies/'+f+'.pack'); n=m['vertexCount']; R=a['refs'].reshape(n,3); W=a['weights'].reshape(n,3); O=a['offsets'].reshape(n,3); sc=np.array([abs(s.v[m['scale'][k][0],k]-s.v[m['scale'][k][1],k])/m['scale'][k][2] for k in range(3)])
        co=conv((s.v[R]*W[:,:,None]).sum(1)+O*sc+s.off)*s.ms; fs=a['faceSizes']; fv=a['faceVerts']; fu=a['faceUVs']; fa=[];uf=[];k=0
        for q in map(int,fs): fa.append([int(x) for x in fv[k:k+q]]); uf.append(fu[k:k+q]); k+=q
        fa=[x[:3] if len(x)==4 and x[3]==x[0] else x for x in fa]; uf=[u[:len(x)] for x,u in zip(fa,uf)]
        WW=[]
        for i in range(n):
            d={}
            for r,w in zip(R[i],W[i]):
                for b,x in BW[r].items(): d[b]=d.get(b,0)+max(0,w)*x
            t=sum(d.values()) or 1; WW.append({b:x/t for b,x in d.items() if x/t>.004})
        face=m['kind'] in('eyelashes','eyebrows','teeth','tongue'); keys={k:conv((d[R]*W[:,:,None]).sum(1))*s.ms for k,d in UD.items()} if face else None
        me=bpy.data.meshes
        o=s._obj(f,co,fa,np.concatenate([np.asarray(u) for u in uf]),a['uvs'].reshape(-1,2),mat,WW,keys); 
        if m['kind'] in('outfit','shoes'): subdiv(o)
        return o
    def face(s,**k):
        kk={a.replace('_','-'):b for a,b in k.items()}
        for o in s.keyed:
            for q in o.data.shape_keys.key_blocks[1:]: q.value=kk.get(q.name,0)
    def b(s,n): return s.rig.pose.bones[n]
    def reset(s):
        for b in s.rig.pose.bones: b.rotation_quaternion=(1,0,0,0); b.location=(0,0,0); b.scale=(1,1,1)
    def turn(s,n,ax,deg):           # rotate a bone around a WORLD-ish axis given in rig space (rest pose)
        b=s.b(n); q=Quaternion(Vector(ax),math.radians(deg)); R=b.bone.matrix_local.to_quaternion(); b.rotation_quaternion=(R.inverted()@q@R)@b.rotation_quaternion
