import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../37-1'); from 눈그림 import *; from 놓기 import 판
H44='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing/44-0/'
cx,cz=2340,3460; P=판(cx-150,cx+150,cz-150,cz+150,-40,80); T=sys.argv[1]; sc=None; import time; t0=time.time(); sc=GD.Sc(P.V,P.O); print('장면',time.time()-t0)
from PIL import Image as I_
O=[]
for (x,z),(lx,lz) in (((2290,3462),(2350,3455)),((2345,3500),(2340,3440)),((2375,3430),(2330,3470)),((2300,3400),(2340,3470))):
    y=P.y(x,z)+1+1.62; O.append(그림(P.V,P.O,(x,y,z),(lx,P.y(lx,lz)+2,lz),70,(900,560),2,sc=sc)); print(time.time()-t0)
J_=I_.new('RGB',(1806,1126)); [J_.paste(o,(i%2*903,i//2*563)) for i,o in enumerate(O)]; J_.save(T,quality=88)
