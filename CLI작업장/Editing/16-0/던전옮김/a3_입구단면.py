import sys; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from draw import *
def g(n):
    if n in ('air','cave_air'): return '.'
    for a, b in (('water','~'),('stairs','/'),('slab','_'),('ladder','#'),('trapdoor','T'),('lantern','*'),('door','D'),('dirt','d'),('grass_block','g'),('sand','s'),('terracotta','t'),('lever','L'),('chest','C'),('sign','S'),('leaves','l'),('_log','l')):
        if a in n: return b
    return 'x' if n != 'stone' else '%'
V, o = box(L.AR, 2112, 2700, 2210, 2745)
print('1호 동서 단면 z2722, Y78..54 (x2116–2172)'); 
for y in range(78, 53, -1): print('%3d' % y, ''.join(g(N[V[y+64, 2722-o[1], x-o[0]]]) for x in range(2116, 2173)))
for y in (72, 71, 70, 66): 
    print('1호 평면 Y', y, 'x2116–2152'); [print(z, ''.join(g(N[V[y+64, z-o[1], x-o[0]]]) for x in range(2116, 2153))) for z in range(2706, 2739, 1)]
V, o = box(L.AR, 4700, 3080, 4790, 3170)
print('2호 남북 단면 x4742, Y76..50 (z3112–3160)')
for y in range(76, 49, -1): print('%3d' % y, ''.join(g(N[V[y+64, z-o[1], 4742-o[0]]]) for z in range(3112, 3161)))
for y in (64, 63): print('2호 평면 Y', y); [print(z, ''.join(g(N[V[y+64, z-o[1], x-o[0]]]) for x in range(4730, 4756))) for z in range(3134, 3156)]
