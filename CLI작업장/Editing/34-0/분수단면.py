from 공 import *
b=(3068,3166,3170,3268,74,150); V=rdw(*b); O=(b[0],b[4],b[2]); K=np.array(io.REG.keys+['?']).astype(str); G=lambda x,y,z:K[V[y-O[1],z-O[2],x-O[0]]].replace('minecraft:','').replace('waterlogged=','w=')
for x,z in((3114,3211),(3109,3216),(3113,3215),(3121,3223)):
    print('==',x,z); [print('  ',y,G(x,y,z)) for y in range(106,84,-1)]
print('기둥 옆 칸 y89~91', [G(3114+dx,y,3211+dz)[:22] for y in(89,90) for dx,dz in((1,0),(-1,0),(0,1),(0,-1))])
print('두 칸 돌 옆 y101~104',[(y,dx,dz,G(3113+dx,y,3215+dz)[:40]) for y in(101,102,103,104) for dx,dz in((1,0),(-1,0),(0,1),(0,-1),(1,1))])
for x,y,z in((3117,92,3193),(3138,92,3205),(3095,92,3212),(3078,92,3237),(3118,92,3250),(3116,92,3251),(3128,92,3255),(3129,92,3255),(3130,92,3254),(3105,93,3261),(3114,100,3211),(3143,91,3203),(3105,95,3177),(3098,99,3180)):
    print((x,y,z),[G(x,q,z) for q in(y+2,y+1,y,y-1,y-2)])
# z 단면(z=3219) 문자 그림
nm=names(V); ab={'air':' ','cave_air':' ','water':'~','stone_bricks':'#','cracked_stone_bricks':'#','mossy_stone_bricks':'m','chiseled_stone_bricks':'C','stone_brick_wall':'|','mossy_stone_brick_wall':'|','lantern':'L','stone_brick_stairs':'/','polished_andesite':'P'}
for z in(3219,3215,3211):
    print('z',z)
    for y in range(132,84,-1):
        r=''
        for x in range(3092,3143):
            k=G(x,y,z); q=nm[y-O[1],z-O[2],x-O[0]]; r+='_' if 'slab' in q and 'type=bottom' in k else '^' if 'slab' in q and 'type=top' in k else ab.get(q,'?')
        if r.strip(): print(y,r)
