"""숲마을 나눔 마무리·검사 → 합_숲나눔.npz"""
from 도구 import *; t0=time.time()
V,O=rd('_숲나눔2.npz'); X0,Y0,Z0=O; H,Zn,Xn=V.shape; A=rdw(X0,X0+Xn,Z0,Z0+Zn,Y0,Y0+H); d=np.load('_숲나눔2판.npz'); RG,ROADM,OC=d['RG'],d['ROADM'],d['OC']; r=np.random.default_rng(9)
def big(V):
    so=~(TT['air']|TT['plant']|TT['fluid'])[V]; l,n=ND.label(so,np.ones((3,3,3))); an=np.zeros(n+1,bool); an[0]=1
    for e in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
    return ~an[l]
print('이음',connect(V,V!=A)); print('받침 없는 것',support(V,V!=A)); V0_=V.copy(); print('뜬 덩이',loose(V,V!=A)); q=(V!=V0_)&(V0_==A)&~TT['plant'][A]; V[q]=A[q]; print('원래 있던 것 되돌림',int(q.sum())); f=big(V); print('떠 있는 것',int(f.sum()),collections.Counter(names(V)[f].tolist()).most_common(5)); V[f]=AIR; print('다시 이음',connect(V,V!=A),support(V,V!=A))
# 잔디 위가 막히면 흙, 흙 위가 트이면 잔디
op=TT['air']|TT['plant']; g=names(V)=='grass_block'; up=np.zeros_like(g); up[:-1]=~op[V[1:]]&~np.isin(names(V)[1:],['snow','spruce_slab']); full_=np.zeros_like(g); full_[:-1]=lut(full,V)[1:]; q=g&full_&(V!=A); V[q]=io.REG.get('dirt'); print('덮인 잔디→흙',int(q.sum()))
G=hmap(V,O)
def houses(): 
    L=[tuple(q) for q in json.load(open('../31-2/_집.json'))]+[tuple(q) for q in json.load(open('_숲새집.json'))]; return L
D4d=dict(north=(0,-1),south=(0,1),west=(-1,0),east=(1,0))
P0=(1404,2775); k=[y for y in range(H-3,1,-1) if V[y,P0[1]-Z0,P0[0]-X0]==AIR and not op[V[y-1,P0[1]-Z0,P0[0]-X0]]][0]; D,st=walk(V,(k,P0[1]-Z0,P0[0]-X0)); Da,_=walk(A,(k,P0[1]-Z0,P0[0]-X0)) 
bad=[]
for nm,x,z,y,fc,fl,R in houses():
    s=np.s_[max(0,y-Y0-1):y-Y0+5,z-Z0-2:z-Z0+3,x-X0-2:x-X0+3]; q=D[s]; q0=Da[s]; v=int(q[q>=0].min()) if (q>=0).any() else -1; v0=int(q0[q0>=0].min()) if (q0>=0).any() else -1; bad.append((nm,x,z,v,v0))
print('집 안까지 걸음(지금,예전)',bad)
for t,x,z in(('동문',1466,2774),('서문',1348,2789),('통나무 굴',1368,2738),('폭포 쪽 길',1330,2797)):
    q=D[:,z-Z0-1:z-Z0+2,x-X0-1:x-X0+2]; print(t,int(q[q>=0].min()) if (q>=0).any() else -1,end=' / ')
print()
def glow():
    n=0
    for it in range(8):
        L=light(V); G_=hmap(V,O); yy=np.clip(G_+1-Y0,0,H-1); lv=np.take_along_axis(L,yy[None],0)[0]; dk=(ROADM|(RG&~OC))&(lv<=(2 if False else 1))&RG; q=np.argwhere(dk)
        if not len(q): break
        r.shuffle(q); keep=[]
        for p in q:
            if all(np.abs(p-k).sum()>9 for k in keep): keep.append(p)
        for i,j in keep:
            y=int(G_[i,j]); nm=nx(V[y-Y0,i,j])
            if nm in('grass_block','dirt','moss_block','cobblestone','andesite','gravel','mossy_cobblestone','coarse_dirt','stone_bricks','mossy_stone_bricks','stone','polished_andesite','podzol'):
                V[y-Y0,i,j]=io.REG.get('shroomlight'); n+=1
                if V[y+1-Y0,i,j]==AIR or TT['plant'][V[y+1-Y0,i,j]]: V[y+1-Y0,i,j]=io.REG.get('moss_carpet') if not ROADM[i,j] else AIR
    print('풀밭 등',n,'어두운 칸',len(q))
glow()
# 두 칸짜리 풀 반쪽
N=names(V)
print('물 바뀐 칸',int(((N=='water')!=(names(A)=='water')).sum())); src=lut(lambda i:io.REG.names[i]=='water',V)&(V!=A); a=TT['air'][V]; sp=0
for ax in(1,2):
    for sg in(1,-1): sp+=int((np.roll(src,sg,ax)&a).sum())
print('새 물 옆 빈칸',sp); support(V,V!=A); f=big(V); print('마지막 떠 있는 것',int(f.sum()),'건너뜀 전에는',int(big(A).sum())); V[f]=AIR
ed=np.zeros_like(a); ed[:,:2]=ed[:,-2:]=1; ed[:,:,:2]=ed[:,:,-2:]=1; print('상자 가장자리 바뀐 칸',int((ed&(V!=A)).sum()))
np.savez_compressed('_숲나눔3.npz',v=np.unique(V,return_inverse=True)[1].reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in np.unique(V)]),o=np.array(O)); listing('합_숲나눔',V,O)
e=lambda x,z,u:(x,int(G[z-Z0,x-X0])+u,z)
eyes(V,O,[('하늘에서',(1475,45,2835),(1400,-8,2750),62),('광장',e(1412,2780,3),(1398,-6,2764),90)],'_숲나눔3눈.png'); print(round(time.time()-t0,1))
