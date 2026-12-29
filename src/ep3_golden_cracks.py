"""Episode: The Golden Cracks (43.8 s). Usage: blender -b --python ep_golden_cracks.py -- [preview|final|gpu] [out_dir] [frame_start frame_end]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math
from pstudio2 import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'preview'; out=args[1] if len(args)>1 else '/tmp/gc'
reset()
bayo=Person('Bayo',glaze('bayo_tunic',COBALT,pattern=('stripes',GOLD,5)),clothes=('male_elegantsuit01',))
tunde=Person('Tunde',glaze_tex('tunde_tunic','floral.jpg',scale=6.0),skin_mat=crack_glaze('tunde_skin',(0.95,0.94,0.92)),pheno={'weight':0.85,'age':0.35},hair='short04',height=0.88)
master=Person('Master',glaze('m_robe',PURPLE,pattern=('dots',GOLD,9)),clothes=('male_worksuit01',),pheno={'age':0.95,'weight':0.55},hair=None,beard=True,hair_color=(0.95,0.95,0.95))
village3(); light_rig(); jar=prop_jar(tunde,'L')
for t,h in ((0,False),(33.0,True)): jar.hide_render=h; jar.keyframe_insert('hide_render',frame=fr(t))
# ---- staging (time in seconds, from the narration timeline) ----
# shot1 0-5.70 intro
place(bayo,0,-0.7,0,-20); place(tunde,0,0.7,0.1,20); place(master,0,8,3,0)
# shot2 5.70-12.80 Bayo admires himself (same spots)
# shot3 12.80-18.63 Tunde walks in with jar
move(tunde,12.80,17.6,(2.8,0.2),(0.7,0.1),90); place(tunde,17.6,0.7,0.1,15)
# shot4 18.63-24.08 Bayo laughs and points at Tunde
place(bayo,18.63,-0.6,0,-55); place(tunde,18.63,0.7,0.1,25)
# shot5 24.08-29.21 Master arrives
move(master,24.08,29.0,(4.6,0.4),(2.4,0.2),90)
# shot6 29.21-33.0 Master walks past Bayo (Bayo stepped forward)
place(bayo,29.21,1.3,-0.3,0); place(tunde,29.21,-0.6,0.1,10)
move(master,29.21,33.0,(2.9,0.3),(-0.05,0.05),90)
# shot7 33.0-37.1 gold in the cracks
place(master,33.0,0.0,0.0,-70); place(tunde,33.0,-0.6,0.05,70); place(bayo,33.0,1.6,0.3,-30)
# shot8 37.1-43.8 ending
place(tunde,37.1,-0.45,0,10); place(master,37.1,0.35,0.15,-20); place(bayo,37.1,1.6,0.5,-40)
for c in (bayo,tunde,master): constant_keys(c.rig)
# ---- performances (NLA strips: frame, action, repeats) ----
bayo.strips([(0,'Idle_Loop',3),(fr(5.7),'Idle_Talking_Loop',6),(fr(18.63),'Pistol_Aim_Neutral',4),(fr(24.08),'Idle_Loop',2),(fr(29.21),'Idle_Talking_Loop',2),(fr(31.4),'Hit_Chest',1),(fr(33.0),'Idle_Loop',2),(fr(39.0),'Hit_Head',1),(fr(40.2),'Idle_Loop',3)])
tunde.strips([(0,'Idle_Loop',4),(fr(12.8),'Walk_Loop',6),(fr(17.6),'Idle_Loop',8),(fr(37.1),'Spell_Simple_Idle_Loop',4)])
master.strips([(0,'Idle_Loop',2),(fr(24.08),'Walk_Formal_Loop',6),(fr(29.0),'Idle_Loop',1),(fr(29.21),'Walk_Formal_Loop',4),(fr(33.0),'Interact',2),(fr(35.4),'Idle_Loop',6)])
glow(tunde.skinm,34.0,36.2,strength=12.0)
bayo.jaw(0,0); bayo.laugh(19.2,23.9); bayo.jaw(31.4,18); bayo.jaw(33.0,0); bayo.jaw(39.0,20)
# ---- cameras: Clayrified-style fast cuts (t0,t1,pos_start,pos_end,target,lens) ----
cam=camera((0,-6,1.5),(0,0,1)); B=(-0.7,0,1.62); T=(0.7,0.1,1.42)
S=lambda t0,t1,k,who,ang=0,other=None,d0=None,d1=None:(t0,t1,k,who,ang,other,d0,d1)
plan=[
 S(0.0,2.0,'WS',[bayo,tunde],0,None,6.0,5.4),
 S(2.0,3.8,'MS',[bayo],15), S(3.8,5.70,'MS',[tunde],-15),
 S(5.70,7.5,'CU',[bayo],0,None,1.05,0.9), S(7.5,9.4,'LOW',[bayo],-20), S(9.4,10.9,'CU',[bayo],30,None,0.85,0.75), S(10.9,12.80,'MS',[bayo],-40),
 S(12.80,14.6,'WS',[tunde],-25,None,4.0,3.6), S(14.6,16.4,'MS',[tunde],25), S(16.4,18.63,'CU',[tunde],0,None,1.0,0.85),
 S(18.63,20.4,'OTS',[bayo],0,tunde), S(20.4,22.2,'CU',[bayo],10,None,0.95,0.8), S(22.2,24.08,'CU',[tunde],20,None,0.95,0.8),
 S(24.08,26.0,'WS',[master],-20,None,4.5,4.0), S(26.0,27.7,'MS',[master],25), S(27.7,29.21,'CU',[master],0,None,1.0,0.85),
 S(29.21,31.1,'WS',[bayo,master],-15,None,3.8,3.4), S(31.1,33.0,'CU',[bayo],0,None,0.95,0.8),
 S(33.0,35.0,'OTS',[tunde],0,master), S(35.0,37.1,'CU',[tunde],0,None,1.0,0.8),
 S(37.1,39.0,'WS',[tunde,master],0,None,3.2,2.9), S(39.0,41.4,'CU',[bayo],0,None,1.0,0.85),
 S(41.4,43.8,'WS',[bayo,tunde,master],0,None,4.2,7.0),
]
shots(cam,plan)
sc=bpy.context.scene; sc.frame_start=0; sc.frame_end=fr(43.8); sc.frame_step=2
if mode in ('preview','still','save'): render_settings(432,768,samples=10)
elif mode=='hd': render_settings(1080,1920,samples=16); bpy.context.scene.cycles.use_denoising=True
elif mode=='final': render_settings(720,1280,samples=24); bpy.context.scene.cycles.use_denoising=True
else:
    render_settings(1080,1920,samples=48); sc.cycles.use_denoising=True; sc.cycles.device='GPU'
    pr=bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX','CUDA'):
        try:
            pr.compute_device_type=t; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; break
        except Exception as e: print('no',t,e)
if len(args)>3: sc.frame_start=int(args[2]); sc.frame_end=int(args[3])
os.makedirs(out,exist_ok=True); sc.render.filepath=out+'/f_'; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=92
if mode=='save': bpy.ops.wm.save_as_mainfile(filepath=out+'/golden_cracks.blend')
elif mode=='still':
    for t in ([float(x) for x in os.environ['STILLS'].split(',')] if 'STILLS' in os.environ else [1.0,3,4.7,6.5,8.4,10,12,13.7,15.5,17.5,19.5,21.3,23,25,27,28.5,30,32,34,36,38,40,42.6]):
        sc.frame_set(fr(t)); sc.render.filepath=out+'/still_%05.1f.jpg'%t; bpy.ops.render.render(write_still=True)
else: bpy.ops.render.render(animation=True)
