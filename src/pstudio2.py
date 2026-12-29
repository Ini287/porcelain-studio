"""Porcelain Studio v3: MPFB2 human characters glazed as porcelain, Clayrified proportions, retargeted CC0 motions."""
import bpy, sys, os, math
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
sys.path.insert(0,HERE); sys.path.insert(1,os.path.join(ROOT,'..','studio','src'))
from pstudio import *          # glaze, glaze_tex, crack_glaze, village, light_rig, camera, render_settings, cuts, place, move, fr, ...
import pstudio
ACT_LIB=os.path.join(os.path.dirname(HERE),'mp_actions.blend')

def mpfb():
    import addon_utils; addon_utils.enable('bl_ext.user_default.mpfb',default_set=True)
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    return HumanService

_UAL=None
EYE_TEX=os.path.expanduser('~/.config/blender/4.3/extensions/.user/user_default/mpfb/data/eyes/materials/brown_eye.png')
CLIPS=['Idle_Loop','Idle_Talking_Loop','Pistol_Aim_Neutral','Hit_Chest','Hit_Head','Walk_Loop','Spell_Simple_Idle_Loop','Walk_Formal_Loop','Interact']
def load_actions():
    return
    if 'MP_Idle_Loop' in bpy.data.actions: return
    with bpy.data.libraries.load(ACT_LIB) as (src,dst): dst.actions=[a for a in src.actions]

