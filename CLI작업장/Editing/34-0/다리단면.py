from 공 import *
for t,b,ax in(('북서-서 z1700~1706',(4629,4644,1700,1707,136,150),'z'),('가운데-남 z2040~2045',(5048,5063,2040,2046,143,155),'z'),('북서-서 가운데 z1812~1828',(4624,4643,1812,1829,128,136),'z'),('남-남동 끝',(5244,5257,2168,2185,138,150),'x')):
    V=rdw(*b); print('==',t); 
    ks=np.array(io.REG.keys)
    if ax=='z' and '가운데 z' not in t:
        for z in range(V.shape[1]):
            for y in range(V.shape[0]):
                r=[(x+b[0],str(ks[V[y,z,x]]).replace('minecraft:','')) for x in range(V.shape[2]) if V[y,z,x]!=AIR]
                if r: print(z+b[2],y+b[4],r[:3],'…' if len(r)>4 else '',r[-2:],len(r))
    else:
        W=names(V); 
        for y in range(V.shape[0]): 
            m=W[y]!='air'
            if m.any(): print('y',y+b[4]); [print('  ',z+b[2],''.join({'spruce_planks':'P','spruce_slab':'s','spruce_fence':'f','lantern':'L','air':'.','stripped_spruce_log':'O','stone_brick_stairs':'v'}.get(str(c),'#') for c in W[y,z])) for z in range(W.shape[1])]
