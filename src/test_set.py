import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math
from pstudio import *
reset()
bayo=Character('Bayo',glaze('bayo_tunic',COBALT,pattern=('stripes',GOLD,5)),mustache=True,x=-0.6,rotz=math.radians(-25))
tunde=Character('Tunde',glaze_tex('tunde_tunic','floral.jpg',scale=3.0),belly=0.06,height=0.85,x=0.6,rotz=math.radians(25),sash=glaze('sash',ORANGE))
master=Character('Master',glaze('m_robe',PURPLE,pattern=('dots',GOLD,9)),hair='bald',hair_color=WHITE,beard=True,x=1.9,y=0.6,rotz=math.radians(40))
bayo.strips([(1,'Idle_Talking_Loop',10)]); tunde.strips([(1,'Idle_Loop',10)]); master.strips([(1,'Walk_Formal_Loop',10)])
village(); light_rig()
camera((0.3,-5.2,1.4),(0.3,0,1.0),lens=36)
render_settings(540,960,samples=20)
bpy.context.scene.frame_set(20)
bpy.context.scene.render.filepath='/tmp/set.png'; bpy.ops.render.render(write_still=True)
