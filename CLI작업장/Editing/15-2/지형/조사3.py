import sys,json; sys.path.insert(0,'Source')
import numpy as np, b94_lib as L, b31_io as io
bx=json.load(open('Editing/15-1/나무시안/설치상자.json',encoding='utf8'))
for b in (bx if isinstance(bx,list) else bx.get('상자',[])):
    x0,z0,x1,z1=b['box'][:4]
    if x1>=3150 and x0<=3310 and z1>=2250 and z0<=2400: print('설치상자',b)
V,(X0,Z0)=L.read_box(3195,2316,3232,2332); nm=io.REG.names
ab={'air':'.','cave_air':',','water':'~','cobblestone_wall':'W','mossy_cobblestone':'M','cobblestone':'C','grass_block':'g','dirt':'d','stone':'s','stone_bricks':'B','short_grass':"'",'shroomlight':'L','ochre_froglight':'F','andesite':'a','tuff':'t','gravel':'v','moss_carpet':'m','coarse_dirt':'c','dirt_path':'p'}
for z in (2320,2324,2328):
  print('z',z,'x3195->3232')
  for y in range(92,66,-1):
    print(f'{y:3d}', ''.join(ab.get(nm[V[y+64,z-Z0,x-X0]], '?') for x in range(3195,3233)))
