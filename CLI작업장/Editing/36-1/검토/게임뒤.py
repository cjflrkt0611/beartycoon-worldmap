exec(open('검토/공.py',encoding='utf8').read())
from collections import Counter
def rid(k): return io.REG.get(k.split('[')[0].split(':')[-1],**props(k))
allc={}
for n in SITE:
    d=np.load(f'합_{n}.npz'); c=d['c']; K=[str(k) for k in d['keys']]; R=np.array([rid(k) for k in K]); lo=c.min(0)-2; hi=c.max(0)+3; V=rdw(int(lo[0]),int(hi[0]),int(lo[2]),int(hi[2]),int(lo[1]),int(hi[1])); v=V[c[:,1]-lo[1],c[:,2]-lo[2],c[:,0]-lo[0]]; w=R[d['a']]; m=v!=w; NMS=np.array(io.REG.names+['?']).astype(str)
    print(n,'놓은 칸',len(c),'지금 다른 칸',int(m.sum()),Counter(f'{a}→{b}' for a,b in zip(NMS[w[m]],NMS[v[m]])).most_common(12)); 
    for q in np.argwhere(m)[:400,0]:
        a,b=NMS[w[q]],NMS[v[q]]
        if {a,b}!={'grass_block','dirt'} and not (a=='air' and b in('short_grass','grass_block')) : print('    ',tuple(int(t) for t in c[q]),io.REG.keys[int(w[q])],'→',io.REG.keys[int(v[q])]) if q%1==0 and allc.setdefault((n,a,b),0)<4 else None; allc[(n,a,b)]=allc.get((n,a,b),0)+1
