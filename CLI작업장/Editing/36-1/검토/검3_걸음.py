import pickle
exec(open('검토/검3_공.py',encoding='utf8').read())
for n in map(int,sys.argv[1:]):
    P,f=SITE[n]; O,V,B,ch=싣기(n); w=걸(V,O); a,D=w.go(P,3.5); E=끝칸(D,O,V.shape); b=np.argwhere(ch)[:,[2,0,1]]+O; print(f'== 던{n} 상자',O,V.shape,'문 자리 발',a,'나가는 칸(3칸 낙차까지)',len(D),'상자 끝',len(E),collections.Counter('서' if k[0]<=O[0]+1 else '동' if k[0]>=O[0]+V.shape[2]-2 else '북' if k[1]<=O[2]+1 else '남' for k in E))
    if not E: far=sorted(D,key=lambda k:-D[k])[:1]; E=far
    s=max(E,key=lambda k:-D[k]); _,Di=w.go(s,3.5); print('  바깥',s,'→ 문 자리',Di.get(a)); pth=w.path(a) if a in Di else []; print('  길 표본',[tuple(p) for p in pth[::max(1,len(pth)//10)]],'길 최대 낙차',max([w.F.get(p,0) for p in pth] or [0]))
    # 짓기 전과 비교
    w0=걸(B,O); s0=w0.snap((s[0],int(round(s[2])),s[1])); _,D0=w0.go(s0,3.5); near=ND.binary_dilation(ch,np.ones((5,3,3)))
    lost=[k for k in D0 if k not in Di and not near[min(max(int(np.floor(k[2]))-O[1],0),V.shape[0]-1),k[1]-O[2],k[0]-O[0]]]; print('  전 닿던 칸',len(D0),'지금',len(Di),'손대지 않았는데 못 가게 된 칸',len(lost),lost[:4])
    # 갇힘: 바깥에서 (아무 낙차로) 갈 수 있는데 바깥으로 못 돌아오는 칸
    _,Df=w.go(s,99); import collections as C2
    R=C2.defaultdict(list)
    for k in Df:
        for m,dr in w.nb(k): R[m].append(k)
    ok={s}; q=C2.deque([s])
    while q:
        for k in R[q.popleft()]:
            if k not in ok: ok.add(k); q.append(k)
    nb=ND.binary_dilation(ch,iterations=3); idx=lambda k:(min(max(int(np.floor(k[2]+.01))-O[1],0),V.shape[0]-1),k[1]-O[2],k[0]-O[0])
    trap=[k for k in Df if k not in ok and nb[idx(k)]]; _,Df0=w0.go(s0,99); R=C2.defaultdict(list)
    for k in Df0:
        for m,dr in w0.nb(k): R[m].append(k)
    ok0={s0}; q=C2.deque([s0])
    while q:
        for k in R[q.popleft()]:
            if k not in ok0: ok0.add(k); q.append(k)
    old={k for k in Df0 if k not in ok0}; print('  빠지면 못 나오는 칸(새 블록 둘레 3칸)',len(trap),'그중 전에도',sum(k in old for k in trap),[k for k in trap if k not in old][:12])
    # 큰 낙차: 새 블록 둘레에서 3칸 넘게 떨어지는 가장자리
    fl=[(k,m,dr) for k in Di if nb[idx(k)] for m,dr in w.nb(k) if dr>3.5 and m[2] not in w.col(m[0],m[1])[2]]; fl.sort(key=lambda t:-t[2]); print('  떨어지는 곳',len(fl),'가장 깊은',[(t[0],t[1],round(t[2],1)) for t in fl[:4]],'23칸 넘음',sum(t[2]>=23 for t in fl))
    lv=[k for k in Df if nb[idx(k)] and any((w.lava[max(idx(k)[0]-1,0):idx(k)[0]+2,max(idx(k)[1]+j,0)%V.shape[1],(idx(k)[2]+i)%V.shape[2]]).any() for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1)))]; print('  용암 옆 칸',len(lv),lv[:3])
    pickle.dump(dict(Di=list(Di),out=s),open(f'{os.environ["SC"]}/걸음{n}.pkl','wb'))
