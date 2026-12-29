import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math
from pstudio import *
reset()
bayo=Character('Bayo',glaze('bayo_tunic',COBALT,pattern=('stripes',GOLD,5)),mustache=True,x=-0.45,rotz=math.radians(-25))
tunde=Character('Tunde',glaze('tunde_tunic',WHITE,pattern=('floral',COBALT,7)),belly=0.06,height=0.85,x=0.45,rotz=math.radians(25),sash=glaze('sash',ORANGE))
master=Character('Master',glaze('m_robe',PURPLE,pattern=('dots',GOLD,9)),hair='bald',hair_color=WHITE,beard=True,x=1.4,y=0.8,rotz=math.radians(30))
bayo.strips([(1,'Idle_Talking_Loop',10)]); tunde.strips([(1,'Idle_Loop',10)]); master.strips([(1,'Walk_Formal_Loop',10)])
bpy.ops.mesh.primitive_plane_add(size=30); g=bpy.context.object; g.data.materials.append(glaze('ground',(0.72,0.6,0.45),rough=0.5,coat=0.2))
porcelain_world(); light_rig()
camera((0.4,-4.4,1.3),(0.4,0,0.9),lens=42)
render_settings(540,960,samples=20)
bpy.context.scene.frame_set(20)
bpy.context.scene.render.filepath='/tmp/look.png'; bpy.ops.render.render(write_still=True)
