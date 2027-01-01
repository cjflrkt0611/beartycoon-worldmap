"""물에 빠졌을 때 나올 수 있나: 나오기.py <자리> 도착x,z 출발x,y,z ... — 지금(V)과 설계(N) 비교"""
from 물 import *
k=sys.argv[1]; c=자리.S[k]; B=c['box']; O=(B[0],B[4],B[2]); K=json.load(open(f'_이름{k}.json')); M=np.array([io.REG.get(q.split('[')[0].split(':')[-1],**(dict(a.split('=') for a in q[:-1].split('[')[1].split(',')) if '[' in q else {})) for q in K])
V=M[np.load(f'_V{k}.npy')]; N=M[np.load(f'_N{k}.npy')]; F=np.load(f'_면{k}.npz'); nm=NM(); ky=np.array(list(io.REG.keys)+['?']).astype(str); pad=lambda a:np.append(a,False)[:len(nm)] if len(a)<len(nm) else a
airT,plT,trT,flT=[pad(TT[q]) for q in('air','plant','tree','fluid')]; wT=np.isin(nm,['water','seagrass','tall_seagrass']); srcT=np.array([q.endswith('water[level=0]') or 'seagrass' in q for q in ky]); fence=np.char.endswith(nm,'_fence'); tree=trT|fence; solT=~(airT|plT|trT|flT|fence)
ch=N!=V; c2=ch.any(0); near=ND.binary_dilation(ch); H,Z,X=N.shape; out=[f'== {k} {c["name"]} 바뀐 칸 {int(ch.sum())} 가장자리 닿음 {bool(c2[[0,-1]].any() or c2[:,[0,-1]].any() or ch[[0,-1]].any())}']; P_=lambda *a:out.append(' '.join(map(str,a)))
half=np.array(['_slab' in q and 'type=bottom' in q for q in ky]); lan=nm=='lantern'; emp=(airT|plT|wT|np.isin(nm,['snow','ladder','vine'])|np.char.endswith(nm,'carpet'))&~fence; full=~emp&~half&~fence
def walk(A,start):
    n=emp[A]; h=half[A]; up=np.zeros_like(n); up[:-1]=n[1:]; bl=np.zeros_like(n); bl[1:]=full[A][:-1]; st=((n&bl)|h)&up; sw=wT[A]&up; ok=st|sw; seen=np.zeros_like(ok); fr=np.zeros_like(ok); fr[start]=1; seen|=fr
    for _ in range(4000):
        b=np.zeros_like(fr)
        for a_,s in((1,1),(1,-1),(2,1),(2,-1)):
            r=np.roll(fr,s,a_); b|=r; b[1:]|=r[:-1]; b[:-1]|=r[1:]; b[:-2]|=r[2:]; b[:-3]|=r[3:]
        b[1:]|=fr[:-1]; b[:-1]|=fr[1:]; fr=b&ok&~seen
        if not fr.any(): break
        seen|=fr
    return seen,st,sw

AR_=sys.argv; tx,tz=map(int,AR_[2].split(',')); fe_=lambda A:A
for a in AR_[3:]:
    x,y,z=map(int,a.split(',')); r=[]
    for t,A in (('지금',V),('설계',N)):
        cand=[(h,z-O[2],x-O[0]) for h in range(max(0,y-O[1]-14),min(H-2,y-O[1]+3)) if wT[A[h,z-O[2],x-O[0]]] or (emp[A[h,z-O[2],x-O[0]]] and full[A[h-1,z-O[2],x-O[0]]])]
        if not cand: r.append(t+': 시작 자리 없음'); continue
        s0=cand[-1]; seen,_,_=walk(A,s0); q=seen[:,tz-O[2]-3:tz-O[2]+4,tx-O[0]-3:tx-O[0]+4].any(); r.append(f'{t}: Y{s0[0]+O[1]}에서 나감 {bool(q)} (닿는 칸 {int(seen.sum())})')
    print(a,' | '.join(r))
