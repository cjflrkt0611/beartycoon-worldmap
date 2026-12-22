import sys, importlib.util; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
sp=importlib.util.spec_from_file_location('C',WS/'Source/12-13_공통.py'); C=importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
x0,x1,z0,z1,y0,y1=map(int,sys.argv[1:7]); V=C.load_box(L.AR,x0,x1,z0,z1,y0,y1); ch={}; pool=iter('#ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789@$%&*+=?!<>/|^:;가나다라마바사아자차카타파하거너더러머버서어저처커터퍼허')
for y in range(y0,y1):
    print('y',y,'x',x0)
    for k in range(z1-z0):
        r=''
        for i in V[y-y0,k]:
            n=io.REG.keys[i].replace('minecraft:','')
            if n in('air','cave_air'): r+='.'; continue
            if n.startswith('water'): r+='~'; continue
            if n not in ch: ch[n]=next(pool)
            r+=ch[n]
        print(z0+k,r)
for n,c in ch.items(): print(c,n)
