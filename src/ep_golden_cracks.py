"""Episode: The Golden Cracks (43.8 s). Usage: blender -b --python ep_golden_cracks.py -- [preview|final|gpu] [out_dir] [frame_start frame_end]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math
from pstudio import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'preview'; out=args[1] if len(args)>1 else '/tmp/gc'
reset()
bayo=Character('Bayo',glaze('bayo_tunic',COBALT,pattern=('stripes',GOLD,5)),mustache=True)
tunde=Character('Tunde',glaze_tex('tunde_tunic','floral.jpg',scale=3.0),cracks=True,belly=0.06,height=0.85,sash=glaze('sash',ORANGE))
master=Character('Master',glaze('m_robe',PURPLE,pattern=('dots',GOLD,9)),hair='bald',hair_color=WHITE,beard=True)
village(); light_rig(); jar=prop_jar(tunde,'L')
for t,h in ((0,False),(33.0,True)): jar.hide_render=h; jar.keyframe_insert('hide_render',frame=fr(t))
bayo.strips([(0,'Idle_Loop',20)])  # placeholder, replaced below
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
laugh(bayo,19.2,23.9); mouth_keys(bayo,0,1,1)
mouth_keys(bayo,31.4,1.1,3.2); mouth_keys(bayo,33.0,1,1); mouth_keys(bayo,39.0,1.1,3.5); mouth_keys(bayo,43.8,1.1,3.5)
mouth_keys(tunde,0,1,1); mouth_keys(tunde,18.9,0.7,0.6); mouth_keys(tunde,24.08,1,1); mouth_keys(tunde,35.6,1.3,1.6)
blinks(bayo,[1.5,4.1,7.0,9.8,13.5,27.0,35.0]); blinks(tunde,[2.6,5.0,16.0,21.5,30.5,34.2,41.0]); blinks(master,[26.5,30.0,38.5,42.0])
glow(tunde.skinm,34.0,36.2,strength=12.0)
# ---- cameras: Clayrified-style fast cuts (t0,t1,pos_start,pos_end,target,lens) ----
cam=camera((0,-6,1.5),(0,0,1)); B=(-0.7,0,1.62); T=(0.7,0.1,1.42)
plan=[
 (0.0,2.0,(0,-6.2,1.7),(0,-5.6,1.6),(0,0.8,1.1),30),
 (2.0,3.8,(-0.3,-2.2,1.55),(-0.35,-2.0,1.55),(-0.7,0,1.45),50),
 (3.8,5.70,(1.1,-2.0,1.35),(1.05,-1.8,1.35),(0.7,0.1,1.25),50),
 (5.70,7.5,(-0.55,-1.3,1.66),(-0.58,-1.15,1.66),B,60),
 (7.5,9.4,(-0.2,-2.2,0.7),(-0.25,-2.0,0.75),(-0.7,0,1.35),35),
 (9.4,10.9,(-0.62,-0.9,1.66),(-0.63,-0.8,1.66),B,85),
 (10.9,12.80,(-1.9,-1.9,1.5),(-1.7,-1.9,1.5),(-0.7,0,1.35),45),
 (12.80,14.6,(1.8,-4.0,1.2),(1.2,-4.0,1.2),(1.5,0.2,0.9),35),
 (14.6,16.4,(1.2,-1.2,0.5),(0.95,-1.2,0.5),(1.1,0.1,0.6),40),
 (16.4,18.63,(0.6,-1.7,1.35),(0.65,-1.5,1.35),(0.7,0.1,1.3),55),
 (18.63,20.4,(1.35,-0.75,1.45),(1.3,-0.7,1.45),(-0.6,0,1.45),45),
 (20.4,22.2,(-0.45,-1.15,1.6),(-0.47,-1.05,1.6),(-0.6,0,1.6),60),
 (22.2,24.08,(0.6,-1.15,1.38),(0.62,-1.05,1.38),(0.7,0.1,1.38),65),
 (24.08,26.0,(2.0,-4.5,1.6),(2.3,-4.3,1.6),(3.5,0.4,1.0),30),
 (26.0,27.7,(2.8,-2.3,1.3),(2.6,-2.2,1.3),(2.9,0.3,1.2),45),
 (27.7,29.21,(2.15,-1.2,1.7),(2.1,-1.1,1.7),(2.4,0.2,1.65),60),
 (29.21,31.1,(0.8,-3.6,1.4),(0.7,-3.4,1.4),(1.0,0,1.1),35),
 (31.1,33.0,(1.4,-1.1,1.62),(1.4,-1.0,1.62),(1.3,-0.3,1.62),60),
 (33.0,35.0,(-0.3,-2.4,1.4),(-0.3,-2.2,1.4),(-0.3,0,1.2),40),
 (35.0,37.1,(-0.85,-0.85,1.35),(-0.83,-0.78,1.37),(-0.6,0.05,1.4),70),
 (37.1,39.0,(0.0,-2.3,1.35),(0.0,-2.15,1.35),(-0.05,0,1.2),40),
 (39.0,41.4,(1.4,-0.9,1.62),(1.42,-0.82,1.62),(1.6,0.5,1.6),60),
 (41.4,43.8,(0.3,-3.5,1.5),(0.3,-6.0,2.1),(0.3,0.5,1.0),32),
]
cuts(cam,plan)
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
