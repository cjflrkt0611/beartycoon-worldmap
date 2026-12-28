from 도구 import *; b=(1500,1920,4470,4960,-50,200); V=rdw(*b); O=(b[0],b[4],b[2]); art=TT['art'][V]; n=names(V)
nat=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]&~art; H,Z,X=V.shape
g=hmap(np.where(art,AIR,V),O); lo=np.where(art.any(0),np.argmax(art,0)+O[1],999); hi=np.where(art.any(0),H-1-np.argmax(art[::-1],0)+O[1],-99); w=TT['fluid'][V].any(0)
print(collections.Counter(n[art].tolist()).most_common(18)); ys,zs,xs=np.nonzero(art); print('건물 x',xs.min()+O[0],xs.max()+O[0],'z',zs.min()+O[2],zs.max()+O[2],'y',ys.min()+O[1],ys.max()+O[1])
def grid(M,f='{:>4}',st=14):
    print('      '+' '.join(f'{x:>4}' for x in range(b[0],b[1],st)))
    for z in range(b[2],b[3],st): print(z,' '.join(f.format(int(M[z-b[2],x-b[0]])) for x in range(b[0],b[1],st)))
print('땅'); grid(g); print('건물 밑'); grid(np.where(lo>900,-99,lo))
np.savez_compressed('_학원.npz',g=g,lo=lo,hi=hi,w=w)
def sec(ax,q,a0,a1,y0,y1,st=2):
    print(ax,q,f'{a0}..{a1} 칸당 {st}')
    for y in range(y1,y0-1,-3):
        s=''
        for u in range(a0,a1,st):
            x,z=(q,u) if ax=='x' else (u,q); i=(y-O[1],z-O[2],x-O[0]); s+='A' if art[i] else '#' if nat[i] else '~' if TT['fluid'][V[i]] else 't' if TT['tree'][V[i]] else '.'
        print(f'{y:>4}',s)
sec('z',4700,1520,1900,-30,120); sec('x',1700,4490,4940,-30,120)
