import numpy as np, collections
D=np.load('판독.npz'); OX,OZ=[int(v) for v in D['origin']]; gn=D['gnames']; G=D['G']; GB=D['GB']; ART=D['ART']
def cnt(x0,z0,x1,z1):
    sl=(slice(z0-OZ,z1-OZ),slice(x0-OX,x1-OX)); return collections.Counter(str(gn[i]) for i in GB[sl].ravel() if i>=0).most_common(6)
print('서 램프 바닥', cnt(2455,3283,2565,3300)); print('서 단', cnt(2568,3285,2603,3350)); print('북동 램프', cnt(3580,2780,3600,2845)); print('북동 단', cnt(3545,2852,3605,2890)); print('북동 착지', cnt(3605,2750,3715,2780))
# 서 단 글자
for z in range(3280,3352,3):
    print(z, ''.join(('A' if ART[z-OZ,x-OX] else {'grass_block':'.','dirt_path':'=','mud_brick_slab':'s','stone':'#','gravel':':','dirt':'d','coarse_dirt':'c','stone_bricks':'B','cobblestone':'o'}.get(str(gn[GB[z-OZ,x-OX]]),'?'))+f'{G[z-OZ,x-OX]%100:02d}' for x in range(2556,2616,3)))
