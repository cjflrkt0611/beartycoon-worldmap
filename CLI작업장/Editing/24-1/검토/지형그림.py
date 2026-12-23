"""정본에서 다시 읽어 전/후 그림. 인자: 번호 보기"""
import sys,pathlib; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent))
from 입구쓰기 import *
C=importlib.import_module('12-13_공통'); k=int(sys.argv[1]); w=sys.argv[2]; sx,sy,sz,p=SITE[k]; N=44
src=L.AR if not w.startswith('전') else pathlib.Path('백업/15-1/24-1_사당입구_전/region').resolve()
V=C.load_box(src,sx-N,sx+N+1,sz-N,sz+N+1,sy-20,sy+45).copy()
E={'북턱':((-19,5,-12),(-11,1.5,-23),75),'전북턱':((-19,5,-12),(-11,1.5,-23),75),'북턱2':((13,5,-14),(2,2,-25),75),'전북턱2':((13,5,-14),(2,2,-25),75),'앞':((4,4,38),(0,8,0),72),'옆':((38,12,14),(0,3,0),68),'위':((0.1,43,24),(0,0,2),88),'뒤':((-14,9,-38),(0,5,0),70),'왼턱':((-30,4,26),(-8,2,4),75),'전위':((0.1,43,24),(0,0,2),88),'전옆':((38,12,14),(0,3,0),68)}[w]
q=M(X=N,Z=N,Y0=20,Y1=45,ground=False); q.V=V; shot(q,E[0],E[1],size=(640,520),fov=E[2],sun=(.7,.55,.75)).save(H/f'지형_{k}_{w}.png')
