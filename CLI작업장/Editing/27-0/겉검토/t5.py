from g10_세부 import *; import hashlib,time
for n in('prismarine_bricks','lapis_block','orange_terracotta','yellow_terracotta','gold_block','blue_terracotta','cyan_terracotta','smooth_quartz'): print(n,[round(c) for c in color_of(n)])
for n in('r.9.6.mca','r.9.7.mca','r.10.6.mca'): p=Path(L.AR)/n; print(n,hashlib.md5(p.read_bytes()).hexdigest(),time.ctime(p.stat().st_mtime))
print('탑 밑 빈 칸(|u|6~13)',sum(sym(k,sg*u,w,y)=='.' for k in range(4) for sg in(1,-1) for u in range(6,14) for w,y in((137,3),(138,3),(138,2))),'/192')
print('서쪽 돌바늘 뜬 칸',[(x+4968,z+3493) for x in range(-163,-153) for z in range(-48,-37) if NM[V[-15+64,z+250,x+250]]=='cut_sandstone' and a[-16+64,z+250,x+250]])
print('문 앞 벽 y4 w98 네 면',[''.join(sym(k,u,98,8) for u in range(-6,7)) for k in range(4)],'전',[''.join('.' if T['air'][O[72,rot(k,u,98)[1]+250,rot(k,u,98)[0]+250]] else '#' for u in range(-6,7)) for k in range(4)])
