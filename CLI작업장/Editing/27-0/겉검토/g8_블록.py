"""계단 모양·방향, 뜬 덩이, 받침, 물, 뚫린 틈, 속 변경, 기둥-천장, 빛"""
from g2_그래프 import *
V=full(); O=full('겉_지금'); nm=io.REG.names; pr=io.REG.props; NM=np.array(nm+['?']); T=C.tables(); air=T['air'][V]; ch=V!=O; N=NM[V]
Wp=lambda p:(int(p[2])-250,int(p[0])-64,int(p[1])-250)
D={'south':(1,0),'north':(-1,0),'east':(0,1),'west':(0,-1)}; OPP={'south':'north','north':'south','east':'west','west':'east'}; CCW={'north':'west','west':'south','south':'east','east':'north'}
def fold(L):  # 네 면으로 접어 세기
    c=Counter()
    for x,y,z in L: c[(y,)+tuple(sorted((abs(x),abs(z)),reverse=True))]+=1
    return c
sts=np.char.endswith(N,'_stairs'); def_=None
def s_at(y,z,x):
    i=V[y,z,x]; return pr[i] if nm[i].endswith('_stairs') else None
def expect(y,z,x):
    p=s_at(y,z,x); f,h=p['facing'],p['half']
    can=lambda d:(lambda q: q is None or q['facing']!=f or q['half']!=h)(s_at(y,z+D[d][0],x+D[d][1]))
    q=s_at(y,z+D[f][0],x+D[f][1])
    if q and q['half']==h and D[q['facing']][0]*D[f][0]+D[q['facing']][1]*D[f][1]==0 and can(OPP[q['facing']]): return 'outer_left' if q['facing']==CCW[f] else 'outer_right'
    q=s_at(y,z-D[f][0],x-D[f][1])
    if q and q['half']==h and D[q['facing']][0]*D[f][0]+D[q['facing']][1]*D[f][1]==0 and can(q['facing']): return 'inner_left' if q['facing']==CCW[f] else 'inner_right'
    return 'straight'
bad=[];rv=[];rt=[]
opn=air|np.isin(N,['short_grass','dead_bush'])
for y,z,x in np.argwhere(sts&ch):
    p=pr[V[y,z,x]]; e=expect(y,z,x)
    if p['shape']!=e: bad.append((Wp((y,z,x)),e))
    f=D[p['facing']]; hi=(y,z+f[0],x+f[1]); lo=(y,z-f[0],x-f[1])
    if opn[hi] and not opn[lo] and not sts[lo]: (rv if p['half']=='bottom' else rt).append(Wp((y,z,x)))
print('바뀐 계단',int((sts&ch).sum()),'이음 모양 틀림',len(bad),Counter(e for _,e in bad)); 
for k,c in sorted(fold([b for b,_ in bad]).items()): print('   ',k,c,[e for b,e in bad if fold([b])==Counter({k:1})][:4])
print('거꾸로(아래 계단)',len(rv)); [print('   ',k,c) for k,c in list(sorted(fold(rv).items()))[:40]]
print('거꾸로(위 계단)',len(rt)); [print('   ',k,c) for k,c in list(sorted(fold(rt).items()))[:40]]
# 뜬 덩이
lab,_=ndi.label(~air); c=np.bincount(lab.ravel()); c[0]=0; fl=(lab>0)&(lab!=c.argmax()); q=fl&ndi.binary_dilation(ch,np.ones((3,3,3))); print('면 이음 끊긴 칸(바뀐 곳 둘레)',int(q.sum()),Counter(N[q]).most_common(8)); L=np.unique(lab[q]); 
for l in L[:20]: p=np.argwhere(lab==l); print('   ',len(p),Wp(p[0]),Counter(N[lab==l]).most_common(3))
# 받침이 필요한 블록
B=np.zeros_like(air); B[1:]=air[:-1]; need=['campfire','soul_campfire','candle','lily_pad','decorated_pot','cactus','dead_bush','short_dry_grass','tall_dry_grass','short_grass','sand']; q=np.isin(N,need)&B; print('밑이 빈 받침 블록',int(q.sum()),[(Wp(p),N[tuple(p)]) for p in np.argwhere(q)[:10]])
dn=np.roll(N,1,0); q=np.isin(N,['dead_bush','short_dry_grass','tall_dry_grass','cactus','short_grass'])&ndi.binary_dilation(ch,np.ones((3,1,1)))&~np.isin(dn,['sand','red_sand','terracotta','dirt','grass_block','cactus','coarse_dirt']); print('풀·선인장 밑이 모래·흙 아님',int(q.sum()),[(Wp(p),N[tuple(p)],dn[tuple(p)]) for p in np.argwhere(q)[:12]])
q=(N=='lily_pad')&(dn!='water'); print('물 위 아닌 연잎',int(q.sum()))
U=np.zeros_like(air); U[:-1]=air[1:]; q=np.isin(N,['lantern','iron_chain','soul_lantern'])&U; print('위가 빈 매단 등·사슬',int(q.sum()),[(Wp(p),nm[V[tuple(p)]],pr[V[tuple(p)]]) for p in np.argwhere(q)[:6]])
w=N=='water'; lk=[]
for ax,sh in((0,1),(1,1),(1,-1),(2,1),(2,-1)):
    a=np.roll(air,sh,ax)&w if ax else np.roll(air,1,0)&w
    lk+=[Wp(p) for p in np.argwhere(a)]
print('공기와 맞닿은 물(옆·아래)',len(lk),lk[:8]); 
q=w&np.roll(sts|np.char.endswith(N,'_slab'),1,0); print('물 밑이 계단·반블록',int(q.sum()))
print('등불 옛것 옆 막힘', Counter(NM[V[ch&np.isin(NM[O],['lantern','iron_chain'])]]).most_common(6))
