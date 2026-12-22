import sys, importlib.util; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(WS/'Source'))
import numpy as np, b94_lib as L
sp=importlib.util.spec_from_file_location('C',WS/'Source/12-13_공통.py'); C=importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
x0,x1,z0,z1=map(int,sys.argv[1:5])
def H(p):
    V=C.load_box(p,x0,x1,z0,z1,60,190); T=C.tables(); S=~(T['air'][V]|T['plant'][V]|T['fluid'][V]|T['tree'][V]); return np.where(S.any(0),V.shape[0]-1-np.argmax(S[::-1],0)+60,0)
a=H(WS/'백업/15-1/22-7_바람벽_전/region'); b=H(L.AR)
print('전 min/max',a.min(),a.max()); print('      '+' '.join(f'{x%1000:3d}' for x in range(x0,x1)))
for k in range(z1-z0): print(z0+k,' '.join(f'{b[k,i]:3d}' if a[k,i]!=b[k,i] else '  .' for i in range(x1-x0)))
print('원래'); 
for k in range(0,z1-z0,3): print(z0+k,' '.join(f'{v:3d}' for v in a[k]))
