# Canela: a ginger dog with one floppy ear and a blue bandana
from chars import *
class Dog:
    def __init__(h,name='canela'):
        h.objs=[]; V=Vector; R=random.Random(3)
        B=dict(root=((0,.20,.46),(0,.05,.46),None),chest=((0,.05,.46),(0,-.20,.45),'root'),neck=((0,-.24,.47),(0,-.35,.575),'chest'),head=((0,-.37,.59),(0,-.52,.62),'neck'),jaw=((0,-.425,.595),(0,-.565,.578),'head'),earL=((.048,-.40,.690),(.075,-.385,.775),'head'),earR=((-.048,-.40,.690),(-.085,-.395,.735),'head'),earR2=((-.085,-.395,.735),(-.105,-.43,.685),'earR'),tail1=((0,.31,.475),(0,.40,.54),'root'),tail2=((0,.40,.54),(0,.45,.64),'tail1'),tail3=((0,.45,.64),(0,.43,.74),'tail2'))
        for n,m in(('L',1),('R',-1)): B.update({'fu'+n:((m*.072,-.17,.38),(m*.076,-.145,.255),'chest'),'fl'+n:((m*.076,-.145,.255),(m*.076,-.175,.09),'fu'+n),'fp'+n:((m*.076,-.175,.09),(m*.076,-.235,.03),'fl'+n),'hu'+n:((m*.075,.215,.42),(m*.085,.145,.25),'root'),'hl'+n:((m*.085,.145,.25),(m*.082,.275,.135),'hu'+n),'hh'+n:((m*.082,.275,.135),(m*.082,.245,.05),'hl'+n),'hp'+n:((m*.082,.245,.05),(m*.082,.18,.025),'hh'+n)})
        ar=bpy.data.armatures.new(name); h.rig=r=bpy.data.objects.new(name+'_rig',ar); bpy.context.scene.collection.objects.link(r); bpy.context.view_layer.objects.active=r; bpy.ops.object.mode_set(mode='EDIT')
        for k,(a,b,p) in B.items(): e=ar.edit_bones.new(k); e.head=a; e.tail=b
        for k,(a,b,p) in B.items():
            if p: ar.edit_bones[k].parent=ar.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT'); [setattr(b,'rotation_mode','QUATERNION') for b in r.pose.bones]; h.B=B
        P=[(V((0,-.165,.425)),(.100,.145,.128)),(V((0,-.02,.445)),(.092,.17,.108)),(V((0,.10,.455)),(.078,.15,.092)),(V((0,.215,.445)),(.088,.115,.108)),(V((0,-.245,.44)),(.075,.075,.105))]+capsule((0,-.24,.475),(0,-.365,.595),.080,.060,8)
        P+=[(V((0,-.405,.640)),(.068,.080,.062)),(V((0,-.445,.652)),(.050,.055,.046)),(V((0,-.375,.625)),(.066,.055,.062))]+[(V((m*.036,-.43,.618)),(.032,.045,.032)) for m in(-1,1)]+[(V((m*.030,-.458,.668)),(.020,.022,.015)) for m in(-1,1)]
        P+=[(a,(r_*1.05,r_*1.1,r_*.82)) for a,r_ in capsule((0,-.475,.626),(0,-.575,.612),.039,.027,8)]+[(V((m*.013,-.560,.600)),(.018,.026,.017)) for m in(-1,1)]
        for n,m in(('L',1),('R',-1)):
            q=lambda k,i:V(B[k+n][i]); P+=[(V((m*.070,-.185,.385)),(.045,.070,.085)),(V((m*.072,.205,.375)),(.052,.085,.105))]+capsule(q('fu',0),q('fu',1),.045,.030)+capsule(q('fl',0),q('fl',1),.029,.019,9)+capsule(q('fp',0),(m*.076,-.20,.04),.020,.023)+[(V((m*.076,-.215,.022)),(.027,.038,.021))]+[(V((m*.076+dx,-.245,.017)),(.0115,.016,.0145)) for dx in(-.018,-.006,.006,.018)]
            P+=capsule(q('hu',0),q('hu',1),.065,.038)+capsule(q('hl',0),q('hl',1),.035,.019,9)+capsule(q('hh',0),q('hh',1),.0185,.018)+[(V((m*.082,.215,.022)),(.026,.040,.021))]+[(V((m*.082+dx,.180,.017)),(.0115,.016,.0145)) for dx in(-.018,-.006,.006,.018)]
        P+=capsule(B['tail1'][0],B['tail1'][1],.030,.023)+capsule(B['tail2'][0],B['tail2'][1],.022,.018)+capsule(B['tail3'][0],B['tail3'][1],.018,.010)
        m=bpy.data.materials.new('fur'); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='c'; t.links.new(a.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.55; p.inputs['Specular IOR Level'].default_value=.3; h.fm=m
        G=np.array(hexl('B5642A')[:3]); D=np.array(hexl('7E3D18')[:3]); C=np.array(hexl('EBD3AC')[:3])
        def colour(c):        # ginger back, cream chest, belly, muzzle and paws
            x,y,z=c; n=.5+.5*math.sin(x*31+2*math.sin(y*17))*math.sin(z*27+y*13); g=G*(1-.35*n)+D*.35*n; b=(z-.36)*9 if -.15<y<.25 and z>.25 else 1; k=max(0,1-max(0,z-.05)/.07)
            if y<-.20 and z<.52: k=max(k,min(1,(.06-abs(x))*30)*min(1,(-.18-y)*12)*(1 if z>.3 else 0))
            if y<-.47: k=max(k,min(1,(-.47-y)*16)*(1 if z<.625 else .25))
            if z>.3 and abs(x)<.055: k=max(k,min(1,max(0,-b+.2)))
            if y>.40 and z>.68: k=1
            return g*(1-k)+C*k
        def paint(o,f=1): a=o.data.attributes.new('c','FLOAT_COLOR','POINT'); [setattr(a.data[i],'color',(*(colour(v.co)*f),1)) for i,v in enumerate(o.data.vertices)]
        def seg(p,a,b): a,b=V(a),V(b); u=max(0,min(1,(p-a).dot(b-a)/(b-a).length_squared)); return (p-a-(b-a)*u).length
        def bind(o,only=None):
            gs={}; cand=[k for k in B if (k in only if only else k not in('jaw','earL','earR','earR2'))]
            for v in o.data.vertices:
                dd=[]
                for k in cand:
                    if k[-1] in 'LR' and k[:2] in('fu','fl','fp','hu','hl','hh','hp') and (v.co.x>0)!=(k[-1]=='L'): continue
                    a_,b_,_=B[k]; rad={'root':.085,'chest':.10,'neck':.06,'head':.06,'fu':.035,'hu':.05}.get(k if k in('root','chest','neck','head') else k[:2],.015); dd.append((max(0,seg(v.co,a_,b_)-rad)+.004,k))
                dd.sort(); d0=dd[0][0]; W=[(k,(d0/d)**4) for d,k in dd[:3]]; s=sum(w for _,w in W)
                for k,w in W:
                    if w/s>.02:
                        if k not in gs: gs[k]=o.vertex_groups.new(name=k)
                        gs[k].add([v.index],w/s,'REPLACE')
            md=o.modifiers.new('a','ARMATURE'); md.object=r; o.parent=r; h.objs.append(o)
        body=blob('dogbody',P,m,.0085,3); paint(body,.8); bind(body)
        jaw=blob('dogjaw',[(a_,(r_*1.0,r_*1.1,r_*.55)) for a_,r_ in capsule((0,-.455,.592),(0,-.548,.583),.029,.018,7)],m,.005,2); paint(jaw,.9); rig1=lambda o,b:(o.vertex_groups.new(name=b).add(range(len(o.data.vertices)),1,'REPLACE'),setattr(o.modifiers.new('a','ARMATURE'),'object',r),setattr(o,'parent',r),h.objs.append(o)); rig1(jaw,'jaw')
        bl=proc('nose','060505','1A1414',160,.28,.5,.001,coat=.6); rig1(blob('nose',[(V((0,-.602,.626)),(.0165,.012,.0125)),(V((0,-.598,.617)),(.008,.010,.010))],bl,.003,2),'head')
        pk=proc('tongued','B0454A','D06A6A',60,.35,.2); tg=blob('dogtongue',[(V((0,-.48-.012*i,.594-.0006*i)),(.015,.012,.0045)) for i in range(7)],pk,.003,1); rig1(tg,'jaw')
        W=proc('tooth','E8E0CC','F6F0E0',40,.3,.1)
        for z,d,b in((.600,-1,'head'),(.588,1,'jaw')):
            L=[[V((sx*.0165,-.565 if d<0 else -.545,z)),V((sx*.0165,-.566 if d<0 else -.546,z+d*.014))] for sx in(-1,1)]; o=strand_mesh('teeth',[[a_,(a_+b_)/2,b_] for a_,b_ in L],.0035,W,.9,2); rig1(o,b)
        ey=bpy.data.materials.new('dogeye'); ey.use_nodes=True; q=ey.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=hexl('2A1206'); q.inputs['Roughness'].default_value=.05; q.inputs['Coat Weight'].default_value=1
        for mm in(-1,1): rig1(blob('eye',[(V((mm*.034,-.474,.654)),.0125)],ey,.002,1),'head'); rig1(blob('lid',[(V((mm*.0345,-.4725,.6605)),(.0165,.0125,.0062))],bl,.0025,1),'head')
        def ear(pts,wd,nm,bones):          # a thin curved leaf
            b=bmesh.new(); rows=[]; n=10
            for i in range(n+1):
                u=i/n; x=u*(len(pts)-1); k=min(int(x),len(pts)-2); c=V(pts[k]).lerp(V(pts[k+1]),x-k); w=wd*(1-u**2.4)**.5*(.75+.6*u*(1-u)*2)+.001; rows.append([b.verts.new(c+V((j/4*w,-.35*w*(1-(j/4)**2)*-1,0))) for j in range(-4,5)])
            for a_,b_ in zip(rows,rows[1:]): [b.faces.new((a_[i],a_[i+1],b_[i+1],b_[i])) for i in range(8)]
            me=bpy.data.meshes.new(nm); b.to_mesh(me); b.free(); o=newobj(nm,me,m); paint(o,.75); bind(o,bones); solid(o,.006); return o
        e1=ear([(.046,-.395,.672),(.058,-.398,.72),(.067,-.400,.775)],.030,'earL',['earL','head']); e2=ear([(-.046,-.395,.672),(-.066,-.398,.722),(-.088,-.412,.732),(-.100,-.440,.700),(-.100,-.455,.660)],.031,'earR',['head','earR','earR2'])
        # fur: short hairs lying along the body
        for src,N,ln in((body,62000,1),(jaw,2200,.5),(e1,4500,.6),(e2,4500,.6)):
            H=[]; cs=[]
            for c,n in facepts(src,N,R):
                if (c-V((.034,-.474,.654))).length<.019 or (c-V((-.034,-.474,.654))).length<.019 or c.y<-.590: continue
                hd=c.y<-.37 and c.z>.56; fl=V((0,1,-.25)) if c.z>.30 else V((0,.15,-1)); fl=V((c.x*2,1,.15)) if hd else fl
                if c.y>.33 and c.z>.45: fl=V((0,.45,1)) 
                l=ln*(.010 if hd else .019); l*=.6 if c.z<.2 else 1; l*=1.9 if (c.y>.33 and c.z>.45) else 1; l*=1.5 if (c.y<-.2 and c.y>-.36) else 1; l*=R.uniform(.7,1.3)
                tt=fl-n*fl.dot(n); tt=(tt.normalized() if tt.length>.05 else n)+V((R.uniform(-.25,.25),R.uniform(-.25,.25),R.uniform(-.25,.25))); n=n if src in(body,jaw) else n*R.choice((-1,1)); H.append([c-n*.001,c+tt*l*.5+n*l*.22,c+tt*l+n*l*.13]); cs.append(c)
            f=furmesh('fur_'+src.name,H,.00050,m); at=f.data.attributes.new('c','FLOAT_COLOR','POINT'); k=len(f.data.vertices)//len(H); arr=np.ones((len(f.data.vertices),4))
            for i,c in enumerate(cs): arr[i*k:(i+1)*k,:3]=colour(c)*R.uniform(.72,1.22)
            at.data.foreach_set('color',arr.astype(np.float32).ravel()); fastcopy(src,f,cs,k,h)
        # bandana
        bm=proc('bandana','1D4FA0','2C6CC8',30,.85,.5,.002,weave=90); b=bmesh.new(); rows=[]; ax=(V(B['neck'][1])-V(B['neck'][0])).normalized(); c0=V((0,-.268,.497)); u1=V((1,0,0)); u2=ax.cross(u1).normalized(); n=40
        for j,(o_,r_) in enumerate(((.020,.082),(.004,.093),(-.014,.099),(-.030,.097))): rows.append([b.verts.new(c0+ax*(o_+.004*math.sin(i*1.3+j))+(u1*math.cos(2*math.pi*i/n)*1.0+u2*math.sin(2*math.pi*i/n)*1.12)*(r_+.003*math.sin(i*2.1+j*2))) for i in range(n)])
        for a_,b_ in zip(rows,rows[1:]): [b.faces.new((a_[i],a_[(i+1)%n],b_[(i+1)%n],b_[i])) for i in range(n)]
        low=min(rows[-1],key=lambda v:v.co.y); tr=[]; 
        for i in range(8): w=.088*(1-i/7)+.002; z=low.co.z+.030-.020*i; y=-.345-.006*math.sin(i*.55)-.0+.0045*i*(i>3); tr.append([b.verts.new((w*j/4,y+.045*(j/4)**2*(w/.088)+.004*math.sin(j*1.9+i),z)) for j in range(-4,5)])
        for a_,b_ in zip(tr,tr[1:]): [b.faces.new((a_[i],a_[i+1],b_[i+1],b_[i])) for i in range(8)]
        me=bpy.data.meshes.new('bandana'); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); o=newobj('bandana',me,bm); bind(o,['neck','chest']); solid(o,.004)
    b=Human.b; reset=Human.reset; turn=Human.turn
