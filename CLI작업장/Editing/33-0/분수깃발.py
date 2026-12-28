"""33-0 새벽녘 마을 분수 둘레 깃발 겸 조명 기둥 걷기 → 합_분수깃발.npz"""
from 도구 import *
b_=(3060,3176,3160,3278,76,125); A=rdw(*b_); O=(b_[0],b_[4],b_[2]); V=A.copy(); X0,Y0,Z0=O; n=names(A); H,Z,X=V.shape; C=(3117,3219)
def nm(y,z,x): return n[y,z,x]
zz,xx=np.mgrid[b_[2]:b_[3],b_[0]:b_[1]]; R=np.hypot(xx-C[0],zz-C[1]); f=n=='dark_oak_fence'; lb,k=ND.label(f,np.ones((3,3,3))); kill=np.zeros(V.shape,bool); rows=[]
wl=np.char.endswith(n,'_wool')
for i,s in enumerate(ND.find_objects(lb)):
    q=np.argwhere(lb==i+1); y,z,x=q[q[:,0].argmin()]
    if R[z,x]>47: continue
    base=n[y-1,z,x]
    if not base.endswith('cobblestone_wall') and not (x+X0==3091 and z+Z0==3218): print('둠(받침이 담장이 아님)',(x+X0,y+Y0,z+Z0),base,len(q)); continue
    m=lb==i+1; wv=np.zeros(V.shape,bool); fr=m.copy()
    sd=ND.binary_dilation(m)&wl
    if sd.any():
        col=collections.Counter(n[sd].tolist()).most_common(1)[0][0]; same=n==col; c_=np.argwhere(sd&same); got=[tuple(q) for q in c_]
        for q in got:
            if len(got)>=6: break
            for a in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
                w=tuple(int(q[i_]+a[i_]) for i_ in range(3))
                if same[w] and w not in got and len(got)<6: got.append(w)
        for q in got[:6]: wv[q]=1
    lan=ND.binary_dilation(m)&np.isin(n,['lantern','soul_lantern']); l2=np.zeros(V.shape,bool); yy=y-1
    while n[yy,z,x].endswith('cobblestone_wall'): l2[yy,z,x]=1; yy-=1
    kill|=m|wv|lan|l2; rows.append((int(x+X0),int(y+Y0),int(z+Z0),int(R[z,x]),len(q),int(wv.sum()),int(lan.sum()),collections.Counter(n[wv].tolist()).most_common(1)))
print('걷을 깃대',len(rows)); [print('  ',r) for r in rows]
L0=light(V); V[kill]=AIR; L1=light(V); so=~(TT['air']|TT['plant']|TT['fluid'])[V]; stand=np.zeros(V.shape,bool); stand[1:-1]=so[:-2]&~so[1:-1]&~so[2:]&~TT['fluid'][V[1:-1]]; top=np.zeros(V.shape,bool); g=hmap(V,O); 
for y in range(H): top[y]=(g+1-Y0==y)
pl=stand&top&(R<46)[None]; print('광장 서는 칸',int(pl.sum()),'빛 0 전/후',int((pl&(L0==0)).sum()),int((pl&(L1==0)).sum()),'평균',round(float(L0[pl].mean()),1),round(float(L1[pl].mean()),1))
# 어두워진 자리는 바닥 돌 틈에 낮은 등(서는 데 걸리지 않게 돌 화단·담 위)
B=Bd(V,O); dk=np.argwhere(pl&(L1==0)&(L0>0)); ok=pl&np.isin(np.concatenate([np.full((1,)+n.shape[1:],'air'),n[:-1]]),['stone_bricks','mossy_stone_bricks','cobblestone','mossy_cobblestone','andesite','grass_block','polished_andesite','cracked_stone_bricks','gravel'])&(V==AIR); cd=np.argwhere(ok)[::3]; add=[]; left=np.ones(len(dk),bool)
while left.sum()>25 and len(add)<14:
    m_=np.abs(cd[:,None]-dk[left][None]).sum(2)<=11; j=int(m_.sum(1).argmax())
    if m_[j].sum()<12: break
    y,z,x=cd[j]; add.append((int(x+X0),int(y-1+Y0),int(z+Z0))); left&=~(np.abs(dk-cd[j]).sum(1)<=11); V[y-1,z,x]=B.id('shroomlight'); V[y,z,x]=B.id('moss_carpet')
print('이끼 밑 숨은 등',len(add),add); L1=light(V)
print('어두워진 칸',int((pl&(L1==0)&(L0>0)).sum()))
V[:]=orphan(V,A); ch=V!=A; print('이음',connect(V,ch),'받침',support(V,ch)); print('지운 이름',collections.Counter(n[ch].tolist())); lst('합_분수깃발',A,V,O)
E=[('분수 남쪽에서',(3117,93.7,3247),(3117,95,3219),85),('기둥 있던 자리',(3134,94,3219),(3141,93,3211),80),('분수 북쪽 길에서',(3117,94,3184),(3117,96,3219),80),('위에서',(3117,122,3262),(3117,88,3219),75)]
eyes(A,O,[('전 · '+q[0],)+q[1:] for q in E],'_분수_전.png'); eyes(V,O,[('후 · '+q[0],)+q[1:] for q in E],'_분수_후.png')