class Person:
    def __init__(self, name, outfit, skin_mat=None, hair='short02', clothes=('male_casualsuit03',), shoes='shoes01', pheno=None,
                 head_scale=1.32, eye_scale=1.0, beard=False, height=1.0, x=0, y=0, rotz=0, hair_color=(0.02,0.03,0.12), eyebrows='eyebrow001', targets=None):
        HS=mpfb(); load_actions(); self.name=name
        for m in (outfit,skin_mat):
            if m: m.use_fake_user=True
        for m in bpy.data.materials: m.use_fake_user=True
        before=set(bpy.data.objects)
        info=HS._create_default_human_info_dict()
        info['phenotype'].update({'gender':1.0,'age':0.5,'muscle':0.5,'weight':0.6,'proportions':0.5,'height':0.5,'race':{'african':1.0,'asian':0.0,'caucasian':0.0}})
        if pheno: info['phenotype'].update(pheno)
        info.update({'rig':'default','eyes':'high-poly/high-poly.mhclo','eyebrows':(eyebrows+'/'+eyebrows+'.mhclo') if eyebrows else '',
                     'hair':(hair+'/'+hair+'.mhclo') if hair else '','teeth':'teeth_base/teeth_base.mhclo','tongue':'tongue01/tongue01.mhclo','clothes':[c+'/'+c+'.mhclo' for c in clothes]+([shoes+'/'+shoes+'.mhclo'] if shoes else []),
                     'skin_material_type':'NONE'})
        T=[]
        for sd in 'lr':
            T+=[{'target':f'{sd}-eye-scale-incr','value':1.0},{'target':f'{sd}-eye-height2-incr','value':0.8},{'target':f'{sd}-eye-height1-incr','value':0.5}]
        T+=[{'target':'mouth-angles-up','value':0.4},{'target':'head-fat-incr','value':0.4}]
        info['targets']=T+list(targets or [])
        st=HS.get_default_deserialization_settings(); st['subdiv_levels']=1
        HS.deserialize_from_dict(info,st)
        new=[o for o in bpy.data.objects if o not in before]
        self.rig=[o for o in new if o.type=='ARMATURE'][0]; self.rig.name=name
        for o in new:
            if o is not self.rig: o.name=name+'_'+o.name.split('.',1)[-1] if '.' in o.name else name+'_body'
        skin=skin_mat or glaze(name+'_skin',(0.95,0.94,0.92),rough=0.1); self.skinm=skin
        hairm=glaze(name+'_hairm',hair_color,rough=0.05); ink=glaze(name+'_ink',(0.01,0.01,0.012),rough=0.05)
        eyes_obj=None
        for o in new:
            if o.type!='MESH': continue
            n=o.name.lower()
            if 'high-poly' in n: eyes_obj=o; continue
            m=skin
            if 'eyebrow' in n: m=ink
            elif 'tongue' in n: m=glaze(name+'_tongue',(0.7,0.25,0.25),rough=0.2)
            elif 'teeth' in n: m=glaze(name+'_teeth',(1,1,1),rough=0.1)
            elif hair and hair in n: m=hairm
            elif shoes and shoes in n: m=glaze(name+'_shoe',(0.04,0.10,0.55),rough=0.06)
            elif any(c in n for c in clothes): m=outfit
            o.data.materials.clear(); o.data.materials.append(m)
        r=self.rig; r.scale=(height,)*3; r.location=(x,y,0); r.rotation_euler=(0,0,math.radians(rotz))
        for pb in r.pose.bones: pb.rotation_mode='QUATERNION'
        r.pose.bones['head'].scale=(head_scale,)*3
        bpy.context.view_layer.update()
        # painted porcelain doll eyes: keep MPFB eyeballs, glaze them with the iris texture under a clear coat
        em=bpy.data.materials.new(name+'_eyes'); em.use_nodes=True; N=em.node_tree.nodes; Lk=em.node_tree.links; bs=N['Principled BSDF']
        tx=N.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(EYE_TEX,check_existing=True); Lk.new(tx.outputs['Color'],bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value=0.05; bs.inputs['Coat Weight'].default_value=1.0
        eyes_obj.data.materials.clear(); eyes_obj.data.materials.append(em); self.eyes_obj=eyes_obj
        self.parts={}
        hd=r.matrix_world@r.pose.bones['head'].head; fwd=(r.matrix_world.to_3x3()@Vector((0,-1,0))).normalized(); hs=head_scale*height
        if beard: add_part(name+'_beard','sphere',hd+fwd*0.075*hs+Vector((0,0,0.0)),(0.085*hs,0.07*hs,0.11*hs),hairm,r,'head')
        # retarget the CC0 motion clips onto THIS character's own rig (fits its proportions)
        import retarget
        global _UAL
        if '_UAL' not in globals() or _UAL is None:
            ual,mesh,acts=load_ual(); mesh.hide_render=True; mesh.hide_viewport=True; ual.hide_render=True; ual.location=(0,50,0); bpy.context.view_layer.update()
            _UAL=ual
        ual=_UAL; loc=r.location.copy(); rot=r.rotation_euler.copy(); scl=r.scale.copy()
        r.location=(0,0,0); r.rotation_euler=(0,0,0); r.scale=(1,1,1); ual.location=(0,0,0); bpy.context.view_layer.update()
        self.acts={}
        for c in CLIPS:
            a=retarget.bake(ual,r,c); a.name=name+'_'+c; self.acts[c]=a
        r.animation_data.action=None
        for pb in r.pose.bones:
            pb.matrix_basis=Matrix.Identity(4)
        r.pose.bones['head'].scale=(head_scale,)*3
        r.location=loc; r.rotation_euler=rot; r.scale=scl; ual.location=(0,50,0); bpy.context.view_layer.update()
    strips=pstudio.Character.strips
    def jaw(self, t, open_deg):
        pb=self.rig.pose.bones.get('jaw')
        if not pb: return
        from mathutils import Euler
        pb.rotation_quaternion=Euler((math.radians(open_deg),0,0)).to_quaternion(); pb.keyframe_insert('rotation_quaternion',frame=fr(t))
        fc=[f for f in self.rig.animation_data.action.fcurves] if self.rig.animation_data and self.rig.animation_data.action else []
    def laugh(self, t0, t1):
        t=t0; i=0
        while t<t1: self.jaw(t,22 if i%2==0 else 9); t+=4/FPS; i+=1
        self.jaw(t1,0)

def prop_jar(char, side='R'):
    m=glaze('jar',(0.55,0.27,0.1),rough=0.15)
    hb=char.rig.pose.bones['wrist.'+side]; M=char.rig.matrix_world@hb.matrix
    return add_part(char.name+'_jar','sphere',M.translation+Vector((0,-0.06,-0.08)),(0.11,0.11,0.14),m,char.rig,'wrist.'+side)

# ---- MPFB faces -Y; UAL staging convention faces +Y. Person rigs get +180 deg so old staging numbers still work.
def place(char, t, x, y, rot_deg):
    if isinstance(char, Person): rot_deg=rot_deg+180
    r=char.rig; r.location=(x,y,0); r.rotation_euler=(0,0,math.radians(rot_deg))
    for dp in ('location','rotation_euler'): r.keyframe_insert(dp,frame=fr(t))

def move(char, t0, t1, p0, p1, rot_deg):
    place(char,t0,p0[0],p0[1],rot_deg); place(char,t1,p1[0],p1[1],rot_deg)
    for fc in char.rig.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            if fr(t0)<=k.co.x<fr(t1): k.interpolation='LINEAR'

def _face(c, f):
    sc=bpy.context.scene; sc.frame_set(f)
    r=c.rig; p=r.matrix_world@r.pose.bones['head'].head
    p=p+(r.matrix_world.to_3x3()@Vector((0,0,1))).normalized()*0.10*r.scale.z
    fw=(r.matrix_world.to_3x3()@Vector((0,-1,0))); fw.z=0; return p, fw.normalized()

def _rot(v, deg):
    a=math.radians(deg); return Vector((v.x*math.cos(a)-v.y*math.sin(a), v.x*math.sin(a)+v.y*math.cos(a), 0))

def _frame(kind, who, f, ang, other, dist):
    if kind=='WS':
        ps=[_face(c,f)[0] for c in who]; tg=sum(ps,Vector())/len(ps); tg.z=0.95
        d=_rot(Vector((0,-1,0)),ang); D=dist or 5.0; return tg+d*D+Vector((0,0,0.55)), tg, 30
    p,fw=_face(who[0],f); d=_rot(fw,ang)
    if kind=='MS': D=dist or 2.1; return p+d*D+Vector((0,0,-0.1)), p-Vector((0,0,0.32)), 40
    if kind=='CU': D=dist or 0.95; return p+d*D, p-Vector((0,0,0.04)), 55
    if kind=='LOW': D=dist or 2.0; return p+d*D+Vector((0,0,-0.7)), p-Vector((0,0,0.45)), 32
    if kind=='OTS':
        q,_=_face(other,f); v=(q-p); v.z=0; v.normalize(); side=Vector((-v.y,v.x,0))*0.85
        return q+v*1.1+side+Vector((0,0,max(0.2,p.z-q.z+0.25))), p, 40
    raise ValueError(kind)

def shots(cam, plan):
    """plan: (t0,t1,kind,[chars],ang,other,dist0,dist1) ; camera re-aimed at start and end of each shot (tracks walkers, slow push)"""
    for (t0,t1,kind,who,ang,other,d0,d1) in plan:
        for t,d,key in ((t0,d0,fr(t0)),(t1-2/FPS,d1,fr(t1)-2)):
            loc,tg,lens=_frame(kind,who,max(key,0)+1,ang,other,d)
            cam.location=loc; dv=Vector(tg)-Vector(loc); cam.rotation_euler=dv.to_track_quat('-Z','Y').to_euler()
            cam.data.lens=lens; cam.data.dof.use_dof=True; cam.data.dof.focus_distance=dv.length
            cam.data.dof.aperture_fstop=5.6 if dv.length<1.2 else (2.8 if lens>=40 else 5.6)
            for dp in ('location','rotation_euler'): cam.keyframe_insert(dp,frame=key)
            cam.data.keyframe_insert('lens',frame=key); cam.data.dof.keyframe_insert('focus_distance',frame=key); cam.data.dof.keyframe_insert('aperture_fstop',frame=key)
    for ad in (cam.animation_data, cam.data.animation_data):
        for fc in ad.action.fcurves:
            for i,k in enumerate(fc.keyframe_points): k.interpolation='LINEAR' if i%2==0 else 'CONSTANT'
    bpy.context.scene.frame_set(0)

def village2():
    """the v2 village plus a mirrored row of houses across the street, so reverse angles have a background"""
    before=set(bpy.data.objects); village()
    for o in [o for o in bpy.data.objects if o not in before]:
        if o.type=='MESH' and o.location.y>1.2 and o.name!='street':
            c=o.copy(); bpy.context.collection.objects.link(c)
            c.location.y=-1.4-o.location.y; c.location.x=o.location.x+0.6; c.rotation_euler.z=o.rotation_euler.z+math.pi

def village3(radius=12.0):
    """3D porcelain-cobble square + painted 360 backdrop (porcelain village panorama, repeated twice, mirrored) + a few 3D props near the action"""
    bpy.ops.mesh.primitive_plane_add(size=60); g=bpy.context.object; g.name='street'
    g.data.materials.append(glaze_tex('cobble','cobble.jpg',scale=0.55,rough=0.3,coat=0.6,tint=(0.97,0.97,1.0)))
    gm=g.data.materials[0]; hs=[n for n in gm.node_tree.nodes if n.type=='HUE_SAT'][0]; hs.inputs['Saturation'].default_value=0.0
    W,Hh=1456,720; circ=2*math.pi*radius; H=circ/2*Hh/W; horizon_from_bottom=0.55*H
    bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=radius,depth=H,end_fill_type='NOTHING',location=(0,0,H/2-horizon_from_bottom+1.6))
    cyl=bpy.context.object; cyl.name='backdrop'
    m=bpy.data.materials.new('backdrop'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    N.remove(N['Principled BSDF']); em=N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value=1.25
    tx=N.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(os.path.join(TEX,'pano_village.jpg'),check_existing=True); tx.extension='MIRROR'
    uv=N.new('ShaderNodeUVMap'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(2,1,1)
    L.new(uv.outputs['UV'],mp.inputs['Vector']); L.new(mp.outputs['Vector'],tx.inputs['Vector']); L.new(tx.outputs['Color'],em.inputs['Color'])
    L.new(em.outputs[0],N['Material Output'].inputs['Surface']); cyl.data.materials.append(m)
    cyl.visible_shadow=False; cyl.rotation_euler.z=math.radians(90)
    w=bpy.data.worlds.new('sky'); bpy.context.scene.world=w; w.use_nodes=True
    w.node_tree.nodes['Background'].inputs['Color'].default_value=(0.62,0.78,1.0,1); w.node_tree.nodes['Background'].inputs['Strength'].default_value=0.8
    pot=glaze('pot',(0.95,0.95,0.97),rough=0.08); leaf=glaze('leaf',(0.15,0.42,0.18),rough=0.15); lemon=glaze('lemon',(0.98,0.8,0.15))
    blue=glaze('potblue',(0.04,0.1,0.55))
    for i,(x,y) in enumerate(((-2.4,1.8),(2.6,1.8),(-1.6,-2.4),(2.2,-2.6),(-3.4,-0.6),(3.6,0.4))):
        plant(x,y,1.5,pot if i%2 else blue,leaf,lemon)
