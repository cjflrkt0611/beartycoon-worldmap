"""앞마당·광장 넣기 전후로 걸어 닿는 땅과 주민·문이 그대로인지, 뜬 블록"""
from 놓기 import *; from 걷는땅 import walk; from 카드 import G
z=np.load(H39/'_앞마당.npz',allow_pickle=True); import 사람그림 as SG; m=SG.GT.ids([str(k) for k in z['keys']]); O=[int(i) for i in z['O']]; nm=np.array(io.REG.names).astype(str); R=[]
for F in('A','V'):
    V=m[z[F]]; air,sol,st,ok,L=walk(V,nm); sky=~np.flip(np.maximum.accumulate(np.flip(~air,0),0),0); c=np.bincount(L[ok&sky]); W=L==c.argmax(); R.append((V,ok,W)); print(F,'걷는 칸',int(W.sum()),'갇힌 칸',int((ok&sky&~W).sum()))
P={k:p for g in G for k,p in g['사람'].items() if O[0]+3<p[0]<O[0]+z['V'].shape[2]-3 and O[2]+3<p[2]<O[2]+z['V'].shape[1]-3 and O[1]<p[1]<O[1]+100}; a=lambda W,p:bool(W[max(0,int(p[1]//1)-O[1]-2):int(p[1]//1)-O[1]+3,int(p[2]//1)-O[2]-2:int(p[2]//1)-O[2]+3,int(p[0]//1)-O[0]-2:int(p[0]//1)-O[0]+3].any())
print('사람',len(P),'전 닿음',sum(a(R[0][2],p) for p in P.values()),'후 닿음',sum(a(R[1][2],p) for p in P.values()),'새로 못 닿음',[k for k,p in P.items() if a(R[0][2],p) and not a(R[1][2],p)])
V0,V1=R[0][0],R[1][0]; ch=V0!=V1; bl=[k for k,p in P.items() if any(ch[int(p[1]//1)-O[1]+e,int(p[2]//1)-O[2],int(p[0]//1)-O[0]] and nm[V1[int(p[1]//1)-O[1]+e,int(p[2]//1)-O[2],int(p[0]//1)-O[0]]] not in('air',) for e in(0,1))]; print('몸 자리에 놓인 것',bl)
dr=np.array([k.endswith('_door') for k in nm])[V1]; D=np.argwhere(dr); n0=n1=0
for y,zz,x in D: s=np.s_[max(0,y-1):y+2,zz-2:zz+3,x-2:x+3]; n0+=R[0][2][s].any(); n1+=R[1][2][s].any()
print('문 칸',len(D),'전',int(n0),'후',int(n1))
def fl(f):
    z=np.load(H39/f'_{f}.npz',allow_pickle=True); m=SG.GT.ids([str(k) for k in z['keys']]); V,A=m[z['V']],m[z['A']]; O=[int(i) for i in z['O']]; s=~TT['air'][V]; n6=sum(np.roll(s,sh,ax).astype(int) for ax in(0,1,2) for sh in(1,-1)); c=(V!=A)&s; bad=[(nm[V[tuple(q)]],int(q[2])+O[0],int(q[0])+O[1],int(q[1])+O[2]) for q in np.argwhere(c&(n6==0))]
    n2=np.array(io.REG.names).astype(str); P_=TT['plant'][V]|np.isin(n2,['leaf_litter','lily_pad'])[V]; dn=np.roll(s,1,0); b2=[(n2[V[tuple(q)]],int(q[2])+O[0],int(q[0])+O[1],int(q[1])+O[2]) for q in np.argwhere(P_&~dn&((V!=A)|np.roll(V!=A,1,0)))]
    # 다른 덩이: 바뀐 뒤 떠 있는 작은 덩이
    lb,k=ND.label(s,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); t=[int(i) for i in np.unique(lb[c]) if sz[i]<2000]; fx=[(sz[i],[int(v) for v in (np.argwhere(lb==i)[0][[2,0,1]]+O)] if 0 else (int(np.argwhere(lb==i)[0][2])+O[0],int(np.argwhere(lb==i)[0][0])+O[1],int(np.argwhere(lb==i)[0][1])+O[2])) for i in t[:8]]
    print(f,'홀로 뜬 것',bad[:8],'밑 빈 풀',b2[:8],len(b2),'떨어진 덩이',fx)
fl('앞마당'); fl('길목')
