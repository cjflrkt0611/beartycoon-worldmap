import sys,json,pathlib,collections; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent))
from 입구쓰기 import *
from scipy import ndimage as ND
C=importlib.import_module('12-13_공통'); BK=pathlib.Path('백업/15-1/24-1_사당입구_전/region').resolve(); print(L.AR)
J=json.load(open(H.parent/'입구_둘.json',encoding='utf8')); print(type(J),len(J)); L_=J if isinstance(J,list) else [e for v in J.values() for e in (v if isinstance(v,list) else [])]
want={(e['x'],e['y'],e['z']):(e['전'],e['후']) for e in L_}; print('목록',len(want))
got=set(); bad=[]
for r in('5.4','5.5','6.6'):
    a=(BK/f'r.{r}.mca').read_bytes(); b=(pathlib.Path(L.AR)/f'r.{r}.mca').read_bytes()
    for i in range(1024):
        p,q=io.payload(a,i),io.payload(b,i)
        if p==q: continue
        if p is None or q is None: print('청크 유무 다름',r,i); continue
        cp,cq=io.parse(p)[1],io.parse(q)[1]; va,vb=io.chunk_volume(cp),io.chunk_volume(cq); rx,rz=map(int,r.split('.')); X,Z=(rx*32+i%32)*16,(rz*32+i//32)*16
        be=lambda c: sorted((repr(e) for e in (c.get('block_entities') or [])))
        try:
            if be(cp)!=be(cq): print('블록엔티티 다름',X,Z)
        except Exception as ex: print('be?',ex)
        for y,z,x in np.argwhere(va!=vb):
            k=(X+int(x),int(y)-64,Z+int(z)); got.add(k); K=io.REG.keys
            if k not in want or want[k]!=(K[va[y,z,x]],K[vb[y,z,x]]): bad.append((k,K[va[y,z,x]],K[vb[y,z,x]]))
print('실제 바뀐 칸',len(got),'목록과 다른 칸',len(bad),bad[:10],'목록에 있는데 안 바뀜',len(set(want)-got))
OUT={}
for k,(sx,sy,sz,p) in SITE.items():
    N=48; bx=(sx-N,sx+N+1,sz-N,sz+N+1,sy-30,sy+50); A=C.load_box(BK,*bx).copy(); B=C.load_box(L.AR,*bx).copy(); nm=np.array(io.REG.names); np.savez_compressed(pathlib.Path(sys.argv[1])/f'b{k}.npz',A=A,B=B)
    d=A!=B; print('\n==',k,p,'바뀐 칸',d.sum()); print(' 없앤 것',collections.Counter(nm[A[d]]).most_common(25)); print(' 넣은 것',collections.Counter(nm[B[d]]).most_common(25))
    TR=np.array([C.TREE(n) for n in nm]); print(' 나무 칸 바뀜',[(int(x)+sx-N,int(y)+sy-30,int(z)+sz-N,nm[A[y,z,x]]) for y,z,x in np.argwhere(d&(TR[A]|TR[B]))][:20],int((d&TR[A]).sum()))
    W_=nm=='water'; print(' 물 바뀜',int((d&(W_[A]|W_[B])).sum()),'범위 안 물',int(W_[B].sum()))
    ys,zs,xs=np.nonzero(d); print(' 범위 x',xs.min()-N,xs.max()-N,'z',zs.min()-N,zs.max()-N,'y',ys.min()-30,ys.max()-30)
    # 뜬 덩어리: 지면과 6방 이어지지 않은 비공기
    na=np.array([not (C.AIRF(n) or C.PLANT(n) or C.FLUID(n)) for n in nm]); s=na[B]; lb,n=ND.label(s); big=np.bincount(lb.ravel()); big[0]=0; m=big.argmax(); fl=[(i,int(big[i]),[int(v) for v in np.argwhere(lb==i)[0]]) for i in range(1,n+1) if i!=m]
    print(' 뜬 덩어리',len(fl),[(c,(q[2]+sx-N,q[0]+sy-30,q[1]+sz-N),nm[B[tuple(q)]]) for i,c,q in fl][:15])
    lbA,nA=ND.label(na[A]); print('  전에는',nA-1)
    # 받침 없는 풀
    pl=np.array([C.PLANT(n) for n in nm]); P=pl[B][1:]&~(na[B][:-1]|pl[B][:-1]); print(' 받침 없는 풀',int(P.sum()),[tuple(int(v) for v in q) for q in np.argwhere(P)[:5]])
    fallb=np.array([n in('gravel','sand') for n in nm]); print(' 받침 없는 모래류',int((fallb[B][1:]&~na[B][:-1]).sum()))
    # 바뀐 자리 바로 밑 새 허공
    air=np.array([C.AIRF(n) for n in nm]); u=d[1:]&na[B][1:]&air[B][:-1]; print(' 새 블록 밑 허공',int(u.sum()),collections.Counter((int(q[0]+1-30)) for q in np.argwhere(u)).most_common(12))
    # 지면 높이
    gn=np.array([n in('grass_block','dirt','coarse_dirt','podzol','stone','andesite','gravel','moss_block','rooted_dirt','tuff','sand','clay') for n in nm])
    ta,tb=[len(V)-1-np.argmax((gn[V])[::-1],0)-30 for V in(A,B)]; dt=tb-ta; print(' 지면 높이 변화',collections.Counter(dt.ravel().tolist()).most_common(20))
    tt=dict(A=ta,B=tb)
    r=np.hypot(*np.mgrid[-N:N+1,-N:N+1][::-1]); 
    for q,t in tt.items():
        for lo,hi in((14,20),(20,24),(24,28),(28,32)):
            k_=(r>=lo)&(r<hi); g=np.maximum(np.abs(np.diff(t,axis=0,append=t[-1:])),np.abs(np.diff(t,axis=1,append=t[:,-1:]))); print('  ',q,lo,hi,'높이',t[k_].min(),t[k_].max(),'이웃차 2↑',int((g[k_]>=2).sum()),'3↑',int((g[k_]>=3).sum()),'최대',g[k_].max())
    # 대칭(건물 칸만): 새 블록이면서 흙·풀 아님
    st=d&na[B]&~np.isin(nm[B],('grass_block','dirt')); mir=st!=st[:,:,::-1]; im=np.where(st,B,0); print(' 좌우 비대칭 칸(존재)',int(mir.sum()),'재질까지',int((im!=im[:,:,::-1]).sum()),[tuple(int(v) for v in(q[2]-N,q[0]-30,q[1]-N)) for q in np.argwhere(im!=im[:,:,::-1])[:12]],'건물 칸',int(st.sum()))
