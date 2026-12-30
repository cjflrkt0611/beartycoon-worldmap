exec(open('검토/공.py',encoding='utf8').read())
from collections import Counter
for n in('광3','광9'):
    b=SITE[n][2]; m=30; a=(b[0]-m,b[1]+m,b[4]-m,b[5]+m,b[2]-5,b[3]+10); V=rdw(*a); A=CC.C.load_box(OLD,*a)[:V.shape[0],:V.shape[1],:V.shape[2]]; ch=V!=A; c=np.load(f'합_{n}.npz')['c']-np.array([a[0],a[4],a[2]]); ch[c[:,1],c[:,2],c[:,0]]=False
    N,M=names(A),names(V); C=Counter(f'{x}→{y}' for x,y in zip(N[ch],M[ch])); print(n,'놓은 칸 말고 달라진 칸(둘레 30칸)',int(ch.sum()),C.most_common(12))
    g=ch&(N=='grass_block')&(M=='dirt'); up=M[1:][g[:-1]]; print('   흙이 된 잔디 위의 블록',Counter(up.tolist()).most_common(6)); p=np.argwhere(g); print('   보기',[(int(x)+a[0],int(y)+a[4],int(z)+a[2]) for y,z,x in p[:5]])
    # 원래 사본에서도 덮여 있었나
    u0=A[1:][g[:-1]]; print('   원래도 위가 막혀 있었음',int((~(TT['air']|TT['plant'])[u0]).sum()),'/',int(g.sum()))
