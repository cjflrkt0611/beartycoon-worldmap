from 공 import *
V=np.load('_V.npy'); N=np.load('_N.npy'); [io.REG.get(k.split('[')[0].split(':')[-1],**(dict(q.split('=') for q in k[:-1].split('[')[1].split(',')) if '[' in k else {})) for k in json.load(open('_N_이름.json'))]
LGT.update(glow_lichen=7,candle=6); O=(3040,40,3080); P=np.load('_판.npz'); W=49; air=TT['air'][N]; wt=TT['water'][N]; ch=N!=V; nm=names(N)
c=np.argwhere(ch); print('바뀐 범위',(c.min(0)+[40,3080,3040]).tolist(),(c.max(0)+[40,3080,3040]).tolist())
op=air|TT['plant'][N]; leak=np.zeros_like(wt); near=ND.binary_dilation(ch,iterations=2)
for ax,s in ((0,1),(1,1),(1,-1),(2,1),(2,-1)): leak|=wt&np.roll(op,s,ax)
leak&=near; print('물이 샐 자리',int(leak.sum()),[(x+3040,y+40,z+3080) for y,z,x in np.argwhere(leak)][:6])
w=np.load('_우물굴.npy'); print('우물 동굴 안 바뀜',int((ch&w).sum()),'우물굴에서 가장 가까운 바뀐 칸 거리',round(float(ND.distance_transform_edt(~w)[ch].min()),1))
fallb=np.isin(nm,['gravel','sand','red_sand']); q=fallb[1:]&(air|wt)[:-1]&near[1:]; print('밑 빈 자갈',int(q.sum()))
hang=np.char.find(nm,'lantern')>=0; z=[(x+3040,y+40,z+3080,nm[y,z,x],nm[y+1,z,x],nm[y-1,z,x]) for y,z,x in np.argwhere(hang&ch)]; print('등 받침',[a for a in z if not (a[4] in('iron_chain',) or a[4] not in('air','water') or a[5] not in('air','water'))])
ic=(nm=='iron_chain')&ch; u=np.argwhere(ic&np.roll(air,-1,0)); print('끊긴 사슬',len(u))
s=(90-40,3219-3080,3148-3040); D=walk(N,(50,3212-3080,3150-3040))[0]; f=lambda x,z:[int(D[y,z-3080,x-3040]) for y in range(48,62) if D[y,z-3080,x-3040]>=0][:1]
for t,x,zs in (('서쪽 못가',3168,range(3200,3210)),('굴 어귀',3180,range(3195,3206)),('못 물가',3229,range(3172,3180)),('잔교 끝',3229,[3184]),('동쪽 어귀',3276,range(3172,3182)),('동쪽 잔교',3293,[3184]),('호숫가',3314,range(3160,3180)),('다리 남쪽',3144,[3224]),('길 남쪽',3154,[3224])): print(t,x,[(a,f(x,a)) for a in zs if f(x,a)][:3])
# 길 이어짐(굴만 지나서): 광장→호수, 언덕 겉은 막고
L_=light(N); L_=L_[0] if isinstance(L_,tuple) else L_; bk=P['cave'][W+1]&air[W+1]&~(TT['air']|TT['plant']|TT['fluid'])[N[W]]; print('길 칸 가운데 빈칸 아님',collections.Counter(nm[W+1][P['bank']&P['tun']&~air[W+1]].tolist())); l=L_[W+1][bk]; print('굴 길 밝기 최소/중앙',l.min(),np.median(l),'0인 칸',int((l==0).sum()),'/',int(bk.sum()))
def fish(M):
    a=TT['air'][M]; k=np.array([x.endswith(('water[level=0]','lily_pad')) or 'seagrass' in x for x in io.REG.keys]+[False])[M]; sky=np.cumsum(~a[::-1],0)[::-1]==0; r={}
    full=lambda m:ND.minimum_filter(m.astype(np.uint8),size=(5,5))>0
    o=full(k[W])&full(k[W-1])&full(a[W+1])&full(a[W+2]); s=sky[W+1]; su=k[W]&a[W+1]; return su,o,s
for t,M in (('지금',V),('뒤',N)):
    su,o,s=fish(M); xx=np.arange(su.shape[1])+3040; print(t,'물 표면',int(su.sum()),'트인 물',int(o.sum()),'트인 물+하늘',int((o&s).sum()),'| 서쪽 못',int((o&s)[:,(xx>3158)&(xx<3185)].sum()),'굴 속',int((o&~s)[:,(xx>3165)&(xx<3285)].sum()),'동쪽 못',int((o&s)[:,(xx>=3270)&(xx<3314)].sum()))
j={**json.load(open('../37-1/자리39.json',encoding='utf8')),**json.load(open('../37-1/새벽녘안자리.json',encoding='utf8'))}
print('NPC 발밑·몸 바뀜',[a for a,p in j.items() if 3040<p[0]<3419 and 3080<p[2]<3339 and 41<p[1]<170 and ch[int(p[1])-41:int(p[1])-38,int(p[2]-3080)-1:int(p[2]-3080)+2,int(p[0]-3040)-1:int(p[0]-3040)+2].any()])

# 곧은 물가·지붕·평탄한 길
def run(m,ax):
    e=m&~np.roll(m,1,1-ax); b=0
    for l in (e if ax==1 else e.T):
        k=0
        for v in l: k=k+1 if v else 0; b=max(b,k)
    return b
nw=P['water']&P['tun']; print('굴 물가 가장 긴 곧은 선',[run(nw,0),run(nw,1),run(nw[::-1],1),run(nw[:,::-1],0)])
so=~(air|TT['plant'][N]|wt); cv_=P['cave']&air; top=np.where(cv_.any(0),134-np.argmax(cv_[::-1],0),0); th=[int(so[top[z,x]+1:,z,x].sum()) for z,x in np.argwhere(cv_.any(0))]; print('지붕 두께 최소',min(th),'3칸 미만 열',sum(a<3 for a in th))
ly=np.zeros_like(air); ly[:W+1]=so[:W+1]; M_=N.copy(); so2=~(TT['air']|TT['plant']|TT['fluid'])[N]; st2=so2[W]&~so2[W+1]&~so2[W+2]|(np.char.endswith(nm[W+1],'_slab')&~so2[W+2]&~so2[W+3]); l_,_=ND.label(st2); a_=l_[3214-3080,3153-3040]; print('Y90 높이로만 이어짐: 광장→서쪽 못가',a_>0 and (l_[3200-3080:3211-3080,3168-3040]==a_).any(),'→ 큰 못',(l_[3170-3080:3180-3080,3229-3040]==a_).any(),'→ 호숫가',(l_[3160-3080:3178-3080,3308-3040]==a_).any())

nv=names(V); NATL=['stone','andesite','diorite','granite','tuff','dirt','grass_block','coarse_dirt','gravel','moss_block','rooted_dirt','air','cave_air','sand','clay','deepslate','podzol']
b_=ch&~np.isin(nv,NATL)&~TT['plant'][V]&~TT['tree'][V]&~np.char.endswith(nv,'_ore'); q=np.argwhere(b_); print('지은 것이 바뀌는 칸(광장 포함)',collections.Counter(nv[tuple(q.T)].tolist()).most_common(20)); print('  그 범위',(q.min(0)+[40,3080,3040]).tolist(),(q.max(0)+[40,3080,3040]).tolist(),'수로 띠(z3215~3223) 밖',[(int(x)+3040,int(y)+40,int(z)+3080,nv[y,z,x]) for y,z,x in q if not 3215<=z+3080<=3223][:20])
