from 읽기 import *
from collections import Counter,deque
from scipy import ndimage as ND
SRC={'lantern':15,'soul_lantern':10,'torch':14,'wall_torch':14,'campfire':15,'lava':15,'sea_lantern':15,'glowstone':15,'shroomlight':15,'magma_block':3,'glow_lichen':7,'end_rod':14,'soul_torch':10,'jack_o_lantern':15}
for k in ('4가','4나','4다'):
    p=P(k); N=p.N; nm=p.nm; wat=p.F['wat']; LV=p.F['LV']-p.O[1]
    L=np.array([SRC.get(n,0) if q.get('lit','true')=='true' else 0 for n,q in zip(nm,p.pr)])[N]
    op=p.T(lambda n,q:not(n in AIR or PL(n) or n in('lantern','torch','glass') or n.endswith(('_fence','_slab')))); o1=p.T(lambda n,q:WT(n,q) or n in('ice',) or n.endswith('_leaves')); cost=np.where(o1,1,np.where(op,15,1))[N].astype(np.int16)
    for _ in range(15):
        m=L.copy()
        for ax in range(3):
            for s in(1,-1):
                r=np.roll(L,s,ax); i=[slice(None)]*3; i[ax]=0 if s==1 else -1; r[tuple(i)]=0; m=np.maximum(m,r-cost)
        if (m==L).all(): break
        L=m
    zz,xx=np.nonzero(wat); y=LV[zz,xx]; n_=nm[N[y,zz,xx]]; l=L[y,zz,xx]; print(k,Counter(n_.tolist()),'등',int((nm[N]=='lantern').sum()),'다른 광원',Counter(nm[N][np.isin(nm[N],[q for q in SRC if q!='lantern'])].tolist()))
    for q in('ice','packed_ice'):
        m=n_==q; print('  ',q,'빛 최대',int(l[m].max()) if m.any() else None,'빛 11↑(녹음)',int((l[m]>=11).sum()),[(int(a)+p.O[0],int(b)+p.O[2]) for a,b in zip(xx[m][l[m]>=11],zz[m][l[m]>=11])][:6])
    w=np.zeros(wat.shape,bool); w[zz,xx]=n_=='water'; top=w; lt=np.zeros(wat.shape,int); lt[zz,xx]=l; e=w&~ND.binary_erosion(w,border_value=1)
    print('   열린 물',int(w.sum()),'가장자리',int(e.sum()),'가장자리 빛 분포',Counter(lt[e].tolist()),'10 미만 가장자리(다시 얾)',int((e&(lt<10)).sum()),'전체 10 미만',int((w&(lt<10)).sum()))
    # 번져 들어가며 어는 최종 모습
    fz=w.copy()
    for _ in range(500):
        c=fz&~ND.binary_erosion(fz,border_value=1)&(lt<10)
        if not c.any(): break
        fz&=~c
    print('   끝까지 얼면 남는 열린 물',int(fz.sum()),'수면 Y',Counter((y+p.O[1]).tolist()))
    B=f'검토/바이옴_{k}.npy'
    if os.path.exists(B):
        o=np.load(B); nn=json.load(open(f'검토/바이옴이름_{k}.json')); print('   열린 물 바이옴',Counter(nn[a] for a in o[w]))
    lan=np.argwhere(nm[N]=='lantern'); print('   등 밑',Counter(nm[N[a-1,b,c]] for a,b,c in lan),p.xyz(lan)[:20])
    # 구멍 모양
    la,n=ND.label(w); print('   구멍',[(int((la==i).sum()),tuple(int(v) for v in np.argwhere(la==i).mean(0)[::-1]+[p.O[0],p.O[2]])) for i in range(1,n+1)])
