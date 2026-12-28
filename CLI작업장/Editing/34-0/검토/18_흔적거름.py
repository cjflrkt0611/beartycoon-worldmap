import json,glob
R=[]
for f in glob.glob('_흔적*.json'): R+=json.load(open(f,encoding='utf8'))
tree={'spruce_wood','oak_log','spruce_log','oak_fence','spruce_fence','dark_oak_log','dark_oak_planks','stripped_spruce_wood'}
R=[r for r in R if not set(a for a,b in r['c'])<=tree and not any('wool' in a for a,b in r['c'])]
R.sort(key=lambda r:(r['z'][0]//100,r['x'][0]))
from collections import Counter
lad=[r for r in R if any(a in('ladder','dirt_path','scaffolding','rail','torch','wall_torch') for a,b in r['c'])]
print('사다리·흙길·횃불 들어간 덩이',len(lad)); [print(' ',r['n'],'x%d-%d y%d-%d z%d-%d'%(*r['x'],*r['y'],*r['z']),r['c']) for r in lad]
print('나머지(z1660↑ 또는 y<125)'); 
for r in R:
    if r in lad: continue
    if r['z'][0]>=1660 or r['y'][0]<125: print(' ',r['n'],r['vis'],'x%d-%d y%d-%d z%d-%d'%(*r['x'],*r['y'],*r['z']),' '.join(f'{a}:{b}' for a,b in r['c']))
