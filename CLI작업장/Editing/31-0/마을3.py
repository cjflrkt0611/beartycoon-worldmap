# ───── 5. 마무리: 뜬 조각·이음·저장
for i,j in np.argwhere((nr<7)&~ART):     # 골목 옆 드러난 흙 옆면은 이끼 돌로
    if not(1<=i<Zn-1 and 1<=j<Xn-1): continue
    g=int(G[i,j]); lo=int(min(G[i-1,j],G[i+1,j],G[i,j-1],G[i,j+1]))
    for y in range(lo+1,g+(0 if g-lo<2 else 1)):
        if NM[V[y-Y0,i,j]] in('dirt','coarse_dirt','podzol','grass_block','rooted_dirt'): B.s(j+X0,y,i+Z0,pick(['mossy_cobblestone','mossy_cobblestone','cobblestone','mossy_stone_bricks']))
ch=V!=A; print('이음',connect(V,ch)); gl=Nm(V).end(('stained_glass','froglight'))|Nm(V).isin(['glowstone']); print('뜬 조각',loose(V,ch)); 

NA_,NV_=Nm(A),Nm(V); g_=NV_.end(('stained_glass','froglight'))|NV_.isin(['glowstone']); S3=np.ones((3,3,3),bool); l,n=ND.label(g_,S3); T3=('_leaves','_wood','_log'); sA,sV=NA_.end(T3),NV_.end(T3); ng=0
for i,b in enumerate(ND.find_objects(l),1):    # 붙어 있던 잎·가지를 잃은 유리·조명 장식
    b=tuple(slice(max(0,q.start-1),q.stop+1) for q in b); m=l[b]==i; h=ND.binary_dilation(m,S3)&~m
    if (h&sV[b]).sum()<.9*(h&sA[b]).sum(): V[b][m]=AIR; ng+=int(m.sum())
print('붙은 데 잃은 장식 걷음',ng)
for _ in range(3):                         # 붙은 데 없는 조각
    N=Nm(V); so=solidmask(V)&~N.isin(STAND+['vine']); l,n=ND.label(so,np.ones((3,3,3))); an=np.zeros(n+1,bool); an[0]=1
    for e in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
    f=~an[l]; print('뜬 것 걷음',int(f.sum())); V[f]=AIR
    if not f.any(): break
# 어두운 골목에 등
from collections import Counter
nl=0; lx,lz=np.nonzero(LN)[1],np.nonzero(LN)[0]
for _ in range(4):
    L=light(V); dark=[(i,j) for i,j in zip(lz,lx) if L[G[i,j]+1-Y0,i,j]<=2]; done=[]
    for i,j in dark:
        if any(abs(i-a)+abs(j-b)<7 for a,b in done): continue
        q=[(abs(i-a)+abs(j-b),a,b) for a in range(max(i-4,0),min(i+5,Zn)) for b in range(max(j-4,0),min(j+5,Xn)) if 1.5<=dc[a,b]<3.2 and not ART[a,b] and NM[V[G[a,b]+1-Y0,a,b]] in PLANTS+['air'] and NM[V[G[a,b]+2-Y0,a,b]]=='air' and NM[V[G[a,b]-Y0,a,b]] not in('air','water') and not any(abs(a+Z0-h[1])+abs(b+X0-h[0])<3 for h in HUT)]
        if not q: continue
        _d,a,b=min(q); B.s(b+X0,G[a,b]+1,a+Z0,'mossy_cobblestone_wall'); B.s(b+X0,G[a,b]+2,a+Z0,'lantern',hanging='false'); done.append((i,j)); nl+=1
    if not done: break
print('골목 등',nl,'어두운 칸',len(dark)); print('받침 없는 것 걷음',support(V,V!=A)); print('이음',connect(V,V!=A)); print('바뀐 칸',int((V!=A).sum()),round(time.time()-t0),'초')
save('안_잎새.npz',B); json.dump(BE,open('_안_엔티티.json','w'),default=int)
json.dump([[int(a),int(b),str(c),int(e),int(f_),int(g_),int(h_),str(i_),int(j_),int(k_)] for a,b,c,e,f_,g_,h_,i_,j_,k_ in HUT],open('_집.json','w')); json.dump([[int(q[0]),int(q[1]),float(q[2]),[int(v) for v in q[3]]] for q in TH],open('_층집.json','w')); np.savez_compressed('_골목.npz',LN=LN,KP=np.packbits(KP0),GR=G,AR=np.packbits(AR_),ART=ART)
