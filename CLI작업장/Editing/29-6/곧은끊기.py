from 공용 import *; out=[]; r=np.random.default_rng(3)
for x,z0,L_ in((5562,3305,24),(5638,3582,17)):
    b=(x-6,x+8,z0-3,z0+L_+4,30,92); V=C.load_box(AR,*b); A=V.copy(); N=np.array(io.REG.names+['?']).astype(str); so=~np.isin(N,['air','short_dry_grass','dead_bush','tall_dry_grass'])[V]; h=V.shape[0]-1-np.argmax(so[::-1],0); S=np.take_along_axis(V,h[None],0)[0]; j=x-b[0]; ok=['red_sand','orange_terracotta','terracotta']
    for i in range(5,L_+1,7):
        w=int(r.integers(2,4)); sd=int(r.integers(2)); src=S[i,j+1] if sd else S[i,j]
        for k in range(i,min(i+w,V.shape[1])):
            for d in range(int(r.integers(1,4))):
                jj=j-d if sd else j+1+d; v=src if N[src]!='red_sand' or N[V[h[k,jj]-1,k,jj]]!='air' else io.REG.get('orange_terracotta')
                if N[S[k,jj]] in ok and N[src] in ok: V[h[k,jj],k,jj]=v
    out.append(diff(A,V,(b[0],b[4],b[2])))
wrl('고침3.npz',*[np.concatenate([q[t] for q in out]) for t in range(3)]); print(sum(len(q[0]) for q in out))
