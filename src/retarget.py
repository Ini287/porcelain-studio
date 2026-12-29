"""Retarget CC0 UAL mocap clips onto an MPFB 'default' rig (direction-matching + twist from delta). 
Usage: blender -b --python retarget.py -- out.blend Clip1 Clip2 ...   (bakes on twos)"""
import bpy,sys,math,time
from mathutils import Matrix, Vector, Quaternion
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pstudio import load_ual, A
MAP=[('root','DEF-hips'),('spine05','DEF-spine.001'),('spine03','DEF-spine.002'),('spine01','DEF-spine.003'),('neck01','DEF-neck'),('head','DEF-head')]
for s in 'LR':
    MAP+=[(f'clavicle.{s}',f'DEF-shoulder.{s}'),(f'upperarm01.{s}',f'DEF-upper_arm.{s}'),(f'lowerarm01.{s}',f'DEF-forearm.{s}'),(f'wrist.{s}',f'DEF-hand.{s}'),
          (f'upperleg01.{s}',f'DEF-thigh.{s}'),(f'lowerleg01.{s}',f'DEF-shin.{s}'),(f'foot.{s}',f'DEF-foot.{s}')]
M=dict(MAP)

def mpfb_rig(kind='default'):
    import addon_utils; addon_utils.enable('bl_ext.user_default.mpfb',default_set=True)
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    info=HumanService._create_default_human_info_dict(); info['rig']=kind
    HumanService.deserialize_from_dict(info,HumanService.get_default_deserialization_settings())
    return [o for o in bpy.data.objects if o.type=='ARMATURE' and o.name.startswith('Human')][0]

def bake(ual, mrig, clip, step=2):
    act=A(clip); ual.animation_data_create(); ual.animation_data.action=act
    f0,f1=[int(x) for x in act.frame_range]
    Wu=ual.matrix_world; Wm=mrig.matrix_world; Wmi=Wm.inverted()
    # rest (armature space)
    Rm={b.name:b.matrix_local.copy() for b in mrig.data.bones}
    Ru={b.name:(Wu@b.matrix_local) for b in ual.data.bones}
    hip_h_u=(Wu@ual.data.bones['DEF-hips'].head_local).z; hip_h_m=(Wm@mrig.data.bones['root'].head_local).z; k=hip_h_m/max(hip_h_u,1e-6)
    out=bpy.data.actions.new('MP_'+clip); mrig.animation_data_create(); mrig.animation_data.action=out
    order=[b for b in mrig.data.bones]  # bones are listed parents-first
    for f in range(f0,f1+1,step):
        bpy.context.scene.frame_set(f)
        Pu={pb.name:(Wu@pb.matrix) for pb in ual.pose.bones}
        pose={}
        for b in order:
            pb=mrig.pose.bones[b.name]
            par=b.parent
            par_pose=pose[par.name] if par else Matrix.Identity(4)
            par_rest=Rm[par.name] if par else Matrix.Identity(4)
            base=par_pose@par_rest.inverted()@Rm[b.name]       # where it sits with identity basis
            if b.name in M:
                u=M[b.name]; D=(Pu[u].to_quaternion()@Ru[u].to_quaternion().inverted())
                restw=(Wm@Rm[b.name]).to_quaternion(); want=D@restw
                du=(Pu[u]@Vector((0,1,0,0))).to_3d().normalized() if False else (Pu[u].to_3x3()@Vector((0,1,0))).normalized()
                cy=(want.to_matrix()@Vector((0,1,0))).normalized(); want=cy.rotation_difference(du)@want
                rot_arm=(Wmi.to_quaternion()@want)
                loc=base.to_translation()
                if b.name=='root':
                    dl=(Pu[u].translation-Ru[u].translation)*k; loc=Wmi@((Wm@Rm['root']).translation+dl)
                target=Matrix.LocRotScale(loc,rot_arm,Vector((1,1,1)))
                basis=base.inverted()@target
            else:
                basis=Matrix.Identity(4); target=base
            pose[b.name]=target
            pb.matrix_basis=basis
            if b.name in M:
                pb.keyframe_insert('rotation_quaternion',frame=f-f0); 
                if b.name=='root': pb.keyframe_insert('location',frame=f-f0)
    for fc in out.fcurves:
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    out.use_fake_user=True
    return out

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]; outf=args[0]; clips=args[1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    T=time.time(); mrig=mpfb_rig(); ual,mesh,acts=load_ual()
    for pb in mrig.pose.bones: pb.rotation_mode='QUATERNION'
    made=[]
    for c in clips:
        t=time.time(); made.append(bake(ual,mrig,c)); print('BAKED',c,round(time.time()-t,1),'s')
    bpy.data.libraries.write(outf,set(made),fake_user=True); print('WROTE',outf,round(time.time()-T,1))
