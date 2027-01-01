"""41-0 물길 동굴 꾸미기: 다리 2, 낚시 잔교 3, 등, 풀, 이끼. 합_물길동굴.npz"""
from 동굴 import *
LGT.update(glow_lichen=7,candle=6); rng=np.random.default_rng(4100); A=lambda m:TT['air'][m]
ks=np.array(io.REG.keys+['?']); print([k for k in io.REG.keys if k.split('[')[0].endswith((':lantern',':iron_chain','spruce_slab','stone_brick_slab','glow_lichen',':candle',':spruce_fence'))][:14])
def put(x,y,z,n,**p): N[y-O[1],z-O[2],x-O[0]]=S(n,**p)
def at(x,y,z): return N[y-O[1],z-O[2],x-O[0]]
kinds=collections.Counter()
# 다리
for xs in (range(3143,3146),range(3152,3157)):
    for x in xs:
        zs=[z for z in range(3210,3228) if water[z-O[2],x-O[0]]]; 
        for z in range(zs[0]-1,zs[-1]+2):
            rim=z<zs[0] or z>zs[-1]; n='mossy_stone_brick_slab' if rng.random()<.22 else 'stone_brick_slab'; put(x,90,z,n,type='bottom' if rim else 'top',waterlogged='false'); [put(x,y,z,'air') for y in (91,92) if not A(at(x,y,z))]
# 잔교: 북쪽 물가에서 남쪽으로
def pier(x0,ln,seed):
    zs=[z for z in range(3160,3225) if water[z-O[2],x0-O[0]] and bank[z-1-O[2],x0-O[0]]]; z0=zs[0]-1
    for x in range(x0-1,x0+2):
        for z in range(z0,z0+ln+1):
            if N[90-O[1],z-O[2],x-O[0]]!=AIR and not TT['plant'][at(x,90,z)]: continue
            put(x,90,z,'spruce_slab',type='bottom',waterlogged='false')
    for x in (x0-2,x0+2):
        for z in (z0+ln-3,z0+ln):
            if not water[z-O[2],x-O[0]]: continue
            y=89
            while TT['water'][at(x,y,z)]: put(x,y,z,'stripped_spruce_log',axis='y'); y-=1
            put(x,90,z,'stripped_spruce_log',axis='y')
            if z==z0+ln: put(x,91,z,'lantern',hanging='false',waterlogged='false')
    put(x0-1,91,z0+1,'air'); print('잔교',x0,z0,'~',z0+ln); return x0,z0,z0+ln
PI=[pier(3168,4,1),pier(3229,6,2),pier(3293,6,3)]
# 굴 등: 길 위 천장에서 사슬로
nb=bank&tun&(side>0); zzb,xxb=np.nonzero(nb); sb=i[zzb,xxb]; last=-99; lamps=[]
for s in range(0,len(C),1):
    if not mo+4<C[s,0]<mi-3 or s*.25-last<6.5: continue
    c=np.nonzero(sb==s)[0]
    if not len(c): continue
    k_=c[np.argmin(abs(sd[zzb[c],xxb[c]]-1.6))]; z_,x_=zzb[k_],xxb[k_]; c_=N[W+1:,z_,x_]; top=int(np.argmax(~A(c_)))+W   # 천장 바로 밑 칸
    lo=min(top,max(W+5,top-4)); 
    if top-W<4: continue
    for h in range(lo+1,top+1): N[h,z_,x_]=S('iron_chain',axis='y',waterlogged='false')
    N[lo,z_,x_]=S('lantern',hanging='true',waterlogged='false'); lamps.append((int(x_)+O[0],lo+O[1],int(z_)+O[2])); last=s*.25
# 못 가운데 높은 등 셋
for x,z in ((3221,3189),(3236,3191),(3213,3190)):
    c_=N[W+1:,z-O[2],x-O[0]]; top=int(np.argmax(~A(c_)))+W; lo=max(W+6,top-3)
    for h in range(lo+1,top+1): N[h,z-O[2],x-O[0]]=S('iron_chain',axis='y',waterlogged='false')
    N[lo,z-O[2],x-O[0]]=S('lantern',hanging='true',waterlogged='false'); lamps.append((x,lo+O[1],z))
# 밖 등: 물가 길 바깥쪽
for x,z in ((3163,3208),(3283,3176),(3304,3175),(3283,3198)):
    zc=min(range(z-5,z+6),key=lambda q:(not(bank[q-O[2],x-O[0]] and A(at(x,90,q)) ),abs(sd[q-O[2],x-O[0]]-3.4)))
    if bank[zc-O[2],x-O[0]]: put(x,90,zc,'spruce_fence',north='false',south='false',east='false',west='false',waterlogged='false'); put(x,91,zc,'spruce_fence',north='false',south='false',east='false',west='false',waterlogged='false'); put(x,92,zc,'lantern',hanging='false',waterlogged='false'); lamps.append((x,92,zc))
