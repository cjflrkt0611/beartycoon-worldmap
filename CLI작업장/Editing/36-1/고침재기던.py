from 틀 import *
import re
def 번호(k): return io.REG.get(k.split('[')[0].split(':')[-1],**dict(e.split('=') for e in re.findall(r'\w+=\w+',k)))
def 얹기(b,ns):
    V=rdw(*b); W=V.copy()
    for n in ns:
        z=np.load(f'합_{n}.npz'); c=z['c']; K=np.array([번호(str(k)) for k in z['keys']]); m=(c[:,0]>=b[0])&(c[:,0]<b[1])&(c[:,2]>=b[2])&(c[:,2]<b[3])&(c[:,1]>=b[4])&(c[:,1]<b[5]); c=c[m]; p=(c[:,1]-b[4],c[:,2]-b[2],c[:,0]-b[0]); assert (V[p]==K[z['b'][m]]).all(),n; W[p]=K[z['a'][m]]
    return V,W,(b[0],b[4],b[2])
L=['던2속','고침던2','고침던3','고침던8','고침던9']; S={n:{tuple(q) for q in np.load(f'합_{n}.npz')['c'].tolist()} for n in L}; print({n:len(s) for n,s in S.items()},'겹침',[(a,b,len(S[a]&S[b])) for i,a in enumerate(L) for b in L[i+1:] if S[a]&S[b]])
w=sys.argv[1]
if w=='책':
    V,W,O=얹기((1712,1790,4810,4890,56,90),['고침던8']); s0=(1745,63,4847)
    for t,U,x,cells in(('전',V,1735.05,[(y,z) for y in(74,75,76,77) for z in range(4844,4851)]),('후',W,1739.05,[(y,z) for y in(74,75,76,77) for z in(4846,4847,4848)])):
        _,D=걷기(U,O,s0,{}); so=~(TT['air']|TT['plant'])[U]&~np.isin(names(U),['iron_chain']); P=[k for k in D if k[2]+O[0]>=1739 and k[0]+O[1]<=66]; hv=[]
        for k in P:
            E=np.array([k[2]+.5,k[0]+1.62,k[1]+.5]); c=0
            for y,z in cells:
                T=np.array([x-O[0]+.02,y+.5-O[1],z+.5-O[2]]); q=np.linspace(0,1,160)[1:-1,None]; r=np.floor(E+(T-E)*q).astype(int); c+=not so[r[:,1],r[:,2],r[:,0]].any()
            hv.append(c/len(cells))
        hv=np.array(hv); print(t,'선 자리',len(P),'앞면 절반 넘게 보임',int((hv>.5).sum()),'하나라도',int((hv>0).sum()))
    _,a=걷기(V,O,s0,{}); _,b=걷기(W,O,s0,{}); print('던8 못 가게 된 칸',len(set(a)-set(b)))
if w=='문':
    V,W,O=얹기((995,1070,2845,2930,-14,24),['던2속','고침던2']); _,a=걷기(V,O,(1022,-6,2884),{}); X=W.copy(); X[names(X)=='cobweb']=io.REG.get('stone'); _,b=걷기(X,O,(1022,-6,2884),{}); so=~(TT['air']|TT['plant'])[W]
    print('던2 걸음 전',len(a),'후(거미줄=벽)',len(b),'못 가게 된 칸 가운데 지금도 선 자리 빈 것',sum(1 for k in set(a)-set(b) if not so[k] and not so[k[0]+1,k[1],k[2]] and so[k[0]-1,k[1],k[2]]))
    N=names(W); E={'shroomlight':15,'sea_lantern':15,'verdant_froglight':15,'pearlescent_froglight':15,'ochre_froglight':15,'lantern':15,'soul_lantern':10,'glowstone':15}; lt=np.zeros(W.shape,int)
    for k,v in E.items(): lt[N==k]=v
    op=so&~np.isin(N,list(E)); 
    for _ in range(15):
        g=lt.copy()
        for ax in(0,1,2):
            for d in(1,-1): g=np.maximum(g,np.roll(lt,d,ax)-1)
        g[op]=0; lt=np.maximum(lt,g)
    q=[k for k in b if 2867<=k[1]+O[2]<=2890 and 1010<=k[2]+O[0]<=1036 and k[0]+O[1]<=-4]; print('문 안 바닥',len(q),'빛 0',sum(lt[k]==0 for k in q),'빛 1~3',sum(1<=lt[k]<=3 for k in q),'문 자리 빛',int(lt[-6-O[1],2884-O[2],1022-O[0]]))
