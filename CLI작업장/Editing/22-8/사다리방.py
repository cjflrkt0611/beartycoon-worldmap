"""사다리마다 둘레 평면: 발 높이 칸. ' '=바닥 없음 '.'=설 수 있음 H 사다리. python 사다리방.py x,y,z,길이,반지름 [층마다=1]"""
import sys, importlib.util; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
sp=importlib.util.spec_from_file_location('C',WS/'Source/12-13_공통.py'); C=importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
def ch(k):
    n=k.replace('minecraft:','').split('[')[0]
    if n.endswith('air'): return '.'
    if n=='ladder': return 'H'
    for a,b in (('_door','D'),('trapdoor','t'),('lantern','o'),('torch','o'),('chain','|'),('stairs','s'),('slab','_'),('fence','f'),('_wall','f'),('glass','w'),('bars','f'),('chest','c'),('barrel','c'),('bookshelf','b'),('bed','e'),('carpet',','),('pressure','.')):
        if a in n: return b
    if n in('oak_log',) or n.endswith('_log'): return 'O'
    if n.endswith('planks'): return 'P'
    if 'brick' in n: return 'B'
    if 'copper' in n: return 'U'
    if 'sandstone' in n: return 'S'
    return '#'
for a in sys.argv[1:]:
    x,y,z,h,r=map(int,a.split(',')); x0,x1,z0,z1=x-r,x+r+1,z-r,z+r+1; V=C.load_box(L.AR,x0,x1,z0,z1,y-2,y+h+6); K=io.REG.keys; M=np.vectorize(lambda i:ch(K[i]))(V)
    print('=====',a,'H',K[V[2,r,r]].split('[')[1][:14],'x0',x0,'z0',z0)
    air=np.isin(M,list('.Ho,|')); prev=None
    fl=[]
    for q in range(1,h+5):
        near=[(M[q-1,r+dz,r+dx] not in '.Ho|,t') and air[q,r+dz,r+dx] and air[q+1,r+dz,r+dx] for dz in(-1,0,1) for dx in(-1,0,1)]
        if sum(near)>=1: fl.append(q)
    print('층',[q+y-2 for q in fl])
    rows={}
    for q in fl:
        g=[''.join(' ' if M[q,i,j]=='.' and air[q-1,i,j] else M[q,i,j] for j in range(2*r+1)) for i in range(2*r+1)]; rows[q+y-2]=g
    ks=list(rows)
    for s in range(0,len(ks),6):
        print('     '+'  '.join(f'y{k}'.ljust(2*r+1) for k in ks[s:s+6]))
        for i in range(2*r+1): print(str(z0+i)[-4:].rjust(5)+'  '.join(rows[k][i] for k in ks[s:s+6]))
