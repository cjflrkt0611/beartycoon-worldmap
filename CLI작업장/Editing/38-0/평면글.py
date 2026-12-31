"""안_*.npz 한 층을 글자로. python 평면글.py <번호> <y>"""
from 실내 import *
i,y=int(sys.argv[1]),int(sys.argv[2]); z=np.load(f'안_{i}.npz',allow_pickle=True); V,O,K=z['V'],z['O'],[str(k).split('[')[0] for k in z['keys']]; k=y-O[1]
def g(a,b,c):
    if a in('air','cave_air'): return ('.' if b in('air','cave_air','lantern','iron_chain') else '-' if 'slab' in b else 'g' if 'glass' in b or 'pane' in b else '^')
    for q,s in(('glass','g'),('pane','g'),('door','D'),('ladder','H'),('_bed','B'),('carpet',','),('log','#'),('terracotta','#'),('brick','#'),('barrel','b'),('chest','c'),('shelf','s'),('stairs','h'),('slab','t'),('planks','#'),('hay','y'),('fire','F'),('furnace','F')): 
        if q in a: return s
    return 'o'
print('     '+''.join(str(x%10) for x in range(V.shape[2])))
for r in range(V.shape[1]): print(f'{r:3d}  '+''.join(g(K[V[k,r,c]],K[V[k+1,r,c]],0) for c in range(V.shape[2])))
