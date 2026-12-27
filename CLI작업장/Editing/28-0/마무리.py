"""28-0 마무리.py 굴|새벽|고목 : 시안을 손질·검사하고 정본 쓰기 목록을 만듦"""
from 마무리도구 import *; import time; import 지금그림 as J; t0=time.time(); w=sys.argv[1]; J.SC['로비']=('새벽녘',(2940,3370,2980,3350,60,215)); T=lambda *a:print(f'[{time.time()-t0:.0f}s]',*a,flush=True)
f,sc={'굴':('동굴안.npz','굴'),'새벽':('새벽안.npz','로비'),'고목':('솎은숲_50.npz','큰고목')}[w]; V,O=rd(f); A,_=J.load(sc); H,Z,X=V.shape; TAG={'굴':'28-0_화산속','새벽':'28-0_새벽녘','고목':'28-0_고목잎새'}[w]
if w=='굴': print('용암 막음',lava(V,A))
print('흙→옛 돌',keepdirt(V,A))
pre=None
if w=='고목':   # 풀로 덮인 옛 마을 길과 물을 되살림
    PT=['mossy_cobblestone','cobblestone','mossy_cobblestone_slab','cobblestone_slab','mossy_stone_bricks','stone_bricks','gravel','dirt_path']; SO=['grass_block','podzol','moss_block','dirt']; pa,sv,wa=Nm(A).isin(PT),Nm(V).isin(SO),Nm(A).isin(['water']); sl=Nm(A).end(('_slab',)); a1=np.ones_like(pa); tr_=Nm(A).isin(PLN); a1[:-1]=tr_[1:]; n=0; vt=np.ones_like(pa); vt[:-1]=Nm(V).isin(PLN)[1:]
    for y,z,x in np.argwhere(pa&a1&(V!=A)):
        if y>50: continue
        if sl[y,z,x] and sv[y-1,z,x] and V[y,z,x]==AIR: V[y,z,x]=A[y,z,x]; n+=1; continue
        for q in(y,y-1,y+1):
            if sv[q,z,x] and vt[q,z,x]: V[q,z,x]=A[y,z,x]; n+=1; break
    c=np.argwhere(wa&(V!=A)&~Nm(V).end(('_wood','_log')))
    for z,x in {(int(k[1]),int(k[2])) for k in c}:
        t=np.nonzero(wa[:,z,x])[0]; V[t.min()-2:t.max()+3,z,x]=A[t.min()-2:t.max()+3,z,x]
    T('되살린 길',n,'물 기둥',len(c))
if w=='고목':   # 이번에 새로 뜬 나무 조각만 걷음. 전부터 떠 있던 유리 장식·기구와 고목 잎은 둠
    S8=np.ones((3,3,3)); nr=ND.binary_dilation(V!=A,iterations=3); a_=np.load('_고목안_보조.npz'); KP=np.unpackbits(a_['keep'])[:np.prod(a_['sh'])].reshape(a_['sh']).astype(bool)[O[1]+64:,O[2]-2520:O[2]-2520+Z,O[0]-640:O[0]-640+X][:H]
    PLT=['dirt','vine','moss_carpet','cocoa','hanging_roots','glow_lichen','grass_block','rooted_dirt','moss_block']; plant=lambda U:Nm(U).end(('_leaves','_wood','_log'))|Nm(U).isin(PLT)
    def flo(U,S): s=solidmask(U); l,n=ND.label(s,S); g=np.zeros(n+1,bool); g[np.unique(l[:36][s[:36]])]=1; g[0]=0; return s&~g[l],l,n
    pre=flo(A,None)[0]&(V==A)
    for S in(S8,None):
        m,l,n=flo(V,S); z=np.bincount(l[m],minlength=n+1); p=np.bincount(l[m&plant(V)],minlength=n+1); o=np.bincount(l[m&pre],minlength=n+1); q=(z>0)&(p>.7*z)&(o<.5*z); m=q[l]&~(KP if S is None else np.zeros_like(KP)); T('새로 뜬 나무 조각',int(m.sum()),collections.Counter(NM[V[m]].tolist()).most_common(8),'그대로 둔 뜬 것',int(z[~q].sum())); V[m]=AIR
    N=Nm(V); lg=N.end(('_wood','_log')); lf=N.end(('_leaves',))&~KP; d=ND.distance_transform_cdt(~lg,'taxicab'); NA=Nm(A); dA=ND.distance_transform_cdt(~NA.end(('_wood','_log')),'taxicab'); q=lf&(d>8)&(dA<=8)&nr; T('줄기 잃은 잎',int(q.sum())); V[q]=AIR
for t in range(3):
    ch=V!=A; a=support(V,ch); b=loose(V,V!=A,pre=pre); T('받침 없어 걷음',a,'뜬 조각',b)
    if not a and not b[0]: break
print('이음 고침',connect(V,V!=A)); ch=V!=A
np.savez_compressed(f'끝_{w}.npz',v=(lambda q:q[1].reshape(V.shape).astype(np.uint16))(np.unique(V,return_inverse=True)),keys=np.array([io.REG.keys[k] for k in np.unique(V)]),o=np.array(O)); T('저장, 바뀐 칸',int(ch.sum()),'상자 끝',int(ch[0].sum()+ch[-1].sum()+ch[:,0].sum()+ch[:,-1].sum()+ch[:,:,0].sum()+ch[:,:,-1].sum()))
B0=listing(TAG,V,O); print('바탕=정본',bool((B0==A).all()),int((B0!=A).sum())); T('목록')
# 없앤 사람 손 블록
NAT=['air','grass_block','stone','dirt','short_grass','tall_grass','coarse_dirt','bush','fern','moss_block','andesite','smooth_basalt','blackstone','basalt','tuff','lava','calcite','obsidian','magma_block','rooted_dirt','podzol','leaf_litter','vine','moss_carpet','gravel','large_fern','cornflower','azure_bluet','poppy','oxeye_daisy','dandelion','lily_of_the_valley']
N0=NM[A[ch]].astype(str); k=~np.isin(N0,NAT)&~np.char.endswith(N0,'_leaves')&~np.char.endswith(N0,'_wood')&~np.char.endswith(N0,'_log'); print('없앤 만든 블록',collections.Counter(N0[k]).most_common(30))
np.savez_compressed(f'_끝_{w}_변경.npz',ch=np.packbits(ch)) ; T('끝')
