from 자동 import *; from pathlib import Path
sys.path.insert(0,'../32-0')
M=[(4742,3158),(1838,4454),(590,1406),(3062,3758),(4382,1118),(350,3134),(1646,350),(5630,1838),(5582,4070)]
for k,(x,z) in enumerate(M):
    if len(sys.argv)>1 and str(k+1) not in sys.argv[1:]: continue
    print(f'\n######## 기계 {k+1} ({x},{z})'); r=run('기계철거',x-70,x+70,z-70,z+70,-50,150,most=8)
