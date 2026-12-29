"""Porcelain Studio: Blender toolkit for glazed-porcelain figurine animation.
Characters = CC0 Quaternius mannequin + porcelain glaze + painted face parts; animation = CC0 Universal Animation Library actions + keyed overrides."""
import bpy, math, mathutils, os
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UAL=os.path.join(ROOT,'assets/ual/glTF/AnimationLibrary_Godot_Standard.gltf')

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------- materials ----------------
def glaze(name, base, pattern=None, rough=0.08, coat=1.0):
    """pattern: None | ('dots'|'floral'|'stripes', color2, scale)"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(*base,1)
    b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=0.03
    b.inputs['Subsurface Weight'].default_value=0.12; b.inputs['Subsurface Radius'].default_value=(0.4,0.3,0.25)
    b.inputs['Subsurface Scale'].default_value=0.02
    if pattern:
        kind,c2,sc=pattern
        tc=N.new('ShaderNodeTexCoord'); mix=N.new('ShaderNodeMix'); mix.data_type='RGBA'
        mix.inputs['A'].default_value=(*base,1); mix.inputs['B'].default_value=(*c2,1)
        ramp=N.new('ShaderNodeValToRGB')
        if kind=='floral':
            v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=sc
            w=N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=sc*0.6; w.wave_profile='SIN'
            L.new(tc.outputs['Object'],v.inputs['Vector']); L.new(tc.outputs['Object'],w.inputs['Vector'])
            mt=N.new('ShaderNodeMath'); mt.operation='MULTIPLY'
            L.new(v.outputs['Distance'],mt.inputs[0]); L.new(w.outputs['Fac'],mt.inputs[1])
            L.new(mt.outputs[0],ramp.inputs['Fac'])
            ramp.color_ramp.elements[0].position=0.03; ramp.color_ramp.elements[1].position=0.06
            ramp.color_ramp.elements[0].color=(1,1,1,1); ramp.color_ramp.elements[1].color=(0,0,0,1)
        elif kind=='dots':
            v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=sc
            L.new(tc.outputs['Object'],v.inputs['Vector']); L.new(v.outputs['Distance'],ramp.inputs['Fac'])
            ramp.color_ramp.elements[0].position=0.18; ramp.color_ramp.elements[1].position=0.2
            ramp.color_ramp.elements[0].color=(1,1,1,1); ramp.color_ramp.elements[1].color=(0,0,0,1)
        else:
            w=N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=sc; w.bands_direction='Z'
            L.new(tc.outputs['Object'],w.inputs['Vector']); L.new(w.outputs['Fac'],ramp.inputs['Fac'])
            ramp.color_ramp.elements[0].position=0.85; ramp.color_ramp.elements[1].position=0.9
            ramp.color_ramp.elements[0].color=(0,0,0,1); ramp.color_ramp.elements[1].color=(1,1,1,1)
        L.new(ramp.outputs['Color'],mix.inputs['Factor']); L.new(mix.outputs['Result'],b.inputs['Base Color'])
    return m

IVORY=(0.93,0.86,0.76); COBALT=(0.04,0.10,0.55); WHITE=(0.94,0.94,0.92); GOLD=(0.95,0.68,0.2)
BLACK=(0.01,0.01,0.012); PURPLE=(0.28,0.12,0.42); RED=(0.6,0.08,0.06); ORANGE=(0.75,0.28,0.06)

# ---------------- character ----------------
def load_ual():
    """import a fresh copy of the CC0 mannequin + its 46 actions; returns rig, mesh, {action_name: action}"""
    before=set(bpy.data.objects); acts_before=set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=UAL)
    new=[o for o in bpy.data.objects if o not in before]
    rig=[o for o in new if o.type=='ARMATURE'][0]
    mesh=[o for o in new if o.type=='MESH' and o.name.startswith('Mannequin')][0]
    for o in new:
        if o not in (rig,mesh): bpy.data.objects.remove(o)
    ad=rig.animation_data
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    ad.action=None
    acts={}
    for a in bpy.data.actions:
        if a not in acts_before:
            base=a.name.split('_Rig')[0]; acts[base]=a
    return rig,mesh,acts

def A(name): return bpy.data.actions[name+'_Rig'] if name+'_Rig' in bpy.data.actions else bpy.data.actions[name]

def strip_scale_curves():
    for a in bpy.data.actions:
        for fc in list(a.fcurves):
            if fc.data_path.endswith('scale'): a.fcurves.remove(fc)

def head_frame(rig,mesh):
    """world-space head centre, radius, forward dir at current pose"""
    dg=bpy.context.evaluated_depsgraph_get(); me=mesh.evaluated_get(dg).to_mesh()
    gi=mesh.vertex_groups['DEF-head'].index
    pts=[]
    for v in mesh.data.vertices:
        for g in v.groups:
            if g.group==gi and g.weight>0.6: pts.append(mesh.matrix_world@me.vertices[v.index].co)
    mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts)))
    mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
    return (mn+mx)/2,(mx-mn)/2

def assign_regions(mesh, mat_body, mat_skin, mat_feet=None):
    mesh.data.materials.clear(); mesh.data.materials.append(mat_body); mesh.data.materials.append(mat_skin)
    if mat_feet: mesh.data.materials.append(mat_feet)
    names={g.index:g.name for g in mesh.vertex_groups}
    skin=lambda n: any(k in n for k in ('head','neck','hand','f_','thumb'))
    feet=lambda n: any(k in n for k in ('foot','toe'))
    vreg=[]
    for v in mesh.data.vertices:
        best=max(v.groups,key=lambda g:g.weight) if len(v.groups) else None
        n=names[best.group] if best else ''
        vreg.append(1 if skin(n) else (2 if (mat_feet and feet(n)) else 0))
    for p in mesh.data.polygons:
        r=[vreg[i] for i in p.vertices]; p.material_index=max(set(r),key=r.count)
    mesh.data.polygons.foreach_set('use_smooth',[True]*len(mesh.data.polygons))
    pass  # no subsurf: Cycles CPU OOM with several characters

def add_part(name, prim, loc, scale, mat, rig, bone, rot=(0,0,0)):
    if prim=='sphere': bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc)
    elif prim=='cyl': bpy.ops.mesh.primitive_cylinder_add(vertices=32,location=loc)
    elif prim=='cone': bpy.ops.mesh.primitive_cone_add(vertices=32,location=loc)
    elif prim=='torus': bpy.ops.mesh.primitive_torus_add(location=loc,major_radius=1,minor_radius=0.25)
    o=bpy.context.object; o.name=name; o.scale=scale; o.rotation_euler=rot
    bpy.ops.object.shade_smooth(); o.data.materials.append(mat)
    m=o.matrix_world.copy(); o.parent=rig; o.parent_type='BONE'; o.parent_bone=bone
    bpy.context.view_layer.update(); o.matrix_world=m
    return o

def crack_glaze(name, base):
    """porcelain with hairline cracks; node 'crackmix' Factor 0=dark cracks, 1=glowing gold kintsugi"""
    m=glaze(name,base,rough=0.12); N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord'); v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=9
    ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=6; L.new(tc.outputs['Object'],ns.inputs['Vector'])
    mx=N.new('ShaderNodeVectorMath'); mx.operation='ADD'; L.new(tc.outputs['Object'],mx.inputs[0]); L.new(ns.outputs['Color'],mx.inputs[1])
    L.new(mx.outputs[0],v.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=0.0; r.color_ramp.elements[1].position=0.035
    r.color_ramp.elements[0].color=(1,1,1,1); r.color_ramp.elements[1].color=(0,0,0,1); L.new(v.outputs['Distance'],r.inputs['Fac'])
    crack_col=N.new('ShaderNodeMix'); crack_col.data_type='RGBA'; crack_col.name='crackmix'
    crack_col.inputs['A'].default_value=(0.18,0.14,0.12,1); crack_col.inputs['B'].default_value=(1.0,0.62,0.08,1); crack_col.inputs['Factor'].default_value=0
    col=N.new('ShaderNodeMix'); col.data_type='RGBA'; col.inputs['A'].default_value=(*base,1)
    L.new(r.outputs['Color'],col.inputs['Factor']); L.new(crack_col.outputs['Result'],col.inputs['B']); L.new(col.outputs['Result'],b.inputs['Base Color'])
    em=N.new('ShaderNodeMath'); em.operation='MULTIPLY'; L.new(r.outputs['Color'],em.inputs[0]); em.name='glow'; em.inputs[1].default_value=0
    L.new(crack_col.outputs['Result'],b.inputs['Emission Color']); L.new(em.outputs[0],b.inputs['Emission Strength'])
    return m

def torso(name, rig, r_low, r_top, mat):
    """one smooth egg-shaped porcelain torso from the hips to the neck, on spine.002"""
    W=rig.matrix_world; B=rig.data.bones
    h=W@B['DEF-spine.001'].head_local; t=W@B['DEF-spine.003'].tail_local; d=t-h; L=d.length*1.12
    c=h+d*0.5
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=c); o=bpy.context.object; o.name=name
    for v in o.data.vertices:
        z=v.co.z; k=r_low+(r_top-r_low)*((z+1)/2)**1.6; v.co.x*=k; v.co.y*=k*0.85; v.co.z*=L/2
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); bpy.ops.object.shade_smooth(); o.data.materials.append(mat)
    bpy.context.view_layer.update(); m=o.matrix_world.copy(); o.parent=rig; o.parent_type='BONE'; o.parent_bone='DEF-spine.002'; bpy.context.view_layer.update(); o.matrix_world=m
    return o

def seg(name, rig, bone, r0, r1, mat, ext=0.0):
    """porcelain capsule along a bone (rest pose), rigidly parented to it"""
    bb=rig.data.bones[bone]; W=rig.matrix_world
    h=W@bb.head_local; t=W@bb.tail_local; d=t-h; L=d.length
    h=h-d.normalized()*ext; t=t+d.normalized()*ext; L=(t-h).length
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=(h+t)/2)
    o=bpy.context.object; o.name=name
    # taper: scale verts by z
    for v in o.data.vertices:
        z=v.co.z; k=r0+(r1-r0)*(z+1)/2; v.co.x*=k; v.co.y*=k; v.co.z*=L/2
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    bpy.ops.object.shade_smooth(); o.data.materials.append(mat)
    bpy.context.view_layer.update(); m=o.matrix_world.copy()
    o.parent=rig; o.parent_type='BONE'; o.parent_bone=bone; bpy.context.view_layer.update(); o.matrix_world=m
    return o

class Character:
    """Jointed porcelain figurine: rigid glazed pieces on the CC0 mannequin skeleton (mannequin mesh hidden)."""
    def __init__(self, name, robe, cracks=False, skin=IVORY, hair='cap', beard=False, mustache=False, head_r=0.17, belly=0.0, height=1.0, x=0, y=0, rotz=0, shoes=BLACK, sash=None, hair_color=BLACK, robe_len=0.92):
        self.rig,self.mesh,self.acts=load_ual(); self.rig.name=name; self.name=name
        self.mesh.hide_render=True; self.mesh.hide_viewport=True
        self.rig.scale=(height,)*3; self.rig.location=(x,y,0); self.rig.rotation_euler=(0,0,rotz)
        bpy.context.view_layer.update()
        rig=self.rig; H=height
        skinm=crack_glaze(name+'_skin',skin) if cracks else glaze(name+'_skin',skin,rough=0.12); self.skinm=skinm; shoem=glaze(name+'_shoe',shoes,rough=0.06)
        W=rig.matrix_world; B=rig.data.bones
        P=lambda bn,attr='head_local': W@getattr(B[bn],attr)
        bw=1+belly*4
        # torso pieces
        tor=torso(name+'_torso',rig,0.165*bw,0.12,robe)
        seg(name+'_neck',rig,'DEF-neck',0.05,0.05,skinm,ext=0.02)
        # long robe skirt: cone from waist to ground, parented to hips
        hip=P('DEF-hips'); top=hip.z+0.10*H; bot=0.10*H
        bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=0.25*bw*H,radius2=0.155*bw*H,depth=(top-bot),location=(hip.x,hip.y,(top+bot)/2))
        sk=bpy.context.object; sk.name=name+'_skirt'; sk.data.materials.append(robe)
        bev=sk.modifiers.new('b','BEVEL'); bev.width=0.02; bev.segments=3
        bpy.ops.object.shade_smooth(); m=sk.matrix_world.copy(); sk.parent=rig; sk.parent_type='BONE'; sk.parent_bone='DEF-hips'; bpy.context.view_layer.update(); sk.matrix_world=m
        self.skirt=sk
        # arms: sleeves + hands
        for sd in ('L','R'):
            seg(name+'_shoulder'+sd,rig,'DEF-shoulder.'+sd,0.055,0.062,robe,ext=0.0)
            seg(name+'_upper'+sd,rig,'DEF-upper_arm.'+sd,0.075,0.07,robe,ext=0.02)
            seg(name+'_fore'+sd,rig,'DEF-forearm.'+sd,0.07,0.085,robe,ext=0.01)
            seg(name+'_hand'+sd,rig,'DEF-hand.'+sd,0.05,0.045,skinm,ext=0.01)
            for f in ('f_index','f_middle','f_ring','f_pinky'):
                seg(name+'_'+f+sd,rig,'DEF-'+f+'.01.'+sd,0.018,0.016,skinm,ext=0.035)
            seg(name+'_thumb'+sd,rig,'DEF-thumb.01.'+sd,0.02,0.017,skinm,ext=0.03)
            seg(name+'_foot'+sd,rig,'DEF-foot.'+sd,0.055,0.05,shoem,ext=0.04)
        # head
        hb=B['DEF-head']; hh=P('DEF-head'); ht=P('DEF-head','tail_local')
        up=(ht-hh).normalized(); f=(W.to_3x3()@Vector((0,-1,0))).normalized(); side=(W.to_3x3()@Vector((1,0,0))).normalized()
        R=head_r*H; c=hh+up*R*0.95+f*R*0.05; self.R=R
        add_part(name+'_head','sphere',c,(R,R*0.95,R*1.06),skinm,rig,'DEF-head')
        black=glaze(name+'_ink',BLACK,rough=0.05); white=glaze(name+'_w',(1,1,1),rough=0.05)
        def surf(dx,dz,depth=1.0):
            d=(f*math.sqrt(max(1-dx*dx-dz*dz,0.05))+side*dx+up*dz).normalized()
            return c+Vector((d.x*R,d.y*R*0.95,d.z*R*1.06))*depth
        self.parts={}
        for s_,sg in (('L',1),('R',-1)):
            self.parts['eye'+s_]=add_part(name+'_eye'+s_,'sphere',surf(sg*0.32,0.05,0.985),(R*0.11,R*0.05,R*0.155),black,rig,'DEF-head')
            add_part(name+'_hl'+s_,'sphere',surf(sg*0.27,0.13,1.035),(R*0.035,)*3,white,rig,'DEF-head')
            add_part(name+'_brow'+s_,'sphere',surf(sg*0.32,0.36,0.99),(R*0.14,R*0.035,R*0.035),black,rig,'DEF-head')
            add_part(name+'_cheek'+s_,'sphere',surf(sg*0.47,-0.25,0.98),(R*0.11,R*0.04,R*0.075),glaze(name+'_blush'+s_,(0.95,0.55,0.5),rough=0.3),rig,'DEF-head')
        self.parts['mouth']=add_part(name+'_mouth','sphere',surf(0,-0.45,0.985),(R*0.16,R*0.05,R*0.055),glaze(name+'_lip',(0.45,0.05,0.05),rough=0.06),rig,'DEF-head')
        add_part(name+'_nose','sphere',surf(0,-0.15,1.0),(R*0.085,R*0.085,R*0.1),skinm,rig,'DEF-head')
        if mustache: add_part(name+'_must','sphere',surf(0,-0.30,1.0),(R*0.28,R*0.06,R*0.05),black,rig,'DEF-head')
        hairm=glaze(name+'_hair',hair_color,rough=0.04)
        if hair=='cap':
            o=add_part(name+'_hair','sphere',c+up*R*0.30-f*R*0.18,(R*1.05,R*1.02,R*0.82),hairm,rig,'DEF-head')
        elif hair=='bald':
            for sg in (1,-1): add_part(name+'_hair%d'%sg,'sphere',c-f*R*0.25+side*sg*R*0.82,(R*0.32,R*0.55,R*0.5),hairm,rig,'DEF-head')
        if beard: add_part(name+'_beard','sphere',surf(0,-0.78,0.8),(R*0.7,R*0.55,R*0.95),hairm,rig,'DEF-head')
        if sash: add_part(name+'_sash','cyl',hip+Vector((0,0,0.1*H)),(0.17*bw*H,0.17*bw*H,0.035),sash,rig,'DEF-hips')
        self.base_mouth=self.parts['mouth'].scale.copy(); self.base_eye={k:self.parts[k].scale.copy() for k in ('eyeL','eyeR')}

    def set_action(self, act, start, repeat=20):
        ad=self.rig.animation_data or self.rig.animation_data_create()
        tr=ad.nla_tracks.new(); a=self.acts[act]
        st=tr.strips.new(act,int(start),a); st.repeat=repeat; st.blend_type='REPLACE'
        return st

    def strips(self, plan):
        """plan: list of (frame, action, repeat) ; each new strip on its own track, later overrides earlier with blend-in"""
        ad=self.rig.animation_data or self.rig.animation_data_create()
        for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
        prev=None
        for i,(f,act,rep) in enumerate(plan):
            tr=ad.nla_tracks.new(); a=self.acts[act]
            st=tr.strips.new(act,int(f),a); st.repeat=rep; st.blend_in=6 if i else 0
            end=plan[i+1][0] if i+1<len(plan) else None
            st.extrapolation='HOLD_FORWARD'

    def talk(self, f0, f1, rate=4):
        m=self.parts['mouth']
        for f in range(int(f0),int(f1),rate):
            k=1.0+1.6*((f//rate)%2)
            m.scale=(self.base_mouth.x*(0.85 if k>1 else 1),self.base_mouth.y,self.base_mouth.z*k); m.keyframe_insert('scale',frame=f)
        m.scale=self.base_mouth; m.keyframe_insert('scale',frame=int(f1))

    def mouth_shape(self, f, sx, sz):
        m=self.parts['mouth']; m.scale=(self.base_mouth.x*sx,self.base_mouth.y,self.base_mouth.z*sz); m.keyframe_insert('scale',frame=int(f))

    def blink(self, f):
        for k in ('eyeL','eyeR'):
            e=self.parts[k]; b=self.base_eye[k]
            for df,s in ((0,1),(2,0.1),(4,1)):
                e.scale=(b.x,b.y,b.z*s); e.keyframe_insert('scale',frame=int(f+df))

def porcelain_world(strength=1.0):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True
    bg=w.node_tree.nodes['Background']; bg.inputs['Color'].default_value=(0.75,0.82,0.95,1); bg.inputs['Strength'].default_value=0.6*strength

def light_rig():
    """golden-hour: low warm sun, cool sky fill, warm rim from behind"""
    bpy.ops.object.light_add(type='SUN',rotation=(math.radians(62),0,math.radians(-40))); s=bpy.context.object; s.data.energy=4.2; s.data.color=(1,0.78,0.55); s.data.angle=math.radians(4)
    bpy.ops.object.light_add(type='AREA',location=(-3,-5,3.5)); a=bpy.context.object; a.data.energy=380; a.data.size=5; a.data.color=(0.75,0.85,1)
    a.rotation_euler=(math.radians(60),0,math.radians(-30))
    bpy.ops.object.light_add(type='AREA',location=(2.5,4,2.6)); r=bpy.context.object; r.data.energy=650; r.data.size=3; r.data.color=(1,0.75,0.5)
    r.rotation_euler=(math.radians(-65),0,math.radians(150))

def camera(loc, target, lens=50):
    bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; cam.data.lens=lens
    d=Vector(target)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    bpy.context.scene.camera=cam; return cam

def render_settings(w,h,samples=24,fps=24):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=False
    sc.cycles.max_bounces=4; sc.cycles.glossy_bounces=2; sc.cycles.transmission_bounces=1; sc.cycles.diffuse_bounces=2
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.fps=fps
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'; sc.view_settings.exposure=-0.15
    sc.cycles.filter_width=1.2

# ---------------- textured glaze + set building ----------------
TEX=os.path.join(ROOT,'assets/tex')
def glaze_tex(name, img, scale=1.0, rough=0.08, coat=1.0, tint=None, box=True):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    b=N['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=0.03
    t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(TEX,img),check_existing=True)
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,scale,scale)
    if box:
        t.projection='BOX'; t.projection_blend=0.25; L.new(tc.outputs['Object'],mp.inputs['Vector'])
    else: L.new(tc.outputs['UV'],mp.inputs['Vector'])
    L.new(mp.outputs['Vector'],t.inputs['Vector'])
    if tint:
        hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=0.5; L.new(t.outputs['Color'],hs.inputs['Color'])
        mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1
        L.new(hs.outputs['Color'],mx.inputs['A']); mx.inputs['B'].default_value=(*tint,1); L.new(mx.outputs['Result'],b.inputs['Base Color'])
    else: L.new(t.outputs['Color'],b.inputs['Base Color'])
    return m

def box(name,loc,size,mat,bevel=0.02,rot=0):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.name=name; o.scale=(size[0]/2,size[1]/2,size[2]/2); o.rotation_euler=(0,0,rot)
    bpy.ops.object.transform_apply(scale=True)
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o

def house(x,y,w=1.6,d=1.2,h=1.5,wall=None,roof=None,trim=None,shutter=None,door=None):
    box('wall',(x,y,h/2),(w,d,h),wall,0.03)
    box('trim',(x,y,h+0.04),(w+0.08,d+0.08,0.08),trim,0.02)
    # roof prism
    bpy.ops.mesh.primitive_cylinder_add(vertices=3,radius=d*0.72,depth=w+0.25,location=(x,y,h+0.08+d*0.36),rotation=(0,math.radians(90),0))
    r=bpy.context.object; r.rotation_euler=(0,math.radians(-90),0); r.scale=(0.45,1.0,1)
    r.data.materials.append(roof); b=r.modifiers.new('b','BEVEL'); b.width=0.03; b.segments=2
    # windows + door on the front (-y) face
    for wx in (-w*0.27,w*0.27):
        box('win',(x+wx,y-d/2-0.01,h*0.62),(0.3,0.04,0.38),glaze('glass',(0.08,0.1,0.2),rough=0.02),0.01)
        for sg in (-1,1): box('sh',(x+wx+sg*0.22,y-d/2-0.03,h*0.62),(0.13,0.03,0.42),shutter,0.01)
    box('door',(x,y-d/2-0.02,0.36),(0.34,0.05,0.72),door,0.015)

def plant(x,y,s=1.0,pot=None,leaf=None,flower=None):
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=0.09*s,radius2=0.13*s,depth=0.2*s,location=(x,y,0.1*s)); o=bpy.context.object; o.data.materials.append(pot); bpy.ops.object.shade_smooth()
    import random
    rnd=random.Random(int(x*100+y*10))
    for i in range(7):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=0.07*s,location=(x+rnd.uniform(-.1,.1)*s,y+rnd.uniform(-.1,.1)*s,0.25*s+rnd.uniform(0,.12)*s))
        o=bpy.context.object; o.data.materials.append(flower if i%2 else leaf); bpy.ops.object.shade_smooth()

def tree(x,y,s=1.0,leaf=None,bark=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=0.05*s,depth=0.9*s,location=(x,y,0.45*s)); bpy.context.object.data.materials.append(bark)
    for dx,dz,r in ((0,1.05,.38),(.2,.9,.26),(-.2,.92,.27),(0,1.3,.25)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=r*s,location=(x+dx*s,y,dz*s)); o=bpy.context.object; o.data.materials.append(leaf); bpy.ops.object.shade_smooth()

def village():
    wall=glaze_tex('azulejo','azulejo.jpg',scale=1.4,rough=0.06)
    roof=glaze('roof',(0.62,0.22,0.08),rough=0.25)
    trim=glaze('trim',(0.96,0.94,0.9)); shutter=glaze('shutter',(0.08,0.2,0.65)); door=glaze('door',(0.45,0.22,0.08),rough=0.3)
    plaster=glaze('plaster',(0.93,0.86,0.72),rough=0.35,coat=0.3)
    bpy.ops.mesh.primitive_plane_add(size=40); g=bpy.context.object; g.name='street'; g.data.materials.append(glaze_tex('cobble','cobble.jpg',scale=0.5,rough=0.3,coat=0.5,tint=(1.0,0.93,0.86)))
    house(-1.7,2.4,wall=wall,roof=roof,trim=trim,shutter=shutter,door=door)
    house(0.2,2.9,w=1.4,h=1.7,wall=plaster,roof=roof,trim=trim,shutter=shutter,door=door)
    house(2.0,2.4,wall=wall,roof=roof,trim=trim,shutter=shutter,door=door)
    house(3.9,2.9,w=1.5,h=1.4,wall=plaster,roof=roof,trim=trim,shutter=shutter,door=door)
    house(-3.6,2.9,w=1.5,h=1.6,wall=plaster,roof=roof,trim=trim,shutter=shutter,door=door)
    pot=glaze('pot',(0.7,0.3,0.12),rough=0.3); leaf=glaze('leaf',(0.12,0.38,0.16),rough=0.15); pink=glaze('pink',(0.95,0.6,0.62)); blue=glaze('blueflower',(0.35,0.45,0.9))
    for i,(x,y) in enumerate(((-2.4,1.6),(-0.9,1.6),(1.1,1.6),(2.9,1.6),(-1.2,-1.4),(1.4,-1.5),(-0.1,-1.7),(2.6,-1.3),(-2.6,-1.3))):
        plant(x,y,1.0 if y>0 else 1.4,pot,leaf,pink if i%2 else blue)
    cols=[glaze('fl1',COBALT),glaze('fl2',GOLD),glaze('fl3',(0.95,0.45,0.4)),glaze('fl4',WHITE)]
    for (x0,x1,y,z) in ((-2.5,0.9,2.0,2.2),(0.9,4.3,2.0,2.2),(-4.2,-2.5,2.4,2.1)):
        n=int((x1-x0)/0.36)
        for i in range(n):
            u=(i+0.5)/n; x=x0+(x1-x0)*u; zz=z-0.35*4*u*(1-u)
            bpy.ops.mesh.primitive_cone_add(vertices=3,radius1=0.16,depth=0.28,location=(x,y,zz-0.14),rotation=(math.radians(180),0,math.radians(90)))
            f=bpy.context.object; f.scale=(1,0.25,1); f.data.materials.append(cols[i%4])
    bark=glaze('bark',(0.4,0.25,0.12),rough=0.4)
    for x,y in ((-4.8,4),(-0.8,4.2),(1.1,4.3),(5.0,4.1),(3.0,4.4)): tree(x,y,1.3,leaf,bark)
    w=bpy.data.worlds.new('sky'); bpy.context.scene.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links
    sk=N.new('ShaderNodeTexSky'); sk.sky_type='NISHITA'; sk.sun_elevation=math.radians(14); sk.sun_rotation=math.radians(140); sk.air_density=1.2; sk.dust_density=2.5
    L.new(sk.outputs['Color'],N['Background'].inputs['Color']); N['Background'].inputs['Strength'].default_value=0.3
    for i,x in enumerate((-9,-5,-1,3,7,11)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=3.2,location=(x,8,-1.2+(i%2)*0.5)); hl=bpy.context.object; hl.scale=(1.3,0.5,0.8)
        hl.data.materials.append(glaze('hill',(0.55,0.68,0.35),rough=0.3,coat=0.4)); bpy.ops.object.shade_smooth()

def prop_jar(char, side='R'):
    m=glaze('jar',(0.55,0.27,0.1),rough=0.15)
    hb=char.rig.pose.bones['DEF-hand.'+side]; M=char.rig.matrix_world@hb.matrix
    o=add_part(char.name+'_jar','sphere',M.translation+Vector((0,-0.08,0.05)),(0.12,0.12,0.15),m,char.rig,'DEF-hand.'+side)
    return o

# ---------------- choreography helpers ----------------
FPS=24
def fr(t): return int(round(t*FPS/2))*2   # cuts land on even frames (we animate on twos)

def place(char, t, x, y, rot_deg):
    r=char.rig; r.location=(x,y,0); r.rotation_euler=(0,0,math.radians(rot_deg))
    for dp in ('location','rotation_euler'): r.keyframe_insert(dp,frame=fr(t))

def move(char, t0, t1, p0, p1, rot_deg):
    place(char,t0,p0[0],p0[1],rot_deg); place(char,t1,p1[0],p1[1],rot_deg)
    for fc in char.rig.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            if fr(t0)<=k.co.x<fr(t1): k.interpolation='LINEAR'

def constant_keys(obj):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                if k.interpolation!='LINEAR': k.interpolation='CONSTANT'

def cuts(cam, plan):
    """plan: list of (t0,t1,pos0,pos1,target,lens)"""
    for (t0,t1,p0,p1,tg,lens) in plan:
        for t,p in ((t0,p0),(t1-2/FPS,p1)):
            cam.location=p; d=Vector(tg)-Vector(p); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
            cam.data.lens=lens; cam.data.dof.use_dof=True
            cam.data.dof.focus_distance=d.length; cam.data.dof.aperture_fstop=(6.0 if d.length<1.2 else 2.8) if lens>=55 else (3.5 if lens>=40 else 6.0)
            f=fr(t) if t==t0 else fr(t1)-2
            cam.data.dof.keyframe_insert('focus_distance',frame=f); cam.data.dof.keyframe_insert('aperture_fstop',frame=f)
            cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f); cam.data.keyframe_insert('lens',frame=f)
    for ad in (cam.animation_data, cam.data.animation_data):
        for fc in ad.action.fcurves:
            pts=fc.keyframe_points
            for i,k in enumerate(pts): k.interpolation='LINEAR' if i%2==0 else 'CONSTANT'

def mouth_keys(char, t, sx, sz):
    m=char.parts['mouth']; b=char.base_mouth; m.scale=(b.x*sx,b.y,b.z*sz); m.keyframe_insert('scale',frame=fr(t))
    for fc in m.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation='CONSTANT'

def laugh(char, t0, t1):
    t=t0; i=0
    while t<t1:
        mouth_keys(char,t,1.2,4.5 if i%2==0 else 2.5); t+=2*2/FPS; i+=1
    mouth_keys(char,t1,1,1)

def blinks(char, times):
    for t in times: char.blink(fr(t))

def glow(mat, t0, t1, to=1.0, strength=6.0):
    n=mat.node_tree.nodes; cm=n['crackmix']; g=n['glow']
    cm.inputs['Factor'].default_value=0; cm.inputs['Factor'].keyframe_insert('default_value',frame=fr(t0))
    g.inputs[1].default_value=0; g.inputs[1].keyframe_insert('default_value',frame=fr(t0))
    cm.inputs['Factor'].default_value=to; cm.inputs['Factor'].keyframe_insert('default_value',frame=fr(t1))
    g.inputs[1].default_value=strength; g.inputs[1].keyframe_insert('default_value',frame=fr(t1))