def _n():0
def furmesh(name,H,r,m):      # many tiny 3-sided hairs, built fast
    H=np.array([[tuple(p) for p in h] for h in H]); n=len(H); d=H[:,2]-H[:,0]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; s1=np.cross(d,[.3,.5,.81]); s1/=np.linalg.norm(s1,axis=1)[:,None]+1e-9; s2=np.cross(d,s1); R_=[]
    for j,w in((0,1),(1,.8)): R_+=[H[:,j]+(s1*math.cos(a)+s2*math.sin(a))*r*w for a in(0,2.094,4.189)]
    V=np.stack(R_+[H[:,2]],1).reshape(-1,3); F=[]
    for a,b in((0,1),(1,2),(2,0)): F+=[(a,b,b+3),(a,b+3,a+3),(a+3,b+3,6)]
    F=(np.array(F)[None]+np.arange(n)[:,None,None]*7).reshape(-1,3); me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32)); me.update(calc_edges=True); return newobj(name,me,m)
def fastcopy(src,o,cs,k,h):
    from mathutils.kdtree import KDTree
    t=KDTree(len(src.data.vertices)); [t.insert(v.co,i) for i,v in enumerate(src.data.vertices)]; t.balance(); N=[g.name for g in src.vertex_groups]; G={x:o.vertex_groups.new(name=x) for x in N}
    for i,c in enumerate(cs):
        for g in src.data.vertices[t.find(c)[1]].groups: G[N[g.group]].add(list(range(i*k,i*k+k)),g.weight,'REPLACE')
    m=o.modifiers.new('a','ARMATURE'); m.object=h.rig; o.parent=h.rig; h.objs.append(o)
