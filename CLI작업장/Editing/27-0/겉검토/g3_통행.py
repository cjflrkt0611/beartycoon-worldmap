from g2_그래프 import *
V=crop(full()); g=G(V); print('설 자리',g.N,'벽류',g.un); print(sorted({io.REG.names[i] for i in np.unique(V)}))
s=None
for z in range(172,150,-1):
    for y in range(-20,6):
        if g.node(0,y,z)>=0: s=g.node(0,y,z); break
    if s is not None: break
print('시작',g.pos(s)); W0=g.reach(s); J=g.reach(s,1.25,3.05); JD=g.reach(s,1.25,400); back=g.reach(s,1.25,400,rev=True); back3=g.reach(s,1.25,3.6,rev=True); print('걷기만',W0.sum(),'점프',J.sum(),'떨어짐 포함',JD.sum())
T=[('문 앞',0,3,136),('문 안',0,3,120),('주랑',30,3,115),('탑계단 아래 +',8,3,126),('넓은단 탑문 +',19,25,131),('넓은단 탑문 -',-19,25,131),('넓은단 가운데',0,25,122),('둘째 단',20,54,78),('사당 앞',0,75,57),('사당 안',0,75,52),('꼭대기 단',12,102,24),('정자 앞',0,104,16),('정자 속',7,104,7),('속 전당',0,3,90)]
for k in range(4):
    for t,u,y,w in T:
        x,z=rot(k,u,w); f=lambda m: (lambda i: None if i is None else g.pos(i))(g.near(m,x,y,z)); a,b=f(W0),f(J); print(SN[k],t,'걸음' if a else '점프' if b else '못 감',a or b)
trap=JD&~back; print('못 나오는 칸',trap.sum()); 
M=g.mat(1.25,400); nn,lab=cg.connected_components(M[trap][:,trap],False) if trap.any() else (0,[])
ix=np.nonzero(trap)[0]
for c in range(min(nn,25)): q=ix[lab==c]; print('  덫',len(q),g.pos(q[0]),g.pos(q[-1]))
t2=JD&back&~back3; print('4칸 넘게 떨어져야만 나오는 칸',t2.sum(),[g.pos(i) for i in np.nonzero(t2)[0][:10]])
np.savez_compressed(H_/'_걸음.npz',W0=W0,J=J,JD=JD)
