exec(open('검토/공.py',encoding='utf8').read().split('SMALL=')[0])
from collections import Counter
import json as _j
b=(5000,5085,1955,2045,-60,130); O=(b[0],b[4],b[2]); V=rdw(*b); A=CC.C.load_box(OLD,*b)[:V.shape[0],:V.shape[1],:V.shape[2]]
d=np.argwhere(V!=A); print('옛 광6 둘레 다른 칸',len(d),Counter(io.REG.keys[int(A[tuple(q)])]+'→'+io.REG.keys[int(V[tuple(q)])] for q in d).most_common(12)); c=d[:,[2,0,1]]+np.array(O); m=((c>=[5010,18,1965])&(c<=[5075,92,2035])).all(1); print(' 옛 자리 상자 안',int(m.sum()),c[m][:20].tolist())
nm=names(V); print(' 우리 재료 남음',{k:int((nm==k).sum()) for k in('rail','barrel','lantern','iron_chain','white_wool','white_terracotta','spruce_planks','stripped_spruce_log','stone_bricks','dark_oak_planks','gravel')}, '짓기 전', {k:int((names(A)==k).sum()) for k in('rail','barrel','lantern','stone_bricks','gravel')})
SITE['광6']=((4312,-7,1928),'west',None)
SHP={'north_south':('north','south'),'east_west':('east','west')}
for n,(P,f,_) in SITE.items():
    O=(P[0]-35,P[1]-10,P[2]-35); V=rdw(P[0]-35,P[0]+36,P[2]-35,P[2]+36,P[1]-10,P[1]+20); s=VEC[f]; l=L_(V,O,P[0]+2*s[0],P[1],P[2]+2*s[1],f)
    u_=VEC[l.D['right']]; v_=VEC[l.D['inn']]
    rl=np.argwhere(names(V)=='rail'); R={}
    for y,z,x in rl:
        dx,dz=x+O[0]-l.x,z+O[2]-l.z; R[(dx*u_[0]+dz*u_[1],y+O[1]-l.y,dx*v_[0]+dz*v_[1])]=io.REG.keys[int(V[y,z,x])]
    u0=sorted(k[2] for k in R if k[0]==0 and k[1]==0); br=sorted(k[0] for k in R if k[2]==u0[0] and k[1]==0) if u0 else []
    other=[k for k in R if not((k[0]==0 and k[1]==0) or (k[2]==u0[0] and k[1]==0))]
    # 이어짐
    bad=[]; w={v:k for k,v in {}.items()}
    for (u,h,v),k in R.items():
        sh=k.split('shape=')[1].split(',')[0].rstrip(']').replace('ascending_',''); E=SHP.get(sh) or sh.split('_')
        for e in E:
            dx,dz=VEC[e]; q=(u+dx*u_[0]+dz*u_[1],h,v+dx*v_[0]+dz*v_[1])
            if q not in R: bad.append(((u,h,v),e,l.g(*q)))
        if l.soft(u,h-1,v) or l.g(u,h-1,v).endswith('_slab'): bad.append(((u,h,v),'밑',l.g(u,h-1,v)))
        if not(l.air(u,h+1,v)): bad.append(((u,h,v),'위 막힘',l.g(u,h+1,v)))
    print('==',n,'레일',len(R),'가운데 줄 v',u0[0],'~',u0[-1],'빠진 칸',[v for v in range(u0[0],u0[-1]+1) if v not in u0],'갈래 u',br[0],'~',br[-1],'그 밖',other,'끝·받침',bad)
    e=br[-1]+1; print('   막음',[[l.g(e,h,v) for v in range(u0[0]-1,u0[0]+2)] for h in(-1,0,1)])
    for v in range(u0[0]-2,u0[-1]+3): print('  v%3d'%v,'|',' '.join(l.g(u,-1,v)[:15].ljust(15) for u in range(-4,9 if v<=u0[0]+2 else 5)),'|', ' '.join('R' if l.g(u,0,v)=='rail' else '.' if l.air(u,0,v) else '#' if not l.soft(u,0,v) else 'p' for u in range(-4,9)))