print('등',len(lamps),lamps)
# 풀·이끼
ids_g=io.REG.get('grass_block',snowy='false'); new=(N!=V)
for z_,x_ in np.argwhere((bank|cut)&~plaza):
    h=int(Gn[z_,x_]) if not (bank&~tun)[z_,x_] else W
    if tun[z_,x_] and bank[z_,x_]:
        if nx(N[W,z_,x_])=='moss_block' and A(N[W+1,z_,x_]) and rng.random()<.3: N[W+1,z_,x_]=S('moss_carpet')
        if not cut[z_,x_]: continue
    if nx(N[h,z_,x_])=='grass_block' and N[h+1,z_,x_]==AIR:
        r=rng.random(); N[h+1,z_,x_]=S('short_grass') if r<.5 else S('poppy') if r<.515 else S('cornflower') if r<.53 else AIR
chc=(N!=V).any(0); N=treefix(N,V,chc&~plaza,O); N=orphan(N,V); w_=np.load('_우물굴.npy'); N[w_]=V[w_]
D6=[((0,0,1),'east'),((0,0,-1),'west'),((0,1,0),'south'),((0,-1,0),'north'),((1,0,0),'up')]; cv=np.argwhere(ND.binary_erosion(cave,iterations=0) if 0 else cave); gl=0
for y_,z_,x_ in cv[rng.permutation(len(cv))[:9000]]:
    if gl>=170: break
    if N[y_,z_,x_]!=AIR or y_<W+2: continue
    f=[n for (a,b,c),n in D6 if nx(N[y_+a,z_+b,x_+c]) in('stone','andesite','tuff')]
    if f: N[y_,z_,x_]=S('glow_lichen',**{k_:('true' if k_==f[0] else 'false') for k_ in('down','east','north','south','up','west')},waterlogged='false'); gl+=1
# 종유석·빛 열매 덩굴
ct=np.argwhere(cave[:-1]&~cave[1:]&(np.arange(H)[:-1,None,None]>W+6)); ct=ct[rng.permutation(len(ct))]; nd=nv=0; used=[]
for y_,z_,x_ in ct:
    if N[y_,z_,x_]!=AIR or nx(N[y_+1,z_,x_]) not in('stone','andesite','tuff') or any(abs(a-z_)+abs(b-x_)<3 for a,b in used): continue
    edge_=min(cx[z_,x_]-mo,mi-cx[z_,x_])<16
    if edge_ and nv<14:
        k_=int(rng.integers(1,4)); 
        if y_-k_+1<W+5: continue
        for a in range(k_): N[y_-a,z_,x_]=S('cave_vines',age='25',berries='true' if rng.random()<.6 else 'false') if a==k_-1 else S('cave_vines_plant',berries='true' if rng.random()<.5 else 'false')
        nv+=1; used.append((z_,x_))
    elif nd<46:
        two=rng.random()<.45 and y_-1>=W+6
        N[y_,z_,x_]=S('pointed_dripstone',thickness='frustum' if two else 'tip',vertical_direction='down',waterlogged='false')
        if two: N[y_-1,z_,x_]=S('pointed_dripstone',thickness='tip',vertical_direction='down',waterlogged='false')
        nd+=1; used.append((z_,x_))
print('이끼빛',gl,'종유석',nd,'덩굴',nv)
# 아직 어두운 길 칸: 벽 쪽에 켠 초
LT=light(N); LT=LT[0] if isinstance(LT,tuple) else LT; nc=0
for _ in range(24):
    dk=np.argwhere((LT[W+1]<2)&cave[W+1]&A(N[W+1])&~(TT['air']|TT['plant']|TT['fluid'])[N[W]])
    if not len(dk): break
    z_,x_=max(dk.tolist(),key=lambda q:sd[q[0],q[1]]); N[W+1,z_,x_]=S('candle',candles=str(int(rng.integers(2,5))),lit='true',waterlogged='false'); nc+=1; LT=light(N); LT=LT[0] if isinstance(LT,tuple) else LT
print('초',nc)
lst('합_물길동굴',V,N,O); np.save('_N.npy',N); np.save('_V.npy',V); json.dump(io.REG.keys,open('_N_이름.json','w')); json.dump(dict(등=lamps,잔교=PI),open('_자리.json','w'),ensure_ascii=False)
topmap(N[:,95:175,90:290],(3130,40,3175),'설계_위.png',7,20); topmap(N[:W+3,80:175,90:290].copy(),(3130,40,3160),'설계_속.png',7,20)
