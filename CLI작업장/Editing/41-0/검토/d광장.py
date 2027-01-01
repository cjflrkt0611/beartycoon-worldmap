from 기본 import *
S={'air':'.','water':'~','stone_bricks':'#','mossy_stone_bricks':'%','cobblestone':'c','mossy_cobblestone':'C','grass_block':'g','dirt':'d','stone_brick_slab':'-','mossy_stone_brick_slab':'-','mossy_cobblestone_slab':'-','cobblestone_slab':'-','short_grass':'"','lantern':'L','stone_brick_wall':'w','spruce_fence':'f','stone':'s','gravel':'v','spruce_slab':'=','stripped_spruce_log':'P','stone_brick_stairs':'/','moss_block':'m','andesite':'a','tuff':'t'}
oth=set()
def ch_(M,y,z,x):
    t=NM[M[y-OY,z-OZ,x-OX]]
    if t not in S: oth.add(t)
    return S.get(t,'?')
for y in (89,90,91,92):
    print('y',y,'  x3138~3176  지금 | 뒤')
    for z in range(3206,3229): print(z,''.join(ch_(V,y,z,x) for x in range(3138,3177)),'|',''.join(ch_(N,y,z,x) for x in range(3138,3177)))
print(oth)
near=ND.binary_dilation(N!=V,np.ones((3,3,3))); n=NM[N]; fl=np.isin(n,['cornflower','oxeye_daisy','dandelion','poppy','azure_bluet','short_grass','tall_grass','fern','bush']); soil=np.isin(n,['grass_block','dirt','coarse_dirt','podzol','rooted_dirt','moss_block'])
up=m(lambda a,b:'half=upper' in b)[N]
for p in np.argwhere(fl&near&~up&~np.roll(soil,1,0)):
    q=tuple(p); print(C(p),n[q],'전',NM[V[q]],'밑',n[p[0]-1,p[1],p[2]],'전밑',NM[V[p[0]-1,p[1],p[2]]],'위',n[p[0]+1,p[1],p[2]],'이웃 빈칸',[ (d) for d in((0,1),(0,-1),(1,0),(-1,0)) if AIRt[N[p[0],p[1]+d[0],p[2]+d[1]]]])
# 땅속에 묻힌 풀이 굴 벽으로 드러난 곳
s=~AIRt[N]; cave=ND.label(AIRt[N][50])[0]
roofd=np.cumsum(s[::-1],0)[::-1]-s; q=fl&near&(roofd>=3)&(N==V); print('굴 둘레에 묻힌 옛 풀',int(q.sum()),[(C(p),n[tuple(p)]) for p in np.argwhere(q)][:30])
